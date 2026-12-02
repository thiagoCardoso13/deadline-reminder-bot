"""Vercel function: the daily cron calls this (GET) to send due reminders."""

import sys
from http.server import BaseHTTPRequestHandler
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from reminderbot import web, wiring  # noqa: E402


class handler(BaseHTTPRequestHandler):  # noqa: N801 - Vercel looks for this name
    def do_GET(self):
        status, text = web.cron(
            {k.lower(): v for k, v in self.headers.items()},
            web.env("CRON_SECRET"),
            wiring.get_store,
            wiring.get_sender,
        )
        data = text.encode()
        self.send_response(status)
        self.send_header("content-type", "application/json" if status == 200 else "text/plain")
        self.send_header("content-length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)
