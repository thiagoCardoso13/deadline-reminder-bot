"""Date parsing. ISO (2027-03-15) or day first (15/03/2027, 15-03-2027, 15.03.2027)."""

import re
from datetime import date

ISO = re.compile(r"^(\d{4})-(\d{1,2})-(\d{1,2})$")
DAY_FIRST = re.compile(r"^(\d{1,2})[/.-](\d{1,2})[/.-](\d{4})$")


def parse_date(text: str) -> date | None:
    """Return the date, or None if the text is not a real calendar date."""
    text = text.strip()
    if m := ISO.match(text):
        year, month, day = (int(g) for g in m.groups())
    elif m := DAY_FIRST.match(text):
        day, month, year = (int(g) for g in m.groups())
    else:
        return None
    try:
        return date(year, month, day)
    except ValueError:
        return None
