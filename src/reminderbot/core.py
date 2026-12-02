"""Command handling. Plain Python: no Telegram, no database."""

HELP = {
    "en": (
        "I remind you of paperwork deadlines.\n"
        "/add 2027-03-15 NIE renewal\n/list\n/done <id>\n/delete <id>\n"
        "/remind <id> 30,7,1\n/lang en|es|pt\n/forget"
    ),
}


def handle(text: str, chat_id: int) -> str:
    command = text.strip().split(maxsplit=1)[0].lower() if text.strip() else ""
    if command in ("/start", "/help"):
        return HELP["en"]
    return "Unknown command. Send /help."
