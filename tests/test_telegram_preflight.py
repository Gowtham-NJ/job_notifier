import unittest
from unittest.mock import Mock, patch

import requests
from notifiers import validate_telegram_connection

TOKEN = '123456:private_test_token'
ENV = {'TELEGRAM_BOT_TOKEN': TOKEN, 'TELEGRAM_CHAT_ID': '42'}


def response(status, payload):
    return Mock(status_code=status, json=lambda: payload)


class TelegramPreflightTests(unittest.TestCase):
    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_reported_connection_reset_is_retried(self, get, sleep):
        get.side_effect = [requests.ConnectionError(
            'Connection aborted.', ConnectionResetError(104, 'Connection reset by peer')),
            response(200, {'ok': True, 'result': {'username': 'jobs_bot'}}),
            response(200, {'ok': True, 'result': {'id': 42}})]
        self.assertIn('@jobs_bot', validate_telegram_connection())
        self.assertEqual(get.call_count, 3)
        sleep.assert_called_once_with(2)

    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_transient_connection_failure_is_retried_without_sending(self, get, sleep):
        get.side_effect = [requests.Timeout('temporary timeout'),
            response(200, {'ok': True, 'result': {'username': 'jobs_bot'}}),
            response(200, {'ok': True, 'result': {'id': 42}})]
        with patch('notifiers.requests.post') as post:
            self.assertIn('@jobs_bot', validate_telegram_connection())
            post.assert_not_called()
        self.assertEqual(get.call_count, 3)
        sleep.assert_called_once_with(2)

    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_rejected_token_has_actionable_error_and_no_retries(self, get, sleep):
        get.return_value = response(401, {'ok': False, 'error_code': 401, 'description': 'Unauthorized'})
        with self.assertRaisesRegex(RuntimeError, 'TELEGRAM_BOT_TOKEN.*BotFather'):
            validate_telegram_connection()
        self.assertEqual(get.call_count, 1)
        sleep.assert_not_called()

    @patch.dict('os.environ', ENV)
    @patch('notifiers.requests.get')
    def test_inaccessible_chat_preserves_telegram_reason_and_start_instructions(self, get):
        get.side_effect = [response(200, {'ok': True, 'result': {'username': 'jobs_bot'}}),
            response(400, {'ok': False, 'error_code': 400, 'description': 'Bad Request: chat not found'})]
        with self.assertRaisesRegex(RuntimeError, 'chat not found.*TELEGRAM_CHAT_ID.*start'):
            validate_telegram_connection()

    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_server_failure_is_retried(self, get, sleep):
        get.side_effect = [response(502, {'ok': False, 'description': 'Bad Gateway'}),
            response(200, {'ok': True, 'result': {'username': 'jobs_bot'}}),
            response(200, {'ok': True})]
        self.assertIn('@jobs_bot', validate_telegram_connection())
        sleep.assert_called_once_with(2)

    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_connection_errors_redact_token_after_bounded_retries(self, get, sleep):
        get.side_effect = requests.ConnectionError(f'Cannot connect to /bot{TOKEN}/getMe')
        with self.assertRaises(RuntimeError) as raised:
            validate_telegram_connection()
        self.assertNotIn(TOKEN, str(raised.exception))
        self.assertIn('[REDACTED]', str(raised.exception))
        self.assertIn('3 attempts', str(raised.exception))
        self.assertEqual(get.call_count, 3)
        self.assertEqual(sleep.call_count, 2)

    @patch.dict('os.environ', ENV)
    @patch('notifiers.requests.get')
    def test_telegram_response_error_also_redacts_credentials(self, get):
        get.return_value = response(401, {'ok': False, 'description': f'Bad token {TOKEN}'})
        with self.assertRaises(RuntimeError) as raised:
            validate_telegram_connection()
        self.assertNotIn(TOKEN, str(raised.exception))

    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_rate_limit_respects_retry_after(self, get, sleep):
        get.side_effect = [response(429, {'ok': False, 'error_code': 429,
            'description': 'Too Many Requests', 'parameters': {'retry_after': 5}}),
            response(200, {'ok': True, 'result': {}}), response(200, {'ok': True})]
        validate_telegram_connection()
        sleep.assert_called_once_with(5)

    @patch.dict('os.environ', ENV)
    @patch('notifiers.time.sleep')
    @patch('notifiers.requests.get')
    def test_long_rate_limit_fails_with_retry_time_instead_of_retrying_early(self, get, sleep):
        get.return_value = response(429, {'ok': False, 'error_code': 429,
            'description': 'Too Many Requests', 'parameters': {'retry_after': 120}})
        with self.assertRaisesRegex(RuntimeError, 'Retry after 120 seconds'):
            validate_telegram_connection()
        self.assertEqual(get.call_count, 1)
        sleep.assert_not_called()

    @patch.dict('os.environ', ENV)
    @patch('notifiers.requests.get')
    def test_non_json_success_page_cannot_pass_preflight(self, get):
        get.return_value = Mock(status_code=200)
        get.return_value.json.side_effect = ValueError('not JSON')
        with self.assertRaisesRegex(RuntimeError, 'non-JSON'):
            validate_telegram_connection()
