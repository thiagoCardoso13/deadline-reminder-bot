"""The Vercel handlers, run for real on a local HTTP server with a fake store and sender."""

import json
import sqlite3
import sys
import threading
import urllib.error
import urllib.request
from datetime import date
from http.server import HTTPServer
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from api import cron as cron_api  # noqa: E402
from api import webhook as webhook_api  # noqa: E402
from reminderbot import wiring  # noqa: E402
from reminderbot.sqlite_store import SqliteStore  # noqa: E402


class FakeSender:
    def __init__(self):
        self.messages = []

    def send(self, chat_id, message):
        self.messages.append((chat_id, message))


@pytest.fixture
def server(monkeypatch):
    connection = sqlite3.connect(":memory:", check_same_thread=False)
    store, sender = SqliteStore(connection=connection), FakeSender()
    monkeypatch.setattr(wiring, "get_store", lambda: store)
    monkeypatch.setattr(wiring, "get_sender", lambda: sender)
    monkeypatch.setenv("WEBHOOK_SECRET", "hook-secret")
    monkeypatch.setenv("CRON_SECRET", "cron-secret")
    servers = []

    def start(handler):
        httpd = HTTPServer(("127.0.0.1", 0), handler)
        threading.Thread(target=httpd.serve_forever, daemon=True).start()
        servers.append(httpd)
        return f"http://127.0.0.1:{httpd.server_port}"

    yield start, store, sender
    for httpd in servers:
        httpd.shutdown()
        httpd.server_close()


def request(url, data=None, headers=None, method=None):
    req = urllib.request.Request(url, data=data, headers=headers or {}, method=method)
    try:
        with urllib.request.urlopen(req, timeout=5) as response:
            return response.status, response.read().decode()
    except urllib.error.HTTPError as error:
        return error.code, error.read().decode()


def test_webhook_end_to_end(server, monkeypatch):
    start, store, sender = server
    monkeypatch.setattr("reminderbot.web.today_in_spain", lambda: date(2026, 12, 2))
    url = start(webhook_api.handler)
    body = json.dumps({"update_id": 1, "message": {
        "chat": {"id": 9, "type": "private"}, "text": "/add 2030-01-01 NIE"}}).encode()
    good = {"X-Telegram-Bot-Api-Secret-Token": "hook-secret", "Content-Type": "application/json"}
    assert request(url, body, {"Content-Type": "application/json"}, "POST")[0] == 401
    assert request(url, body, good, "POST") == (200, "ok")
    assert sender.messages[0][0] == 9 and "Saved #1" in sender.messages[0][1]
    assert request(url, body, good, "POST") == (200, "duplicate")


def test_webhook_rejects_oversized_body(server):
    start, _, _ = server
    url = start(webhook_api.handler)
    assert request(url, b"x" * (70 * 1024), {"X-Telegram-Bot-Api-Secret-Token": "hook-secret"},
                   "POST")[0] == 400


def test_cron_end_to_end(server, monkeypatch):
    start, store, sender = server
    store.add(3, date(2026, 12, 9), "NIE", (7,), 50)
    monkeypatch.setattr("reminderbot.web.today_in_spain", lambda: date(2026, 12, 2))
    url = start(cron_api.handler)
    assert request(url)[0] == 401
    status, text = request(url, headers={"Authorization": "Bearer cron-secret"})
    assert status == 200 and json.loads(text)["sent"] == 1
    assert sender.messages[0][0] == 3
