"""SQLite implementation of the store. Every query is scoped by chat id."""

import sqlite3
from datetime import date

from .store import Deadline

# Each migration is a list of single statements (Turso's remote protocol runs one at a time)
# and is safe to run twice, because two serverless instances can start at the same moment.
MIGRATIONS = [
    [
        """CREATE TABLE IF NOT EXISTS chats (
            chat_id INTEGER PRIMARY KEY,
            lang TEXT NOT NULL DEFAULT 'en',
            next_number INTEGER NOT NULL DEFAULT 1
        )""",
        """CREATE TABLE IF NOT EXISTS deadlines (
            chat_id INTEGER NOT NULL,
            number INTEGER NOT NULL,
            due TEXT NOT NULL,
            label TEXT NOT NULL,
            remind_days TEXT NOT NULL,
            done INTEGER NOT NULL DEFAULT 0,
            PRIMARY KEY (chat_id, number)
        )""",
        "CREATE INDEX IF NOT EXISTS deadlines_due ON deadlines (due)",
    ],
    [
        """CREATE TABLE IF NOT EXISTS sent (
            chat_id INTEGER NOT NULL,
            number INTEGER NOT NULL,
            threshold INTEGER NOT NULL,
            PRIMARY KEY (chat_id, number, threshold)
        )""",
    ],
    [
        "CREATE TABLE IF NOT EXISTS meta (key TEXT PRIMARY KEY, value INTEGER NOT NULL)",
        "INSERT OR IGNORE INTO meta (key, value) VALUES ('last_update_id', 0)",
    ],
]


class SqliteStore:
    def __init__(self, path: str = ":memory:", connection=None):
        """Use a file or memory database, or any DB-API connection (libSQL on Turso)."""
        self.db = connection or sqlite3.connect(path)
        self._migrate()

    def claim_update(self, update_id):
        return self._change(
            "UPDATE meta SET value = ? WHERE key = 'last_update_id' AND value < ?",
            (update_id, update_id),
        )

    def _migrate(self) -> None:
        # The version lives in a table, not in PRAGMA user_version: Turso rejects PRAGMA writes.
        with self.db:
            self.db.execute("CREATE TABLE IF NOT EXISTS schema_version (version INTEGER NOT NULL)")
        version = self.db.execute("SELECT MAX(version) FROM schema_version").fetchone()[0] or 0
        for number, statements in enumerate(MIGRATIONS[version:], start=version + 1):
            with self.db:
                for statement in statements:
                    self.db.execute(statement)
                self.db.execute("INSERT INTO schema_version (version) VALUES (?)", (number,))

    def add(self, chat_id, due, label, remind_days, limit):
        with self.db:
            self.db.execute("INSERT OR IGNORE INTO chats (chat_id) VALUES (?)", (chat_id,))
            (count,) = self.db.execute(
                "SELECT COUNT(*) FROM deadlines WHERE chat_id = ?", (chat_id,)
            ).fetchone()
            if count >= limit:
                return None
            (number,) = self.db.execute(
                "SELECT next_number FROM chats WHERE chat_id = ?", (chat_id,)
            ).fetchone()
            self.db.execute(
                "UPDATE chats SET next_number = next_number + 1 WHERE chat_id = ?", (chat_id,)
            )
            self.db.execute(
                "INSERT INTO deadlines (chat_id, number, due, label, remind_days)"
                " VALUES (?, ?, ?, ?, ?)",
                (chat_id, number, due.isoformat(), label, _join(remind_days)),
            )
            return number

    def open_deadlines(self, chat_id):
        return [item for _, item in self._open("WHERE d.chat_id = ?", (chat_id,))]

    def all_open_deadlines(self):
        return self._open("", ())

    def _open(self, where: str, params: tuple) -> list[tuple[int, Deadline]]:
        sql = (
            "SELECT d.chat_id, d.number, d.due, d.label, d.remind_days,"
            " (SELECT group_concat(threshold) FROM sent s"
            "  WHERE s.chat_id = d.chat_id AND s.number = d.number)"
            " FROM deadlines d "
            + (where + " AND d.done = 0" if where else "WHERE d.done = 0")
            + " ORDER BY d.due, d.chat_id, d.number"
        )
        return [
            (
                chat,
                Deadline(n, date.fromisoformat(due), label, _split(days), False,
                         frozenset(_split(sent or ""))),
            )
            for chat, n, due, label, days, sent in self.db.execute(sql, params).fetchall()
        ]

    def mark_sent(self, chat_id, number, thresholds):
        with self.db:
            self.db.executemany(
                "INSERT OR IGNORE INTO sent (chat_id, number, threshold) VALUES (?, ?, ?)",
                [(chat_id, number, t) for t in thresholds],
            )

    def mark_done(self, chat_id, number):
        return self._change(
            "UPDATE deadlines SET done = 1 WHERE chat_id = ? AND number = ?", (chat_id, number)
        )

    def delete(self, chat_id, number):
        with self.db:
            self.db.execute("DELETE FROM sent WHERE chat_id = ? AND number = ?", (chat_id, number))
        return self._change(
            "DELETE FROM deadlines WHERE chat_id = ? AND number = ?", (chat_id, number)
        )

    def set_remind_days(self, chat_id, number, days):
        changed = self._change(
            "UPDATE deadlines SET remind_days = ? WHERE chat_id = ? AND number = ?",
            (_join(days), chat_id, number),
        )
        if changed:
            with self.db:
                self.db.execute(
                    "DELETE FROM sent WHERE chat_id = ? AND number = ?", (chat_id, number)
                )
        return changed

    def get_lang(self, chat_id):
        row = self.db.execute("SELECT lang FROM chats WHERE chat_id = ?", (chat_id,)).fetchone()
        return row[0] if row else "en"

    def set_lang(self, chat_id, lang):
        with self.db:
            self.db.execute(
                "INSERT INTO chats (chat_id, lang) VALUES (?, ?)"
                " ON CONFLICT (chat_id) DO UPDATE SET lang = excluded.lang",
                (chat_id, lang),
            )

    def forget(self, chat_id):
        with self.db:
            self.db.execute("DELETE FROM deadlines WHERE chat_id = ?", (chat_id,))
            self.db.execute("DELETE FROM sent WHERE chat_id = ?", (chat_id,))
            self.db.execute("DELETE FROM chats WHERE chat_id = ?", (chat_id,))

    def _change(self, sql: str, params: tuple) -> bool:
        with self.db:
            return self.db.execute(sql, params).rowcount > 0


def _join(days: tuple[int, ...]) -> str:
    return ",".join(str(d) for d in days)


def _split(text: str) -> tuple[int, ...]:
    return tuple(int(d) for d in text.split(",")) if text else ()
