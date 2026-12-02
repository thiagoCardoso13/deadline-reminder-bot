"""Which reminders are due today. Pure functions, no clock, no network, no database."""

from dataclasses import dataclass
from datetime import date

from .store import Deadline

OVERDUE = -1  # marker stored once the overdue notice has been sent


@dataclass(frozen=True)
class Reminder:
    chat_id: int
    number: int
    label: str
    due: date
    kind: str  # "reminder" or "overdue"
    mark: tuple[int, ...]  # thresholds to record as sent once the message is delivered


def reached(thresholds: tuple[int, ...], due: date, today: date) -> tuple[int, ...]:
    """Thresholds already reached: 'N days before' is reached once N or fewer days are left."""
    days_left = (due - today).days
    return tuple(t for t in thresholds if days_left <= t)


def due_reminders(items: list[tuple[int, Deadline]], today: date) -> list[Reminder]:
    """At most one message per deadline per run.

    If a run was skipped and several thresholds were passed, one message covers them all
    (the tightest one), and every passed threshold is marked as sent. A deadline with no
    reminder days gets no messages at all. Overdue items get one notice, then silence.
    """
    result = []
    for chat_id, item in items:
        if not item.remind_days or item.done:
            continue
        new = tuple(t for t in reached(item.remind_days, item.due, today) if t not in item.sent)
        overdue = item.due < today
        if overdue and OVERDUE not in item.sent:
            kind, mark = "overdue", (*item.remind_days, OVERDUE)
        elif new and not overdue:
            kind, mark = "reminder", new
        else:
            continue
        result.append(Reminder(chat_id, item.number, item.label, item.due, kind, mark))
    return result
