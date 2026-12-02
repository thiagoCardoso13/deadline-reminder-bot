from datetime import date

from reminderbot.core import handle
from reminderbot.job import SendError, run
from reminderbot.sqlite_store import SqliteStore

TODAY = date(2026, 12, 2)


class FakeSender:
    def __init__(self, fail=None):
        self.messages = []
        self.fail = fail or {}

    def send(self, chat_id, message):
        if chat_id in self.fail:
            raise self.fail[chat_id]
        self.messages.append((chat_id, message))


def send_cmd(store, message, chat=1, today=TODAY):
    return handle(message, chat, store, today)


def test_adding_does_not_trigger_reached_thresholds():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 Padron")  # 18 days: the 30 day reminder is already past
    assert run(store, FakeSender(), TODAY).sent == 0


def test_reminder_arrives_on_the_day_and_only_once():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 Padron")
    sender = FakeSender()
    assert run(store, sender, date(2026, 12, 12)).sent == 0
    assert run(store, sender, date(2026, 12, 13)).sent == 1
    assert run(store, sender, date(2026, 12, 13)).sent == 0  # second run, same day
    assert sender.messages == [
        (1, "Reminder #1 Padron (2026-12-20): in 7 days."),
    ]


def test_overdue_notice_then_silence():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-05 Late")
    sender = FakeSender()
    run(store, sender, date(2026, 12, 6))
    run(store, sender, date(2026, 12, 7))
    assert [m for _, m in sender.messages if m.startswith("Overdue")] == [
        "Overdue #1 Late (2026-12-05): yesterday, overdue. Use /done 1 or /delete 1."
    ]
    assert len(sender.messages) == 1


def test_message_uses_chat_language():
    store = SqliteStore()
    send_cmd(store, "/lang es")
    send_cmd(store, "/add 2026-12-20 Padrón")
    sender = FakeSender()
    run(store, sender, date(2026, 12, 13))
    assert sender.messages[0][1] == "Aviso #1 Padrón (2026-12-20): en 7 días."


def test_failed_delivery_is_retried_next_run():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 Padron")
    day = date(2026, 12, 13)
    summary = run(store, FakeSender(fail={1: SendError("timeout")}), day)
    assert (summary.sent, summary.failed, summary.forgotten) == (0, 1, 0)
    retry = FakeSender()
    assert run(store, retry, day).sent == 1


def test_one_failure_does_not_block_other_chats():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 A", chat=1)
    send_cmd(store, "/add 2026-12-20 B", chat=2)
    sender = FakeSender(fail={1: SendError("boom")})
    summary = run(store, sender, date(2026, 12, 13))
    assert (summary.sent, summary.failed) == (1, 1)
    assert sender.messages[0][0] == 2


def test_permanent_failure_forgets_the_chat():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 A")
    send_cmd(store, "/add 2026-12-20 B")
    summary = run(store, FakeSender(fail={1: SendError("blocked", permanent=True)}),
                  date(2026, 12, 13))
    assert summary.forgotten == 1
    assert store.open_deadlines(1) == []


def test_remind_resets_sent_and_skips_reached():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 A")
    sender = FakeSender()
    run(store, sender, date(2026, 12, 13))  # 7 day reminder sent
    send_cmd(store, "/remind 1 10,3", today=date(2026, 12, 13))  # 10 already reached
    assert run(store, sender, date(2026, 12, 13)).sent == 0
    assert run(store, sender, date(2026, 12, 17)).sent == 1  # 3 days left
    assert len(sender.messages) == 2


def test_remind_on_done_item_is_not_found():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 A")
    send_cmd(store, "/done 1")
    assert "could not find #1" in send_cmd(store, "/remind 1 5")


def test_done_and_deleted_get_no_reminders():
    store = SqliteStore()
    send_cmd(store, "/add 2026-12-20 A")
    send_cmd(store, "/add 2026-12-20 B")
    send_cmd(store, "/done 1")
    send_cmd(store, "/delete 2")
    assert run(store, FakeSender(), date(2026, 12, 13)).sent == 0
