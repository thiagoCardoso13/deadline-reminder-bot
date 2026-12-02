"""Command handling. Plain Python: no Telegram, no database."""

from datetime import date

from .commands import Command, Failure, parse
from .messages import text


def handle(message: str, chat_id: int, today: date | None = None, lang: str = "en") -> str:
    result = parse(message, today or date.today())
    if isinstance(result, Failure):
        return text(lang, result.code, **result.params)
    if result.name == "help":
        return text(lang, "help")
    return text(lang, "not_ready")  # storage arrives in phase 2


__all__ = ["Command", "handle"]
