import json
import unittest
from unittest.mock import Mock, patch

import requests
from bs4 import BeautifulSoup

from config import ConfigError, validate_companies
from public_boards import fetch_public_board_jobs
from sources import fetch_jobs


def html(text):
    return BeautifulSoup(text, 'lxml')


def detail(title='Postdoc in Molecular Dynamics'):
    return html('<script type="application/ld+json">' + json.dumps({
        '@type': 'JobPosting', 'title': title,
        'description': 'Run molecular dynamics and DFT simulations on HPC. Collaborate with experimental scientists.',
        'jobLocation': {'address': {'addressLocality': 'Tokyo', 'addressCountry': 'Japan'}},
        'hiringOrganization': {'name': 'Example Institute'}}) + '</script>')


def source(**extra):
    return dict(company='Example Institute', source_type='public_board', url='https://example.org/careers/',
        allowed_hosts=['example.org'], job_path_pattern=r'/jobs/\d+/?', max_detail_pages=3,
        **extra)


class PublicBoardTests(unittest.TestCase):
    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_research_title_filter_skips_administrative_details(self, get, sleep):
        get.side_effect = [html('<a href="/jobs/1">Programme Manager in Geography</a><a href="/jobs/2">Post-doctoral Fellow in Chemistry</a>'), detail()]
        jobs = fetch_public_board_jobs(source(required_title_pattern=r'post[ -]?doc|research'), 'HKU')
        self.assertEqual(len(jobs), 1)
        self.assertEqual(get.call_count, 2)
        self.assertEqual(get.call_args_list[1].args[0], 'https://example.org/jobs/2')

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_incomplete_detail_preserves_other_jobs_but_challenges_still_fail(self, get, sleep):
        listing = html('<a href="/jobs/1">Postdoc in Chemistry</a><a href="/jobs/2">Postdoc in Chemistry</a>')
        get.side_effect = [listing, html('<main>Loading</main>'), detail()]
        jobs = fetch_public_board_jobs(source(), 'HKU')
        self.assertEqual(len(jobs), 1)
        get.side_effect = [listing, html('<main>Access denied</main>')]
        with self.assertRaisesRegex(ValueError, 'access challenge'):
            fetch_public_board_jobs(source(), 'HKU')

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_generic_recruitment_heading_does_not_replace_taiwan_job_title(self, get, sleep):
        get.side_effect = [html('<a href="/en/recruitment_content/53/12237">Postdoctoral Fellow in Computational Biophysics</a>'),
            html('<main><h1>Recruitment</h1><p>Postdoctoral Fellow in Computational Biophysics. Develop molecular dynamics and QM/MM calculations of proteins using GROMACS and Python.</p></main>')]
        spec = dict(source(), job_path_pattern=r'/en/recruitment_content/\d+/\d+', default_location='Taiwan')
        jobs = fetch_public_board_jobs(spec, 'Academia Sinica')
        self.assertEqual(jobs[0]['title'], 'Postdoctoral Fellow in Computational Biophysics')
        self.assertEqual(jobs[0]['location'], 'Taiwan')

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_deduplicates_tracking_links_and_uses_full_structured_details(self, get, sleep):
        get.side_effect = [html('<a href="/jobs/1?utm=first">Postdoc</a><a href="/jobs/1?utm=second">Postdoc</a><a href="https://untrusted.example/jobs/2">Postdoc</a>'), detail()]
        spec = source()
        validate_companies([spec])
        jobs = fetch_jobs(spec)
        self.assertEqual(len(jobs), 1)
        self.assertEqual(jobs[0]['url'], 'https://example.org/jobs/1')
        self.assertEqual(jobs[0]['title'], 'Postdoc in Molecular Dynamics')
        self.assertEqual(jobs[0]['location'], 'Tokyo, Japan')
        self.assertIn('experimental scientists', jobs[0]['description'])
        self.assertEqual(get.call_count, 2)

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_reads_next_page_with_limit_and_deduplicates(self, get, sleep):
        first = html('<a href="/jobs/1">Postdoc 1</a><a rel="next" href="?page=2">Next</a>')
        second = html('<a href="/jobs/1">Postdoc 1</a><a href="/jobs/2">Postdoc 2</a><a rel="next" href="?page=3">Next</a>')
        get.side_effect = [first, second, detail(), detail()]
        jobs = fetch_public_board_jobs(source(max_listing_pages=2), 'Example')
        self.assertEqual(len(jobs), 2)
        self.assertEqual(get.call_count, 4)
        self.assertEqual(get.call_args_list[1].args[0], 'https://example.org/careers/?page=2')

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_empty_message_is_valid_but_challenges_fail(self, get, sleep):
        get.return_value = html('No current vacancies')
        self.assertEqual(fetch_public_board_jobs(source(), 'Example'), [])
        get.return_value = html('Verify you are human')
        with self.assertRaisesRegex(ValueError, 'no recognized vacancy links'):
            fetch_public_board_jobs(source(), 'Example')

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_access_denials_propagate_and_withdrawn_vacancies_are_skipped(self, get, sleep):
        listing = html('<a href="/jobs/1">Postdoc in Molecular Dynamics</a>')
        for status in (403, 404, 410):
            response = requests.Response()
            response.status_code = status
            get.side_effect = [listing, requests.HTTPError(response=response)]
            with self.subTest(status=status):
                if status == 403:
                    with self.assertRaises(requests.HTTPError):
                        fetch_public_board_jobs(source(), 'Example')
                else:
                    self.assertEqual(fetch_public_board_jobs(source(), 'Example'), [])

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_missing_details_cannot_be_seeded_as_a_valid_job(self, get, sleep):
        get.side_effect = [html('<a href="/jobs/1">Postdoc</a>'), html('<main>Access denied</main>')]
        with self.assertRaisesRegex(ValueError, 'missing vacancy details'):
            fetch_public_board_jobs(source(), 'Example')

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_riken_table_card_and_full_text_are_read(self, get, sleep):
        get.side_effect = [html('<table><tr><td>Molecular Simulation Laboratory</td><td><a href="/en/careers/researchers/20261218_1/index.html">Seeking a Postdoctoral Researcher</a></td></tr></table>'),
            html('<main><h1>Seeking a Postdoctoral Researcher</h1><p>Develop GROMACS simulations and QM/MM models of biological proteins. PhD required. Python and HPC experience are desirable.</p></main>')]
        spec = dict(source(), job_path_pattern=r'/en/careers/researchers/\d+_\d+/index\.html', default_location='Japan')
        jobs = fetch_public_board_jobs(spec, 'RIKEN')
        self.assertEqual(jobs[0]['location'], 'Japan')
        self.assertIn('GROMACS', jobs[0]['description'])

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_generic_google_learn_more_link_gets_card_title(self, get, sleep):
        get.side_effect = [html('<article><h3>Research Scientist, Molecular Simulation</h3><a href="/jobs/1">Learn more</a></article>'), detail()]
        jobs = fetch_public_board_jobs(source(), 'Google DeepMind')
        self.assertEqual(len(jobs), 1)

    @patch('public_boards.time.sleep')
    @patch('public_boards._get_soup')
    def test_fapesp_requires_explicit_postdoctoral_card_and_preserves_original_title(self, get, sleep):
        get.side_effect = [html('<article><a href="/jobs/1">Bolsa de Pós-Doutorado em Química Computacional</a></article><article><a href="/jobs/2">Bolsa de Doutorado em Química</a></article>'),
            html('<main><h1>Bolsa de Pós-Doutorado em Química Computacional</h1><p>Postdoctoral research in computational chemistry, molecular dynamics and electronic structure with Python and DFT.</p></main>')]
        spec = source(required_card_pattern=r'p[oó]s[ -]?doutorado|post[ -]?doctoral', title_prefix='Postdoctoral fellowship — ')
        jobs = fetch_public_board_jobs(spec, 'FAPESP')
        self.assertEqual(len(jobs), 1)
        self.assertTrue(jobs[0]['title'].startswith('Postdoctoral fellowship — Bolsa'))

    def test_invalid_configuration_is_rejected(self):
        for kwargs in [dict(allowed_hosts=[]), dict(job_path_pattern='['), dict(max_listing_pages=0), dict(request_delay_seconds=0)]:
            with self.subTest(kwargs=kwargs), self.assertRaises(ConfigError):
                validate_companies([dict(source(), **kwargs)])


class SmartRecruitersDetailTests(unittest.TestCase):
    @patch('sources.SESSION.get')
    def test_scientific_roles_get_full_sections_without_enriching_every_administrative_job(self, get):
        get.side_effect = [Mock(json=lambda: {'content': [
            {'id':'one', 'name':'Molecular Dynamics Postdoctoral Researcher', 'location':{'city':'Livermore'}},
            {'id':'two', 'name':'Accountant', 'location':{}}]}),
            Mock(status_code=200, json=lambda: {'jobAd': {'sections': {
                'jobDescription': {'text':'<p>Atomistic simulation with DFT and Python.</p>'},
                'qualifications': {'text':'PhD in chemistry. Molecular dynamics experience.'}}}})]
        jobs = fetch_jobs(dict(company='LLNL', source_type='smartrecruiters', token='llnl', include_details=True))
        self.assertEqual(get.call_count, 2)
        self.assertIn('PhD in chemistry', jobs[0]['description'])
        self.assertEqual(jobs[1]['description'], '')
