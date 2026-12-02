from datetime import date

from reminderbot.reminders import OVERDUE, due_reminders, reached
from reminderbot.store import Deadline

TODAY = date(2026, 12, 2)


def item(due, days=(30, 7, 1), sent=(), done=False):
    return (1, Deadline(1, due, "NIE", days, done, frozenset(sent)))


def kinds(items):
    return [(r.kind, r.mark) for r in due_reminders(items, TODAY)]


def test_reached():
    assert reached((30, 7, 1), date(2026, 12, 9), TODAY) == (30, 7)
    assert reached((30, 7, 1), date(2027, 6, 1), TODAY) == ()
    assert reached((0,), TODAY, TODAY) == (0,)


def test_exact_day_triggers():
    assert kinds([item(date(2026, 12, 9))]) == [("reminder", (30, 7))]


def test_nothing_before_first_threshold():
    assert kinds([item(date(2027, 2, 1))]) == []


def test_already_sent_is_skipped():
    assert kinds([item(date(2026, 12, 9), sent=(30, 7))]) == []


def test_next_threshold_only_marks_new():
    assert kinds([item(date(2026, 12, 3), sent=(30, 7))]) == [("reminder", (1,))]


def test_missed_days_give_one_message_marking_all():
    assert kinds([item(date(2026, 12, 3))]) == [("reminder", (30, 7, 1))]


def test_due_today_with_zero_threshold():
    assert kinds([item(TODAY, days=(0,))]) == [("reminder", (0,))]


def test_overdue_once():
    assert kinds([item(date(2026, 12, 1))]) == [("overdue", (30, 7, 1, OVERDUE))]
    assert kinds([item(date(2026, 12, 1), sent=(30, 7, 1, OVERDUE))]) == []


def test_overdue_after_partial_reminders():
    assert kinds([item(date(2026, 11, 20), sent=(30,))]) == [("overdue", (30, 7, 1, OVERDUE))]


def test_no_reminder_days_means_silence():
    assert kinds([item(date(2026, 12, 3), days=())]) == []
    assert kinds([item(date(2026, 11, 1), days=())]) == []


def test_done_is_skipped():
    assert kinds([item(date(2026, 12, 3), done=True)]) == []
