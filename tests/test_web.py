import json
from datetime import date

from reminderbot.sqlite_store import SqliteStore
from reminderbot.web import cron, webhook

TODAY = date(2026, 12, 2)
SECRET = "s3cret-_"
HEAD = {"x-telegram-bot-api-secret-token": SECRET}


class FakeSender:
    def __init__(self):
        self.messages = []

    def send(self, chat_id, message):
        self.messages.append((chat_id, message))


def update(update_id, text, chat_id=1, kind="private"):
    return json.dumps({"update_id": update_id,
                       "message": {"chat": {"id": chat_id, "type": kind}, "text": text}}).encode()


def call(body, store, sender, headers=HEAD, secret=SECRET):
    return webhook(body, headers, secret, lambda: store, lambda: sender, lambda: TODAY)


def test_wrong_or_missing_secret_is_rejected_without_touching_anything():
    def boom():
        raise AssertionError("must not be built")
    for headers in ({}, {"x-telegram-bot-api-secret-token": "nope"}):
        assert webhook(update(1, "/list"), headers, SECRET, boom, boom) == (401, "unauthorized")


def test_unconfigured_secret_fails_closed():
    assert call(update(1, "/list"), SqliteStore(), FakeSender(), headers={}, secret="")[0] == 500
    assert call(update(1, "/list"), SqliteStore(), FakeSender(), secret="")[0] == 500


def test_bad_bodies():
    store, sender = SqliteStore(), FakeSender()
    for body in (b"", b"not json", b"[]", b"5", b"{}", b'{"update_id": "1"}'):
        assert call(body, store, sender)[0] == 400


def test_message_gets_a_reply():
    store, sender = SqliteStore(), FakeSender()
    assert call(update(1, "/add 2027-01-01 A"), store, sender) == (200, "ok")
    assert sender.messages == [(1, "Saved #1: 2027-01-01 A. Reminders, days before: 30, 7, 1.")]


def test_replayed_update_runs_once():
    store, sender = SqliteStore(), FakeSender()
    call(update(5, "/add 2027-01-01 A"), store, sender)
    assert call(update(5, "/add 2027-01-01 A"), store, sender) == (200, "duplicate")
    assert call(update(4, "/add 2027-01-01 B"), store, sender) == (200, "duplicate")  # older
    assert len(store.open_deadlines(1)) == 1
    assert len(sender.messages) == 1


def test_group_chat_is_ignored():
    store, sender = SqliteStore(), FakeSender()
    assert call(update(1, "/add 2027-01-01 A", kind="group"), store, sender)[0] == 200
    assert sender.messages == [] and store.open_deadlines(1) == []


def test_blocking_the_bot_erases_the_chat():
    store, sender = SqliteStore(), FakeSender()
    call(update(1, "/add 2027-01-01 A"), store, sender)
    body = json.dumps({"update_id": 2, "my_chat_member": {
        "chat": {"id": 1, "type": "private"}, "new_chat_member": {"status": "kicked"}}}).encode()
    assert call(body, store, sender) == (200, "ok")
    assert store.open_deadlines(1) == []


def test_internal_error_still_answers_200_and_does_not_log_text(caplog):
    class Broken(FakeSender):
        def send(self, chat_id, message):
            raise RuntimeError("secret text " + message)

    assert call(update(1, "/list"), SqliteStore(), Broken())[0] == 200
    assert "secret text" not in caplog.text and "RuntimeError" in caplog.text


def test_cron_requires_bearer_secret():
    store, sender = SqliteStore(), FakeSender()
    run = lambda h, s=SECRET: cron(h, s, lambda: store, lambda: sender, lambda: TODAY)  # noqa: E731
    assert run({})[0] == 401
    assert run({"authorization": "Bearer wrong"})[0] == 401
    assert run({"authorization": SECRET})[0] == 401
    assert run({"authorization": f"Bearer {SECRET}"}, "")[0] == 500


def test_cron_sends_due_reminders_once():
    store, sender = SqliteStore(), FakeSender()
    store.add(1, date(2026, 12, 9), "NIE", (7,), 50)
    headers = {"authorization": f"Bearer {SECRET}"}
    status, body = cron(headers, SECRET, lambda: store, lambda: sender, lambda: TODAY)
    assert (status, json.loads(body)) == (200, {"sent": 1, "failed": 0, "forgotten": 0})
    again = cron(headers, SECRET, lambda: store, lambda: sender, lambda: TODAY)
    assert json.loads(again[1])["sent"] == 0
    assert "Reminder #1 NIE" in sender.messages[0][1]
