# Bloom — Menstrual Health Tracker

A complete local student project with a responsive plum-and-rose design, real local accounts, daily check-ins, calendar, and charts. Uses Python 3.9+ and SQLite with plain HTML/CSS/JavaScript. No npm or pip installation is required.

## Start

```sh
python3 server.py
```

Open http://127.0.0.1:8000 and create an account with sample details. The old demo login does not apply. Do not use Live Server or python -m http.server for this version: they do not run the account API.

If port 8000 is occupied:

```sh
PORT=8001 python3 server.py
```

Open http://127.0.0.1:8001. Stop with Control+C.

## Features

- Registration, login and logout with hashed passwords, server-side sessions and user-scoped records.
- One editable entry per date; optional flow, pain, mood, energy, symptoms and notes. At least one observation required.
- Calendar with month navigation, logged-day markers, period and spotting markers, and selected entry details.
- Pain-over-time and symptom-frequency charts with date filters, sample mode, empty states, neutral summaries and a data table.
- Dashboard showing this month's recorded check-ins and period days.
- Delete one entry, all check-ins or the whole account, with confirmation.
- Responsive layout, keyboard focus indicators, labeled forms and status/error messages.

Pain values omitted from an entry are not treated as zero. Missing dates are not interpolated. Sample chart data never changes the database. Period days are light/medium/heavy; spotting is shown separately. No cycle-length, ovulation or diagnosis predictions are made. Birth control, PCOS and PMS are context for the audience, not conditions the app attempts to identify or treat.

## Tests

```sh
python3 -m unittest discover -s tests -v
```

Eight backend tests cover registration/login/logout, account separation, editing, deletion, input validation, cross-origin rejection and private-file protection. They create a temporary database and do not touch your app records.

With the app running, open http://127.0.0.1:8000/charts-tests.html for 11 pure chart tests.

See docs/COMPLETE_PROJECT_GUIDE.md for the full manual checklist and GitHub steps. See docs/DESIGN.md for visual decisions.

## Data and deployment limits

The default database is data/tracker.sqlite3, created on first run and excluded from Git. Entries are associated with accounts in this database. Old browser-local records are not automatically migrated. Existing storage.js, auth.js and earlier docs are retained as historical team work; the current app does not load them. Current instructions here supersede earlier Week 2 and charts setup notes.

This server binds only to 127.0.0.1 for local testing. It is not a production health-data service and cannot run on GitHub Pages. Before an internet deployment, use a production server, HTTPS and Secure cookies, login rate limiting, password recovery/email verification, an appropriate database/backup policy, and a privacy/security review. SQLite files are not encrypted by this app. No real health records should be used for this student demo.

Sessions expire after 24 hours. Local cookie names are shared by ports on the same hostname; run one Bloom instance at a time. There are no third-party analytics, remote fonts or chart CDNs. Optional scheduled reminders are not implemented. Monthly overview counts and filtered chart summaries are included; no emailed monthly report.

## Team

Project Manager: Sameeksha Vashishtha
Git Manager: Cici Li
Frontend Developers: Shohaani Naug, Deborah Kim
Backend Developer: Priscilla Cerda
