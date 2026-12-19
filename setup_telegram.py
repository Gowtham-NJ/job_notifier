"""Configure local Telegram credentials interactively; never print the bot token."""
from __future__ import annotations

import getpass
import os
import re
from pathlib import Path
from typing import Any

from dotenv import set_key
from notifiers import _telegram_validation_request, validate_telegram_connection

ENV_PATH = Path(__file__).resolve().parent / '.env'


def available_chats(updates: list[dict[str, Any]]) -> dict[str, str]:
    chats = {}
    for update in updates:
        for field in ('message', 'edited_message', 'channel_post', 'my_chat_member'):
            event = update.get(field) or {}
            chat = event.get('chat') or {}
            if 'id' in chat:
                chats[str(chat['id'])] = str(chat.get('title') or chat.get('first_name') or chat.get('type') or 'Chat')
    return chats


def configure() -> None:
    token = getpass.getpass('Telegram bot token from @BotFather (hidden; Enter keeps existing token): ').strip()
    token = token or os.getenv('TELEGRAM_BOT_TOKEN', '').strip()
    if not re.fullmatch(r'\d+:[A-Za-z0-9_-]+', token):
        raise ValueError('A valid BotFather token is required. No credentials were saved.')
    # Keep the value in-process so connection errors can redact it.
    os.environ['TELEGRAM_BOT_TOKEN'] = token
    chat_id = input('Numeric Telegram chat ID (leave blank to discover it): ').strip()
    if not chat_id:
        input('Open your bot in Telegram, send /start, then press Enter here: ')
        data = _telegram_validation_request('getUpdates', token)
        chats = available_chats(data.get('result') or [])
        if not chats:
            raise ValueError('No recent chat found. Send /start and try again, or enter the numeric chat ID manually. No credentials were saved.')
        print('Recent chats:')
        for candidate, label in chats.items():
            print(f'  {candidate}: {label}')
        chat_id = input('Enter the numeric ID of YOUR intended destination from the list: ').strip()
        if chat_id not in chats:
            raise ValueError('The selected chat was not in the list. No credentials were saved.')
    if not re.fullmatch(r'-?\d+', chat_id):
        raise ValueError('Chat ID must be numeric. No credentials were saved.')
    os.environ['TELEGRAM_CHAT_ID'] = chat_id
    # Validate without sending a message before persisting the destination.
    result = validate_telegram_connection()
    if not ENV_PATH.exists():
        ENV_PATH.touch(mode=0o600)
    os.chmod(ENV_PATH, 0o600)
    set_key(str(ENV_PATH), 'TELEGRAM_BOT_TOKEN', token)
    set_key(str(ENV_PATH), 'TELEGRAM_CHAT_ID', chat_id)
    print(result)
    print('Saved in the ignored local .env. No message was sent. Next run:')
    print('  .venv/bin/python main.py --send-current-digest')


if __name__ == '__main__':
    try:
        configure()
    except (ValueError, RuntimeError, EOFError, KeyboardInterrupt) as exc:
        print(str(exc) or 'Setup cancelled.')
        raise SystemExit(1) from None
