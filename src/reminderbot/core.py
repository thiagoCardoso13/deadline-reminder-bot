"""Command handling. Plain Python: no Telegram, no database driver."""

from datetime import date

from .commands import DEFAULT_REMIND_DAYS, Command, Failure, parse
from .messages import text, when
from .reminders import reached
from .store import MAX_DEADLINES, Deadline, Store


def handle(message: str, chat_id: int, store: Store, today: date | None = None) -> str:
    today = today or date.today()
    lang = store.get_lang(chat_id)
    result = parse(message, today)
    if isinstance(result, Failure):
        return text(lang, result.code, **result.params)
    return _run(result, chat_id, store, today, lang)


def _run(cmd: Command, chat_id: int, store: Store, today: date, lang: str) -> str:
    match cmd.name:
        case "help":
            return text(lang, "help")
        case "add":
            number = store.add(chat_id, cmd.due, cmd.label, DEFAULT_REMIND_DAYS, MAX_DEADLINES)
            if number is None:
                return text(lang, "limit_reached", limit=MAX_DEADLINES)
            store.mark_sent(chat_id, number, reached(DEFAULT_REMIND_DAYS, cmd.due, today))
            return text(
                lang, "saved", number=number, due=cmd.due.isoformat(), label=cmd.label,
                days=_days(DEFAULT_REMIND_DAYS),
            )
        case "list":
            return _list(store.open_deadlines(chat_id), today, lang)
        case "done":
            ok = store.mark_done(chat_id, cmd.item_id)
            return text(lang, "done_ok" if ok else "not_found", number=cmd.item_id)
        case "delete":
            ok = store.delete(chat_id, cmd.item_id)
            return text(lang, "deleted" if ok else "not_found", number=cmd.item_id)
        case "remind":
            item = next((i for i in store.open_deadlines(chat_id) if i.number == cmd.item_id), None)
            if item is None or not store.set_remind_days(chat_id, item.number, cmd.days):
                return text(lang, "not_found", number=cmd.item_id)
            store.mark_sent(chat_id, item.number, reached(cmd.days, item.due, today))
            return text(lang, "remind_ok", number=item.number, days=_days(cmd.days))
        case "lang":
            store.set_lang(chat_id, cmd.lang)
            return text(cmd.lang, "lang_ok")
        case "forget":
            store.forget(chat_id)
            return text(lang, "forgot")
    return text(lang, "unknown")


def _days(days: tuple[int, ...]) -> str:
    return ", ".join(str(d) for d in days)


def _list(items: list[Deadline], today: date, lang: str) -> str:
    if not items:
        return text(lang, "list_empty")
    lines = [text(lang, "list_header")]
    for item in items:
        phrase = when(item.due, today, lang)
        lines.append(f"#{item.number} {item.due.isoformat()} {item.label} ({phrase})")
    return "\n".join(lines)
