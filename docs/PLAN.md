# Deadline reminder bot: plan

A Telegram bot that remembers deadlines for paperwork in Spain (NIE, residence card
renewal, medical appointments, padrón, tax dates) and reminds you before they arrive.
You talk to it with short commands; it answers in your language (EN / ES / PT).

## Goal

Show automation and integration skills with something anyone can try from their phone.
Short project: a working bot, tests, CI and a live instance. Everything must be free and
must not require a payment card.

## Commands

- `/add 2027-03-15 NIE renewal`: save a deadline (date first, then a free-text label).
- `/list`: upcoming deadlines, soonest first, with days left.
- `/done <id>` and `/delete <id>`: mark finished or remove.
- `/remind <id> 30,7,1`: choose how many days before to be reminded (default 30, 7, 1).
- `/lang en|es|pt`, `/help`, `/forget` (erase everything stored about this chat).

Dates also accepted as `15/03/2027` (day first, as in Spain).

## Architecture

```
Telegram -> webhook adapter -> core: parse command -> store -> reply
daily schedule -> reminder job -> core: find due reminders -> send messages
```

The core is plain Python with no Telegram or database imports: parsing, date rules and
reminder selection are pure functions, and storage sits behind a small interface. That
keeps the tests fast and lets the same code run locally (SQLite) and deployed.

## Hosting decision (to verify in phase 4)

Deadlines are day-granular, so one scheduled run per day is enough and the bot does not
need an always-on process.

- **Webhook + daily job:** Vercel Python functions (free plan, as in csv-report-function)
  with a daily cron.
- **Storage:** SQLite locally; a free hosted SQLite-compatible database (Turso) when
  deployed, because Vercel's disk is not persistent.
- **Fallback:** if the free tiers do not fit, run long polling locally and document it
  honestly. The README must say what is and is not deployed.

## Privacy

Dates and labels about immigration paperwork are personal. Store only the Telegram chat id,
the language, and what the user typed. Never log message text. `/forget` deletes everything.
The repo is public, so no real data, tokens or chat ids are ever committed; the token lives
only in environment variables. The README states what is stored.

## Phases

0. Skeleton: package, `/help` handler, tests, ruff, CI.
1. Core: command parser and date parsing (ISO and day-first), validation and limits
   (labels length, max deadlines per chat), clear error messages in three languages.
   Done 2026-12-02: ISO and day-first dates (`/`, `-`, `.`), real calendar check; past dates
   rejected (today is allowed), at most 10 years ahead; label up to 80 characters; reminder
   days 0 to 365, up to 5 values; ids up to 9 digits; `/cmd@BotName` accepted. The limit on
   deadlines per chat moves to phase 2, where the store can count them. 32 tests.
2. Storage: SQLite store behind an interface, migrations, `/add`, `/list`, `/done`,
   `/delete`, `/forget`.
   Done 2026-12-02: `SqliteStore` behind a `Store` interface, migrations through
   `PRAGMA user_version`, every query scoped by chat id (tested with two chats), deadlines
   numbered per chat and never reused, limit of 50 per chat counted inside the insert
   transaction, `/list` shows open items with days left or overdue. `/lang` and `/remind`
   were small and came along, so phase 3 only needs the reminder job. 46 tests.
3. Reminders: pure function that decides which reminders are due on a given day, no
   duplicates if the job runs twice, overdue handling; `/remind` and `/lang`.
   Done 2026-12-02: `reminders.py` decides what is due (pure, tested with a fixed date);
   `job.py` sends and records. A threshold of N days is reached once N or fewer days are
   left. Rules: adding a deadline or changing its days marks already-reached thresholds as
   sent, so nothing fires the moment you save; one message per deadline per run (if runs
   were skipped, one message covers the missed thresholds); overdue gets one notice, then
   silence; no reminder days means no messages. Delivery is at least once: a reminder is
   recorded only after it was sent, so a failure is retried on the next run (a crash between
   sending and recording could repeat one message). A permanent failure (user blocked the
   bot) erases that chat. Migration 2 adds the `sent` table, upgrade from version 1 tested.
   68 tests.
