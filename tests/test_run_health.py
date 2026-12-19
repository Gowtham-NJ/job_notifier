import contextlib
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import db
import main

ROOT = Path(__file__).resolve().parents[1]


class RunHealthTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.source = dict(company='Example', source_type='rss', url='https://example.org/feed')
        self.companies = self.root / 'companies.json'
        self.companies.write_text(json.dumps([self.source]))
        self.state = self.root / 'state.json'
        self.database = self.root / 'jobs.db'
        self.args = main.build_parser().parse_args([
            '--profile', str(ROOT / 'profile.json'), '--companies', str(self.companies)])
        self.stack = contextlib.ExitStack()
        self.addCleanup(self.stack.close)
        for target, value in [('main.STATE_PATH', self.state), ('main.LOG_PATH', self.root / 'run.log'), ('db.DB_PATH', self.database)]:
            self.stack.enter_context(patch(target, value))
        self.stack.enter_context(patch.dict(os.environ, {'POST_RUN_SUMMARY': 'false'}))
        self.stack.enter_context(patch('builtins.print'))
        self.post = self.stack.enter_context(patch('main.post_job'))

    def job(self, title='Postdoc in Computational Chemistry', number=1):
        return dict(company='Example', title=title, description='Molecular dynamics and DFT. PhD required.',
                    url=f'https://example.org/job/{number}', location='India', source='rss')

    def initialized_state(self):
        self.state.write_text(json.dumps(dict(initialized=True, state_schema=2,
            seeded_sources=[main.source_key(self.source)])))

    def test_total_source_failure_returns_failure_and_preserves_state(self):
        self.initialized_state()
        before = self.state.read_bytes()
        for catalog_only in (False, True):
            with self.subTest(catalog_only=catalog_only), patch('main.fetch_jobs', side_effect=RuntimeError('unavailable')):
                self.args.catalog_only = catalog_only
                self.assertEqual(main.run(self.args), 1)
                self.assertEqual(self.state.read_bytes(), before)
        self.post.assert_not_called()

    def test_failure_does_not_seed_fresh_install(self):
        with patch('main.fetch_jobs', side_effect=RuntimeError('unavailable')):
            self.assertEqual(main.run(self.args), 1)
        self.assertFalse(self.state.exists())

    def test_empty_but_successful_source_is_not_an_outage(self):
        with patch('main.fetch_jobs', return_value=[]):
            self.assertEqual(main.run(self.args), 0)
        self.assertTrue(json.loads(self.state.read_text())['initialized'])

    def test_partial_source_failure_still_processes_healthy_sources(self):
        self.companies.write_text(json.dumps([self.source, dict(self.source, company='Broken')]))
        self.initialized_state()
        with patch('main.fetch_jobs', side_effect=[[self.job()], RuntimeError('unavailable')]):
            self.assertEqual(main.run(self.args), 0)
        self.post.assert_called_once()
        state = json.loads(self.state.read_text())
        self.assertEqual(state['last_source_errors'], 1)
        self.assertEqual(state['seeded_sources'], [main.source_key(self.source)])

    def test_send_failure_returns_failure_keeps_successes_and_retries_failed_job(self):
        self.initialized_state()
        first = self.job()
        second = self.job('Research Scientist in Computational Chemistry', 2)
        def deliver(job, match):
            if job['url'] == second['url']:
                raise RuntimeError('delivery unavailable')
        self.post.side_effect = deliver
        with patch('main.fetch_jobs', return_value=[first, second]):
            self.assertEqual(main.run(self.args), 1)
            self.assertTrue(db.job_exists(db.make_dedup_key(first)))
            self.assertFalse(db.job_exists(db.make_dedup_key(second)))
            self.assertEqual(json.loads(self.state.read_text())['last_delivery_errors'], 1)
            self.post.reset_mock(side_effect=True)
            self.assertEqual(main.run(self.args), 0)
            self.post.assert_called_once()
            self.assertEqual(self.post.call_args.args[0]['url'], second['url'])

    def test_sample_is_always_a_preview_and_creates_no_state_or_database(self):
        sample = self.root / 'sample.json'
        sample.write_text(json.dumps([self.job()]))
        self.args.sample = str(sample)
        self.assertEqual(main.run(self.args), 0)
        self.post.assert_not_called()
        self.assertFalse(self.database.exists())
        self.assertFalse(self.state.exists())

    def test_live_dry_run_creates_no_state_or_database(self):
        self.args.dry_run = True
        with patch('main.fetch_jobs', return_value=[self.job()]):
            self.assertEqual(main.run(self.args), 0)
        self.post.assert_not_called()
        self.assertFalse(self.database.exists())
        self.assertFalse(self.state.exists())

    def test_configuration_validation_does_not_require_notification_credentials(self):
        self.args.validate = True
        with patch('main.validate_telegram_connection') as connection:
            self.assertEqual(main.run(self.args), 0)
            connection.assert_not_called()
        self.assertFalse(self.database.exists())

    def test_current_digest_includes_seen_jobs_without_changing_history(self):
        self.initialized_state()
        job = self.job()
        db.init_db()
        db.save_job(job, db.make_dedup_key(job), 20, 'high')
        original_state = self.state.read_bytes()
        original_database = self.database.read_bytes()
        self.args.send_current_digest = True
        with patch('main.fetch_jobs', return_value=[job]), patch('main.post_status') as status, patch('main.validate_telegram_config'):
            self.assertEqual(main.run(self.args), 0)
            status.assert_called_once()
            self.assertIn(job['url'], status.call_args.args[0])
        self.post.assert_not_called()
        self.assertEqual(self.state.read_bytes(), original_state)
        self.assertEqual(self.database.read_bytes(), original_database)

    def test_current_digest_cannot_be_combined_with_preview(self):
        self.args.send_current_digest = True
        self.args.dry_run = True
        with self.assertRaises(main.ConfigError):
            main.run(self.args)

    def test_current_digest_without_credentials_fails_before_collection(self):
        self.args.send_current_digest = True
        with patch('main.validate_telegram_config', side_effect=ValueError('Missing Telegram credentials')), patch('main.fetch_jobs') as fetch:
            with self.assertRaisesRegex(ValueError, 'Missing Telegram'):
                main.run(self.args)
            fetch.assert_not_called()
        self.assertFalse(self.database.exists())
