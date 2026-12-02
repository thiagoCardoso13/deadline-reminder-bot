"""Vercel function: Telegram sends every update here (POST)."""

import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from reminderbot import web, wiring  # noqa: E402

MAX_BODY = 64 * 1024


class handler(BaseHTTPRequestHandler):  # noqa: N801 - Vercel looks for this name
    def do_POST(self):
        try:
            length = int(self.headers.get("content-length", 0))
        except ValueError:
            length = -1
        if not 0 <= length <= MAX_BODY:
            status, text = 400, "bad request"
        else:
            status, text = web.webhook(
                self.rfile.read(length),
                {k.lower(): v for k, v in self.headers.items()},
                web.env("WEBHOOK_SECRET"),
                wiring.get_store,
                wiring.get_sender,
            )
        data = text.encode()
        self.send_response(status)
        self.send_header("content-type", "text/plain")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
