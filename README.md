# Deadline reminder bot

[![CI](https://github.com/thiagoCardoso13/deadline-reminder-bot/actions/workflows/ci.yml/badge.svg)](https://github.com/thiagoCardoso13/deadline-reminder-bot/actions/workflows/ci.yml)

A Telegram bot that remembers paperwork deadlines in Spain (NIE, residence card renewal,
appointments) and messages you before they arrive. It speaks English, Spanish and Portuguese.

**[Try it: @deadline_reminder_es_bot](https://t.me/deadline_reminder_es_bot)**. It runs on free
plans, so it may stop if those change. Please read [what it stores](#what-it-stores) first.

<img src="docs/demo.gif" width="320" alt="Adding two deadlines, listing them, switching to Spanish and receiving a reminder">

*Recorded in Telegram Web on 2026-12-02 against the live bot. The reminder at the end came from
running the daily job by hand on a deadline added straight to the database, because the real job
runs once a day.*

## What it does

| Command | Does |
|---|---|
| `/add 2027-03-15 NIE renewal` | Saves a deadline. Dates also as `15/03/2027` (day first). |
| `/list` | Open deadlines, soonest first, with the days left or overdue. |
| `/remind 1 30,7,1` | Days before the date to be reminded (default 30, 7 and 1). |
| `/done 1`, `/delete 1` | Mark as done, or remove. |
| `/lang en`, `es`, `pt` | Language of the replies and reminders. |
| `/forget` | Erases everything stored about your chat. |

## How it works

```
Telegram --webhook--> /api/webhook --> core: parse command -> store -> reply
Vercel cron, daily --> /api/cron ----> core: which reminders are due -> send -> record
                                         store: Turso (libSQL, SQLite-compatible)
```

- The core is plain Python with no Telegram or database imports. Parsing, dates and the reminder
  rules are pure functions, so the tests need no token and no network.
- Both endpoints check a secret before touching the database or the bot token, and refuse
  everything if the secret is not configured.
- Telegram retries a webhook that does not answer 2xx, so each update id is claimed once: a retry
  never runs `/add` twice.
- Reminder rules: a "30 days before" reminder is due once 30 or fewer days are left. Saving a
  deadline, or changing its days, counts the thresholds already passed as sent, so nothing fires
  the moment you save. If the job was skipped, one message covers the missed thresholds. An
  overdue deadline gets one notice and then silence.
- Reminders are delivered at least once: they are recorded as sent only after Telegram accepted
  them, so a failure is retried on the next run. A crash between sending and recording could
  repeat one message. Commands are handled at most once.
- If someone blocks the bot, their data is erased, since nobody can be reminded any more.
- Days are counted in Europe/Madrid.

Python 3.12 with no runtime dependencies except `libsql`, Vercel Python functions and Turso.

## What it stores

Your Telegram chat id, your language, and the dates and labels you type. Messages are not logged.
Nothing is shared or analysed, apart from what the services that run it (Telegram, Vercel and
Turso) necessarily handle. It is a small database that I, as the owner, can technically read,
so **do not type ID numbers or other sensitive details in a label**: "NIE renewal" is enough.
`/forget` erases everything about your chat. Only private chats are served; groups are ignored.

## Limits

- 50 deadlines per chat, labels up to 80 characters, deadlines up to 10 years ahead.
- Reminders go out once a day. Vercel's free plan runs a daily job at some point inside a
  one-hour window after 07:00 UTC, so a reminder arrives in the morning, not at a set minute.
- No snooze, no recurring deadlines, no group chats.
- This is a personal reminder, not legal advice: confirm real dates on the official page.
- The Telegram and Turso calls are checked by hand against the live services; the automated
  tests use fakes for them.

## Run and deploy

```bash
python3.12 -m venv .venv && .venv/bin/pip install -r requirements-dev.txt
.venv/bin/ruff check . && .venv/bin/pytest -q
```

To deploy your own: create a bot with @BotFather, a free Turso database and a Vercel project from
this repository (preset "Other"), set the five variables listed in `.env.example`, then register
the webhook and the command menu:

```bash
set -a && . ./.env && set +a
python scripts/set_webhook.py https://<your-project>.vercel.app/api/webhook
python scripts/set_bot_profile.py
```

The [plan](docs/PLAN.md) records the checks of each free plan and what went wrong in production.

## Licence

[MIT](LICENSE).
