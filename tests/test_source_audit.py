import json
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

import audit_sources
from config import ConfigError

PROFILE_PATH = Path(__file__).resolve().parents[1] / 'profile.json'
PROFILE = json.loads(PROFILE_PATH.read_text())


class SourceAuditTests(unittest.TestCase):
    @patch('audit_sources.fetch_jobs')
    def test_isolates_failures_and_does_not_send_or_create_state(self, fetch):
        fetch.side_effect = [[dict(title='Postdoc in Computational Chemistry', description='Molecular dynamics and DFT.')], RuntimeError('403 Forbidden')]
        with tempfile.TemporaryDirectory() as temp, patch('db.DB_PATH', Path(temp) / 'jobs.db'), patch('notifiers.post_job') as send:
            rows = audit_sources.audit_sources([dict(company='Healthy'), dict(company='Blocked')], PROFILE)
            send.assert_not_called()
            self.assertEqual(list(Path(temp).iterdir()), [])
        self.assertEqual(rows[0]['status'], 'ok')
        self.assertEqual(rows[0]['matched'], 1)
        self.assertEqual(rows[1]['status'], 'error')
        self.assertIn('403 Forbidden', rows[1]['error'])

    @patch('audit_sources.fetch_jobs', return_value=[])
    def test_valid_empty_source_is_not_treated_as_failure(self, fetch):
        row = audit_sources.audit_sources([dict(company='No current jobs')], PROFILE)[0]
        self.assertEqual(row['status'], 'ok')
        self.assertEqual(row['fetched'], 0)

    @patch('audit_sources.fetch_jobs')
    def test_cli_selects_enabled_sources_and_reports_failure(self, fetch):
        fetch.side_effect = RuntimeError('timeout')
        with tempfile.TemporaryDirectory() as temp:
            config = Path(temp) / 'sources.json'
            report = Path(temp) / 'health.json'
            config.write_text(json.dumps([
                dict(company='Enabled', source_type='rss', url='https://example.org/feed'),
                dict(company='Disabled', source_type='rss', url='https://example.org/disabled', enabled=False),
            ]))
            with patch('sys.argv', ['audit_sources.py', '--companies', str(config), '--profile', str(PROFILE_PATH), '--report', str(report)]):
                self.assertEqual(audit_sources.main(), 1)
            self.assertEqual(fetch.call_count, 1)
            self.assertEqual(json.loads(report.read_text())[0]['company'], 'Enabled')
            with patch('sys.argv', ['audit_sources.py', '--companies', str(config), '--profile', str(PROFILE_PATH), '--company', 'Disabled']):
                with self.assertRaisesRegex(ConfigError, 'Unknown or disabled'):
                    audit_sources.main()

    def test_summary_retains_error_without_breaking_markdown_rows(self):
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp) / 'summary.md'
            audit_sources.write_summary([dict(company='A|B', status='error', error='line one\nline two')], str(path))
            text = path.read_text()
            self.assertIn('A/B', text)
            self.assertIn('line one line two', text)
