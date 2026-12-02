"""Storage interface and the record type. The core only knows this, not SQLite."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol

MAX_DEADLINES = 50


@dataclass(frozen=True)
class Deadline:
    number: int  # numbered per chat, never reused
    due: date
    label: str
    remind_days: tuple[int, ...]
    done: bool = False
    sent: frozenset[int] = frozenset()  # reminder thresholds already sent; -1 = overdue notice


class Store(Protocol):
    def add(
        self, chat_id: int, due: date, label: str, remind_days: tuple[int, ...], limit: int
    ) -> int | None:
        """Save a deadline and return its number, or None if the chat is at the limit."""

    def open_deadlines(self, chat_id: int) -> list[Deadline]:
        """Deadlines not done, soonest first."""

    def all_open_deadlines(self) -> list[tuple[int, Deadline]]:
        """Open deadlines of every chat, as (chat_id, deadline)."""

    def mark_sent(self, chat_id: int, number: int, thresholds: tuple[int, ...]) -> None: ...

    def mark_done(self, chat_id: int, number: int) -> bool: ...

    def delete(self, chat_id: int, number: int) -> bool: ...

    def set_remind_days(self, chat_id: int, number: int, days: tuple[int, ...]) -> bool:
        """Change the days and forget which reminders were sent."""

    def get_lang(self, chat_id: int) -> str: ...

    def set_lang(self, chat_id: int, lang: str) -> None: ...

    def claim_update(self, update_id: int) -> bool:
        """Record a Telegram update id; False if it, or a newer one, was already seen."""

    def forget(self, chat_id: int) -> None:
        """Erase everything stored about the chat."""
