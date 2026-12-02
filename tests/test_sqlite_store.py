from datetime import date

from reminderbot.sqlite_store import SqliteStore


def test_migration_sets_version_and_is_idempotent(tmp_path):
    path = str(tmp_path / "bot.db")
    SqliteStore(path).add(1, date(2027, 1, 1), "A", (7,), 50)
    store = SqliteStore(path)  # reopen: no second migration, data kept
    assert store.db.execute("PRAGMA user_version").fetchone()[0] == 1
    assert [d.label for d in store.open_deadlines(1)] == ["A"]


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
