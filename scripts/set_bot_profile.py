"""Set the bot's command menu and short description in Telegram.

Usage: python scripts/set_bot_profile.py   (reads TELEGRAM_TOKEN from the environment)
"""

import json
import os
import urllib.request

TOKEN = os.environ["TELEGRAM_TOKEN"]
COMMANDS = [
    ("add", "Add a deadline: /add 2027-03-15 NIE renewal"),
    ("list", "Show your open deadlines"),
    ("done", "Mark a deadline as done: /done 1"),
    ("delete", "Delete a deadline: /delete 1"),
    ("remind", "Choose reminder days: /remind 1 30,7,1"),
    ("lang", "Language: /lang en, es or pt"),
    ("forget", "Erase everything stored about this chat"),
    ("help", "How it works"),
]
DESCRIPTION = (
    "Reminds you of paperwork deadlines in Spain: NIE, renewals, appointments. "
    "English, Spanish and Portuguese. Open source."
)


def call(method: str, payload: dict) -> None:
    request = urllib.request.Request(
        f"https://api.telegram.org/bot{TOKEN}/{method}",
        data=json.dumps(payload).encode(),
        headers={"content-type": "application/json"},
    )
    with urllib.request.urlopen(request, timeout=10) as response:
        print(method, json.load(response)["ok"])


call("setMyCommands", {"commands": [{"command": c, "description": d} for c, d in COMMANDS]})
call("setMyDescription", {"description": DESCRIPTION})
