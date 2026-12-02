"""HTTP entry points as plain functions: webhook for Telegram, daily cron for reminders."""

import hmac
import json
import logging
import os
from collections.abc import Callable, Mapping
from datetime import date, datetime
from zoneinfo import ZoneInfo

from .core import handle
from .job import Sender, run
from .store import Store
from .telegram import parse_update

log = logging.getLogger("reminderbot")
SPAIN = ZoneInfo("Europe/Madrid")


def today_in_spain() -> date:
    return datetime.now(SPAIN).date()


def _same(a: str, b: str) -> bool:
    return bool(b) and hmac.compare_digest(a.encode(), b.encode())


def webhook(
    body: bytes, headers: Mapping[str, str], secret: str,
    get_store: Callable[[], Store], get_sender: Callable[[], Sender],
    today: Callable[[], date] | None = None,
) -> tuple[int, str]:
    """Handle one Telegram update. Returns (HTTP status, body).

    The store and sender are built only after the secret check passes, so an
    unauthenticated request never touches the database or the Telegram token.
    """
    if not secret:
        return 500, "not configured"
    if not _same(headers.get("x-telegram-bot-api-secret-token", ""), secret):
        return 401, "unauthorized"
    try:
        update = json.loads(body)
        update_id = update["update_id"]
        if not isinstance(update, dict) or not isinstance(update_id, int):
            raise ValueError
    except (ValueError, KeyError, TypeError):
        return 400, "bad request"
    store = get_store()
    if not store.claim_update(update_id):
        return 200, "duplicate"  # Telegram retries; never run a command twice
    kind, chat_id, text = parse_update(update)
    try:
        if kind == "blocked":
            store.forget(chat_id)
        elif kind == "message":
            get_sender().send(chat_id, handle(text, chat_id, store, (today or today_in_spain)()))
    except Exception as error:  # noqa: BLE001 - always answer 200 so Telegram does not retry
        log.error("update failed: %s", type(error).__name__)  # never log message text
    return 200, "ok"


def cron(
    headers: Mapping[str, str], secret: str,
    get_store: Callable[[], Store], get_sender: Callable[[], Sender],
    today: Callable[[], date] | None = None,
) -> tuple[int, str]:
    """Run the daily reminder job. Vercel sends 'Authorization: Bearer <CRON_SECRET>'."""
    if not secret:
        return 500, "not configured"
    if not _same(headers.get("authorization", ""), f"Bearer {secret}"):
        return 401, "unauthorized"
    summary = run(get_store(), get_sender(), (today or today_in_spain)())
    return 200, json.dumps({"sent": summary.sent, "failed": summary.failed,
                            "forgotten": summary.forgotten})


def env(name: str) -> str:
    return os.environ.get(name, "")
