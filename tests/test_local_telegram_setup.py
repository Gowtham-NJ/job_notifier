import contextlib
import io
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from dotenv import dotenv_values
import setup_telegram

TOKEN = '123456:private_test_token'


class LocalTelegramSetupTests(unittest.TestCase):
    def test_saves_validated_credentials_privately_preserving_other_settings(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / '.env'
            env.write_text('POST_RUN_SUMMARY=false\n')
            output = io.StringIO()
            with patch('setup_telegram.ENV_PATH', env), patch('setup_telegram.getpass.getpass', return_value=TOKEN), patch('builtins.input', return_value='42'), patch('setup_telegram.validate_telegram_connection', return_value='Telegram configuration valid.'), patch.dict('os.environ', {}, clear=False), contextlib.redirect_stdout(output):
                setup_telegram.configure()
            self.assertEqual(dotenv_values(env)['TELEGRAM_BOT_TOKEN'], TOKEN)
            self.assertEqual(dotenv_values(env)['POST_RUN_SUMMARY'], 'false')
            self.assertEqual(env.stat().st_mode & 0o777, 0o600)
            self.assertNotIn(TOKEN, output.getvalue())

    def test_failed_validation_does_not_save_credentials(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / '.env'
            with patch('setup_telegram.ENV_PATH', env), patch('setup_telegram.getpass.getpass', return_value=TOKEN), patch('builtins.input', return_value='42'), patch('setup_telegram.validate_telegram_connection', side_effect=RuntimeError('Unauthorized')), patch.dict('os.environ', {}, clear=False):
                with self.assertRaisesRegex(RuntimeError, 'Unauthorized'):
                    setup_telegram.configure()
            self.assertFalse(env.exists())

    def test_chat_discovery_requires_explicit_selection(self):
        with tempfile.TemporaryDirectory() as temp:
            env = Path(temp) / '.env'
            updates = {'result': [{'message': {'chat': {'id': 42, 'first_name': 'Owner'}}}, {'message': {'chat': {'id': -99, 'title': 'Group'}}}]}
            with patch('setup_telegram.ENV_PATH', env), patch('setup_telegram.getpass.getpass', return_value=TOKEN), patch('builtins.input', side_effect=['', '', '-99']), patch('setup_telegram._telegram_validation_request', return_value=updates), patch('setup_telegram.validate_telegram_connection', return_value='Telegram configuration valid.'), patch.dict('os.environ', {}, clear=False), contextlib.redirect_stdout(io.StringIO()):
                setup_telegram.configure()
            self.assertEqual(dotenv_values(env)['TELEGRAM_CHAT_ID'], '-99')

    def test_invalid_token_does_not_request_or_save_anything(self):
        with patch('setup_telegram.getpass.getpass', return_value='bad'), patch('setup_telegram.validate_telegram_connection') as validate:
            with self.assertRaisesRegex(ValueError, 'valid BotFather token'):
                setup_telegram.configure()
            validate.assert_not_called()
