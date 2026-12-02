from datetime import date

from reminderbot.core import handle
from reminderbot.sqlite_store import SqliteStore

TODAY = date(2026, 12, 2)


def send(store, message, chat=1):
    return handle(message, chat, store, TODAY)


def test_help_in_three_languages():
    store = SqliteStore()
    assert "/add" in send(store, "/help")
    send(store, "/lang es")
    assert "plazos" in send(store, "/help")
    send(store, "/lang pt")
    assert "prazos" in send(store, "/help")


def test_start_shows_help():
    store = SqliteStore()
    assert send(store, "/start") == send(store, "/help")


def test_unknown_and_empty():
    store = SqliteStore()
    assert "Unknown" in send(store, "/nope")
    assert "Unknown" in send(store, "   ")


def test_error_is_translated():
    store = SqliteStore()
    send(store, "/lang es")
    assert "Esa fecha ya pasó" in send(store, "/add 2020-01-01 x")
    send(store, "/lang pt")
    assert "já passou" in send(store, "/add 2020-01-01 x")


def test_add_and_list_sorted_with_days_left():
    store = SqliteStore()
    assert "Saved #1" in send(store, "/add 2027-03-15 NIE renewal")
    send(store, "/add 2026-12-02 Today thing")
    send(store, "/add 2026-12-03 Tomorrow thing")
    send(store, "/add 15/12/2026 Padron")
    lines = send(store, "/list").splitlines()
    assert lines[0] == "Your open deadlines:"
    assert lines[1] == "#2 2026-12-02 Today thing (today)"
    assert lines[2] == "#3 2026-12-03 Tomorrow thing (tomorrow)"
    assert lines[3] == "#4 2026-12-15 Padron (in 13 days)"
    assert lines[4] == "#1 2027-03-15 NIE renewal (in 103 days)"


def test_empty_list():
    assert "No open" in send(SqliteStore(), "/list")


def test_done_hides_from_list():
    store = SqliteStore()
    send(store, "/add 2027-01-01 A")
    assert "Marked #1" in send(store, "/done 1")
    assert "No open" in send(store, "/list")


def test_delete_and_numbers_are_not_reused():
    store = SqliteStore()
    send(store, "/add 2027-01-01 A")
    assert "Deleted #1" in send(store, "/delete 1")
    assert "Saved #2" in send(store, "/add 2027-01-01 B")


def test_not_found():
    store = SqliteStore()
    assert "could not find #9" in send(store, "/done 9")
    assert "could not find #9" in send(store, "/delete 9")
    assert "could not find #9" in send(store, "/remind 9 7")


def test_chats_are_isolated():
    store = SqliteStore()
    send(store, "/add 2027-01-01 Mine", chat=1)
    assert "No open" in send(store, "/list", chat=2)
    assert "could not find #1" in send(store, "/delete 1", chat=2)
    assert "Mine" in send(store, "/list", chat=1)


def test_limit_per_chat():
    store = SqliteStore()
    for _ in range(50):
        assert "Saved" in send(store, "/add 2027-01-01 X")
    assert "maximum" in send(store, "/add 2027-01-01 X")
    assert "Saved" in send(store, "/add 2027-01-01 X", chat=2)


def test_overdue_item_is_flagged():
    store = SqliteStore()
    store.add(1, date(2026, 11, 30), "Late", (7,), 50)
    assert "(2 days ago, overdue)" in send(store, "/list")


def test_remind_updates_days():
    store = SqliteStore()
    send(store, "/add 2027-01-01 A")
    assert "14, 3" in send(store, "/remind 1 14,3")
    assert store.open_deadlines(1)[0].remind_days == (14, 3)


def test_lang_persists_and_forget_erases():
    store = SqliteStore()
    assert "Idioma" in send(store, "/lang es")
    send(store, "/add 2027-01-01 A")
    assert "borró" in send(store, "/forget")
    assert store.open_deadlines(1) == []
    assert store.get_lang(1) == "en"
    assert store.db.execute("SELECT COUNT(*) FROM chats").fetchone()[0] == 0
