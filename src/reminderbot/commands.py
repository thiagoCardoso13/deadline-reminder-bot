"""Turn a message into a command, or into an error code with its parameters."""

from dataclasses import dataclass, field
from datetime import date

from .dates import parse_date
from .messages import LANGS

MAX_LABEL = 80
MAX_YEARS_AHEAD = 10
MAX_REMIND_DAYS = 365
MAX_REMIND_VALUES = 5
DEFAULT_REMIND_DAYS = (30, 7, 1)


@dataclass(frozen=True)
class Command:
    name: str
    due: date | None = None
    label: str = ""
    item_id: int | None = None
    days: tuple[int, ...] = ()
    lang: str = ""


@dataclass(frozen=True)
class Failure:
    code: str
    params: dict = field(default_factory=dict)


def parse(text: str, today: date) -> Command | Failure:
    parts = text.strip().split(maxsplit=1)
    if not parts or not parts[0].startswith("/"):
        return Failure("unknown")
    name = parts[0].lower().split("@")[0]  # "/list@MyBot" in group chats
    rest = parts[1].strip() if len(parts) > 1 else ""
    match name:
        case "/start" | "/help":
            return Command("help")
        case "/list" | "/forget":
            return Command(name[1:])
        case "/add":
            return _add(rest, today)
        case "/done" | "/delete":
            return _with_id(name, rest)
        case "/remind":
            return _remind(rest)
        case "/lang":
            lang = rest.lower()
            return Command("lang", lang=lang) if lang in LANGS else Failure("lang_usage")
    return Failure("unknown")


def _add(rest: str, today: date) -> Command | Failure:
    pieces = rest.split(maxsplit=1)
    if len(pieces) < 2:
        return Failure("add_usage")
    due = parse_date(pieces[0])
    if due is None:
        return Failure("bad_date", {"value": pieces[0][:20]})
    if due < today:
        return Failure("past_date")
    if due > _years_later(today, MAX_YEARS_AHEAD):
        return Failure("far_date", {"years": MAX_YEARS_AHEAD})
    label = " ".join(pieces[1].split())
    if len(label) > MAX_LABEL:
        return Failure("label_long", {"limit": MAX_LABEL})
    return Command("add", due=due, label=label)


def _years_later(day: date, years: int) -> date:
    try:
        return day.replace(year=day.year + years)
    except ValueError:  # 29 February
        return day.replace(year=day.year + years, day=28)


def _parse_id(text: str) -> int | None:
    return int(text) if text.isascii() and text.isdigit() and len(text) <= 9 else None


def _with_id(name: str, rest: str) -> Command | Failure:
    item_id = _parse_id(rest)
    if item_id is None:
        return Failure("id_usage", {"command": name})
    return Command(name[1:], item_id=item_id)


def _remind(rest: str) -> Command | Failure:
    pieces = rest.split()
    limits = {"limit": MAX_REMIND_VALUES, "max_days": MAX_REMIND_DAYS}
    if len(pieces) != 2 or _parse_id(pieces[0]) is None:
        return Failure("remind_usage", limits)
    values = pieces[1].split(",")
    if len(values) > MAX_REMIND_VALUES:
        return Failure("many_days", limits)
    days = [_parse_id(v) for v in values]
    if any(d is None or d > MAX_REMIND_DAYS for d in days):
        return Failure("bad_days", limits)
    ordered = tuple(sorted(set(days), reverse=True))
    return Command("remind", item_id=_parse_id(pieces[0]), days=ordered)
