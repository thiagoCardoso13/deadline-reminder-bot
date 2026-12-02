"""Telegram Bot API: read incoming updates and send messages. Standard library only."""

import json
import urllib.error
import urllib.request

from .job import SendError

API = "https://api.telegram.org"
MAX_MESSAGE = 4000  # Telegram's limit is 4096 characters; stay under it


def parse_update(update: dict) -> tuple[str, int, str]:
    """Return (kind, chat_id, text).

    kind is "message" for a text message in a private chat, "blocked" when the user blocked
    the bot, and "ignore" for everything else (groups, photos, edits, other update types).
    """
    if message := update.get("message"):
        chat = message.get("chat") or {}
        text = message.get("text")
        private = chat.get("type") == "private" and isinstance(chat.get("id"), int)
        if private and isinstance(text, str):
            return "message", chat["id"], text
    elif change := update.get("my_chat_member"):
        chat = change.get("chat") or {}
        status = (change.get("new_chat_member") or {}).get("status")
        private = chat.get("type") == "private" and isinstance(chat.get("id"), int)
        if private and status == "kicked":
            return "blocked", chat["id"], ""
    return "ignore", 0, ""


def split_message(text: str, limit: int = MAX_MESSAGE) -> list[str]:
    """Cut at line breaks so a long list never exceeds the Telegram message limit."""
    parts, current = [], ""
    for line in text.split("\n"):
        line = line[:limit]
        if current and len(current) + 1 + len(line) > limit:
            parts.append(current)
            current = line
        else:
            current = f"{current}\n{line}" if current else line
    parts.append(current)
    return parts


class TelegramSender:
    def __init__(self, token: str, opener=urllib.request.urlopen):
        self._url = f"{API}/bot{token}/sendMessage"
        self._open = opener

    def send(self, chat_id: int, message: str) -> None:
        for part in split_message(message):
            self._post({"chat_id": chat_id, "text": part})

    def _post(self, payload: dict) -> None:
        request = urllib.request.Request(
            self._url,
            data=json.dumps(payload).encode(),
            headers={"content-type": "application/json"},
        )
        try:
            with self._open(request, timeout=10):
                pass
        except urllib.error.HTTPError as error:
            # 403 means the user blocked the bot or deleted the chat. Never include the URL
            # in the error: it contains the bot token.
            raise SendError(f"telegram http {error.code}", permanent=error.code == 403) from None
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise SendError(f"telegram {type(error).__name__}") from None
