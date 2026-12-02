"""Register the webhook with Telegram. Usage: python scripts/set_webhook.py https://<host>/api/webhook

Reads TELEGRAM_TOKEN and WEBHOOK_SECRET from the environment (never from arguments, so they
stay out of the shell history).
"""

import json
import os
import sys
import urllib.request

url = sys.argv[1]
token, secret = os.environ["TELEGRAM_TOKEN"], os.environ["WEBHOOK_SECRET"]
payload = {
    "url": url,
    "secret_token": secret,
    "allowed_updates": ["message", "my_chat_member"],
    "drop_pending_updates": True,
}
request = urllib.request.Request(
    f"https://api.telegram.org/bot{token}/setWebhook",
    data=json.dumps(payload).encode(),
    headers={"content-type": "application/json"},
)
with urllib.request.urlopen(request, timeout=10) as response:
    print(json.load(response))
