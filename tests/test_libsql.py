"""The store works on a libSQL connection too (the driver used against Turso when deployed)."""

from datetime import date

import pytest

from reminderbot.core import handle
from reminderbot.sqlite_store import MIGRATIONS, SqliteStore

libsql = pytest.importorskip("libsql")


def test_commands_on_libsql(tmp_path):
    store = SqliteStore(connection=libsql.connect(str(tmp_path / "bot.db")))
    today = date(2026, 12, 2)
    assert "Saved #1" in handle("/add 2027-01-01 A", 1, store, today)
    assert "A (in 30 days)" in handle("/list", 1, store, today)
    assert store.claim_update(10) and not store.claim_update(10)
    assert "Marked #1" in handle("/done 1", 1, store, today)
    handle("/forget", 1, store, today)
    assert store.open_deadlines(1) == []
    version = store.db.execute("SELECT MAX(version) FROM schema_version").fetchone()[0]
    assert version == len(MIGRATIONS)