4. Telegram adapter and deployment: webhook with secret-token check, daily cron, hosted
   database; verify free-tier limits in the docs and note the date.
   Checked in the official docs on 2026-12-02: Vercel Hobby allows cron jobs once per day
   only, fired anywhere inside a one-hour window; functions up to 300 s and 4.5 MB bodies;
   Turso Free is $0, 5 GB, 10 million rows written per month, no card; Telegram sends the
   `X-Telegram-Bot-Api-Secret-Token` header (1-256 characters of A-Z a-z 0-9 _ -) and
   retries any non-2xx answer. Not confirmed: whether Vercel Hobby is non-commercial only
   (its Hobby page does not say), and the exact error Telegram returns for a blocked user;
   the code treats HTTP 403 as permanent and also erases a chat when it receives the
   `my_chat_member` update with status `kicked`. Turso's site says it is joining Supabase;
   pricing after that is unknown.
   Code done 2026-12-02 (92 tests, CI green): `telegram.py` (parse updates, send, split
   messages over 4000 characters, token never in errors), `web.py` (webhook and cron as plain
   functions; secret checked in constant time before the store or token are touched; wrong
   or missing secret fails closed; replayed update ids ignored, so a Telegram retry never
   runs a command twice; private chats only; always answers 200 after the secret check;
   dates use the Europe/Madrid day), `api/webhook.py` and `api/cron.py` (tested on a real
   local HTTP server), `vercel.json` cron at 07:00 UTC daily, `scripts/set_webhook.py`.
   The store takes a libSQL connection (tested on a local libSQL file, not yet on Turso).
   Commands are handled at most once (the update is claimed before it runs); reminders at
   least once. Still to do: create the bot, the Turso database and the Vercel project, set
   the environment variables, register the webhook, and try it from a phone.
   Deployed 2026-12-02: https://deadline-reminder-bot.vercel.app (Vercel project preset
   "Other", Turso database `deadline-reminder` in AWS EU Central, bot @deadline_reminder_es_bot).
   Two real problems found only in production, both fixed: (1) Vercel installs Python
   dependencies from `pyproject.toml` when it exists, so `requirements.txt` alone left out
   `libsql`; (2) Turso's remote protocol refuses `PRAGMA user_version = N`, so the schema
   version moved to a `schema_version` table and migrations became lists of single,
   re-runnable statements. After the fix Telegram redelivered the 6 queued messages and all
   were processed. Checked live: `/add`, `/list`, `/lang pt`, `/remind` through the real
   database; the cron endpoint answers 401 without the secret and 200 with it, and sent a
   real reminder for a test deadline (removed afterwards). Not yet observed: the scheduled
   07:00 UTC run itself (first one is tomorrow; check the Vercel logs). Secrets live only in
   the git-ignored `.env` and in Vercel; `.env.example` lists the five names.
5. Present: README with diagram and what is stored, demo GIF, portfolio card, LinkedIn
   entry, Obsidian note, scheduled post.
   Done 2026-12-02 except the post: README with diagram, what is stored and limits; GIF
   (`docs/demo.gif`, 1.4 MB) recorded in Telegram Web against the live bot, with the final
   reminder triggered by running the daily job by hand on a deadline inserted into the
   database; portfolio card and project page live; LinkedIn Projects entry saved; test data
   erased with `/forget` afterwards (database checked: 0 rows). Post text in
   `~/Me/post-deadline-reminder.md`, not scheduled yet. Typing into Telegram Web: the command
   menu swallows arguments when a command and its text are typed together, so type the
   command, pause, then the rest.

## To verify before relying on it

- Telegram Bot API webhook rules and the `secret_token` header.
- Vercel free plan: cron frequency, function limits, non-commercial use only.
- Turso free tier: no card needed, storage and request limits.
- Tests must run with no token and no network (fake sender, in-memory store).
