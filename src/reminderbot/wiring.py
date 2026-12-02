"""Build the real store and sender from environment variables (deployment only)."""

import os

from .sqlite_store import SqliteStore
from .telegram import TelegramSender

_store = None


def get_store() -> SqliteStore:
    """One connection per warm function instance; migrations run on the first request."""
    global _store
    if _store is None:
        import libsql  # only needed when deployed

        connection = libsql.connect(
            os.environ["TURSO_DATABASE_URL"], auth_token=os.environ["TURSO_AUTH_TOKEN"]
        )
        _store = SqliteStore(connection=connection)
    return _store


def get_sender() -> TelegramSender:
    return TelegramSender(os.environ["TELEGRAM_TOKEN"])
