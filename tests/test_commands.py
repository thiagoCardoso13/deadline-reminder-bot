from datetime import date

from reminderbot.commands import Command, Failure, parse

TODAY = date(2026, 12, 2)


def test_add():
    cmd = parse("/add 15/03/2027   NIE   renewal", TODAY)
    assert cmd == Command("add", due=date(2027, 3, 15), label="NIE renewal")


def test_add_today_is_allowed():
    assert isinstance(parse("/add 2026-12-02 today", TODAY), Command)


def test_add_errors():
    assert parse("/add", TODAY) == Failure("add_usage")
    assert parse("/add 2027-03-15", TODAY) == Failure("add_usage")
    assert parse("/add soon NIE", TODAY).code == "bad_date"
    assert parse("/add 2026-12-01 NIE", TODAY).code == "past_date"
    assert parse("/add 2040-01-01 NIE", TODAY).code == "far_date"
    assert parse("/add 2027-01-01 " + "x" * 81, TODAY).code == "label_long"


def test_add_label_at_limit():
    assert isinstance(parse("/add 2027-01-01 " + "x" * 80, TODAY), Command)


def test_bot_suffix_and_case():
    assert parse("/LIST@MyBot", TODAY) == Command("list")


def test_simple_commands():
    assert parse("/forget", TODAY) == Command("forget")
    assert parse("/start", TODAY) == Command("help")


def test_done_and_delete():
    assert parse("/done 3", TODAY) == Command("done", item_id=3)
    assert parse("/delete 12", TODAY) == Command("delete", item_id=12)
    assert parse("/done", TODAY).code == "id_usage"
    assert parse("/done abc", TODAY).code == "id_usage"
    assert parse("/done -1", TODAY).code == "id_usage"
    assert parse("/done 1234567890", TODAY).code == "id_usage"


def test_remind():
    cmd = parse("/remind 2 1,30,7,7", TODAY)
    assert cmd == Command("remind", item_id=2, days=(30, 7, 1))
    assert parse("/remind 2 0", TODAY).days == (0,)


def test_remind_errors():
    assert parse("/remind", TODAY).code == "remind_usage"
    assert parse("/remind 2", TODAY).code == "remind_usage"
    assert parse("/remind x 7", TODAY).code == "remind_usage"
    assert parse("/remind 2 7,x", TODAY).code == "bad_days"
    assert parse("/remind 2 366", TODAY).code == "bad_days"
    assert parse("/remind 2 1,2,3,4,5,6", TODAY).code == "many_days"


def test_lang():
    assert parse("/lang ES", TODAY) == Command("lang", lang="es")
    assert parse("/lang fr", TODAY).code == "lang_usage"
    assert parse("/lang", TODAY).code == "lang_usage"


def test_not_a_command():
    assert parse("hello", TODAY).code == "unknown"
