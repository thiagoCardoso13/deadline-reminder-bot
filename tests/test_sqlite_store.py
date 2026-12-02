import sqlite3
from datetime import date

from reminderbot.sqlite_store import MIGRATIONS, SqliteStore


def test_migration_sets_version_and_is_idempotent(tmp_path):
    path = str(tmp_path / "bot.db")
    SqliteStore(path).add(1, date(2027, 1, 1), "A", (7,), 50)
    store = SqliteStore(path)  # reopen: no second migration, data kept
    assert store.db.execute("PRAGMA user_version").fetchone()[0] == len(MIGRATIONS)
    assert [d.label for d in store.open_deadlines(1)] == ["A"]


def test_upgrade_from_version_one_keeps_data(tmp_path):
    path = str(tmp_path / "old.db")
    old = sqlite3.connect(path)
    old.executescript(MIGRATIONS[0])
    old.execute("PRAGMA user_version = 1")
    old.execute("INSERT INTO chats (chat_id, next_number) VALUES (1, 2)")
    old.execute("INSERT INTO deadlines VALUES (1, 1, '2027-01-01', 'Old', '7', 0)")
    old.commit()
    old.close()
    store = SqliteStore(path)
    assert store.db.execute("PRAGMA user_version").fetchone()[0] == len(MIGRATIONS)
    assert [d.label for d in store.open_deadlines(1)] == ["Old"]


def test_round_trip():
    store = SqliteStore()
    number = store.add(5, date(2027, 2, 3), "Cita médica ñ", (30, 7, 1), 50)
    item = store.open_deadlines(5)[0]
    assert (item.number, item.due, item.label, item.remind_days) == (
        number, date(2027, 2, 3), "Cita médica ñ", (30, 7, 1),
    )


def test_empty_remind_days_round_trip():
    store = SqliteStore()
    store.add(1, date(2027, 1, 1), "A", (), 50)
    assert store.open_deadlines(1)[0].remind_days == ()


def test_sql_injection_text_is_just_text():
    store = SqliteStore()
    store.add(1, date(2027, 1, 1), "x'); DROP TABLE deadlines;--", (7,), 50)
    assert len(store.open_deadlines(1)) == 1
