import io
import json
import urllib.error

import pytest

from reminderbot.job import SendError
from reminderbot.telegram import TelegramSender, parse_update, split_message


def private(text="/list", chat_id=7):
    return {"update_id": 1, "message": {"chat": {"id": chat_id, "type": "private"}, "text": text}}


def test_private_text_message():
    assert parse_update(private("/add 2027-01-01 A")) == ("message", 7, "/add 2027-01-01 A")


def test_group_messages_are_ignored():
    update = private()
    update["message"]["chat"]["type"] = "group"
    assert parse_update(update)[0] == "ignore"


def test_non_text_and_other_updates_are_ignored():
    no_text = {"update_id": 1, "message": {"chat": {"id": 7, "type": "private"}}}
    assert parse_update(no_text)[0] == "ignore"
    assert parse_update({"update_id": 1, "edited_message": {}})[0] == "ignore"
    assert parse_update({"update_id": 1})[0] == "ignore"
    text_id = {"update_id": 1, "message": {"chat": {"id": "7", "type": "private"}, "text": "x"}}
    assert parse_update(text_id)[0] == "ignore"


def block(status):
    return {"update_id": 1, "my_chat_member": {
        "chat": {"id": 7, "type": "private"}, "new_chat_member": {"status": status}}}


def test_blocked_and_unblocked():
    assert parse_update(block("kicked")) == ("blocked", 7, "")
    assert parse_update(block("member"))[0] == "ignore"


def test_split_short_text_is_untouched():
    assert split_message("a\nb") == ["a\nb"]


def test_split_long_list_at_line_breaks():
    lines = [f"#{i} " + "x" * 100 for i in range(50)]
    parts = split_message("\n".join(lines), limit=1000)
    assert all(len(p) <= 1000 for p in parts)
    assert "\n".join(parts) == "\n".join(lines)
    assert len(parts) > 1


def test_split_overlong_single_line_is_cut():
    assert all(len(p) <= 10 for p in split_message("x" * 50, limit=10))


class Opener:
    def __init__(self, error=None):
        self.requests, self.error = [], error

    def __call__(self, request, timeout):
        self.requests.append((request, timeout))
        if self.error:
            raise self.error
        return io.BytesIO()


def test_send_posts_json():
    opener = Opener()
    TelegramSender("TOKEN", opener).send(5, "hola")
    request, timeout = opener.requests[0]
    assert request.full_url == "https://api.telegram.org/botTOKEN/sendMessage"
    assert json.loads(request.data) == {"chat_id": 5, "text": "hola"}
    assert timeout == 10


def http_error(code):
    url = "https://api.telegram.org/botSECRET/sendMessage"
    return urllib.error.HTTPError(url, code, "x", {}, None)


def test_403_is_permanent_and_hides_token():
    with pytest.raises(SendError) as info:
        TelegramSender("SECRET", Opener(http_error(403))).send(5, "x")
    assert info.value.permanent
    assert "SECRET" not in str(info.value)


def test_other_errors_are_retryable():
    for error in (http_error(500), urllib.error.URLError("down"), TimeoutError()):
        with pytest.raises(SendError) as info:
            TelegramSender("SECRET", Opener(error)).send(5, "x")
        assert not info.value.permanent
        assert "SECRET" not in str(info.value)
