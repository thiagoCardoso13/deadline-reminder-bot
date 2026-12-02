"""The daily job: find due reminders, send them, record what was delivered."""

from dataclasses import dataclass
from datetime import date
from typing import Protocol

from .messages import text, when
from .reminders import Reminder, due_reminders
from .store import Store


class SendError(Exception):
    """Delivery failed. permanent=True means the chat can never be reached again."""

    def __init__(self, message: str = "", permanent: bool = False):
        super().__init__(message)
        self.permanent = permanent


class Sender(Protocol):
    def send(self, chat_id: int, message: str) -> None: ...


@dataclass
class Summary:
    sent: int = 0
    failed: int = 0
    forgotten: int = 0


def run(store: Store, sender: Sender, today: date) -> Summary:
    """Deliver at least once: a reminder is recorded as sent only after delivery succeeds.

    A failed delivery is retried on the next run. A permanent failure (the user blocked the
    bot) erases that chat's data, since nobody can be reminded any more.
    """
    summary = Summary()
    gone: set[int] = set()
    for reminder in due_reminders(store.all_open_deadlines(), today):
        if reminder.chat_id in gone:
            continue
        try:
            lang = store.get_lang(reminder.chat_id)
            sender.send(reminder.chat_id, _render(reminder, lang, today))
        except SendError as error:
            summary.failed += 1
            if error.permanent:
                store.forget(reminder.chat_id)
                gone.add(reminder.chat_id)
                summary.forgotten += 1
            continue
        store.mark_sent(reminder.chat_id, reminder.number, reminder.mark)
        summary.sent += 1
    return summary


def _render(reminder: Reminder, lang: str, today: date) -> str:
    return text(
        lang, reminder.kind, number=reminder.number, label=reminder.label,
        due=reminder.due.isoformat(), when=when(reminder.due, today, lang),
    )
