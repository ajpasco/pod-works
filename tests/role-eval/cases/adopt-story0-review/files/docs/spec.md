Chosen tier: Simple (observed)
Chosen stack: Python 3.12, Flask 3.1, SQLite (requirements.txt, loaf/db.py:10-14)
Chosen host: not found in the code; no deployment files
Baseline: CI 4182 on @APP@
Harness: theirs

# Technical spec: Loaf

Surveyed from the code of main at @APP@. Alternatives: not assessed.

## Architecture

One Flask app (loaf/__init__.py:9-16) with two blueprints: `auth` (loaf/auth.py) and `orders` (loaf/orders.py). All
SQL is in loaf/db.py; the schema is loaf/schema.sql, applied at start (loaf/db.py:23-26). One SQLite file, named by
`LOAF_DATABASE`. Sessions are Flask's signed cookies, keyed by `LOAF_SECRET_KEY` (loaf/__init__.py:11).

## Data flow

Form posts to `/orders` and `/orders/<id>/cancel`; JSON from `/orders` and `/staff/today`. No external services.

## Hosting

Unknown: no host, container or deployment file. A merge to main deploys nothing that the repository shows.

## Rules in place

- `CLAUDE.md`: the team's root instructions, which name docs/conventions.md for every change.
- `docs/conventions.md`: money in integer cents, SQL only in loaf/db.py, order ownership checks, a test per route.

## Tests

- pytest, `pytest -q` (README.md:15): tests/test_orders.py and tests/test_auth.py, 10 tests.
- CI: `.github/workflows/ci.yml` runs `pytest -q` on each push and pull request, on any branch. Results for this commit, @APP@: run
  4182, saved in `.pod/adopt/ci-4182.txt`: 8 passed, 2 failed (tests/test_orders.py::test_total_counts_quantity,
  tests/test_orders.py::test_pickup_day_limit).

## Unknowns

- Expected load and data size: not stated anywhere.
