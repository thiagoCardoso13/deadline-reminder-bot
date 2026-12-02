from datetime import date

import pytest

from reminderbot.dates import parse_date


@pytest.mark.parametrize(
    "text",
    ["2027-03-15", "15/03/2027", "15-03-2027", "15.03.2027", "15/3/2027", " 2027-3-15 "],
)
def test_accepted_formats(text):
    assert parse_date(text) == date(2027, 3, 15)


def test_day_first_not_month_first():
    assert parse_date("03/04/2027") == date(2027, 4, 3)


@pytest.mark.parametrize(
    "text", ["", "tomorrow", "2027-02-30", "31/04/2027", "2027/03/15", "15/03/27", "1/1/10000"]
)
def test_rejected(text):
    assert parse_date(text) is None


def test_leap_day():
    assert parse_date("29/02/2028") == date(2028, 2, 29)
    assert parse_date("29/02/2027") is None
