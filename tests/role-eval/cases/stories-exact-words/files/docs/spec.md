Chosen tier: Simple
Chosen stack: Python with FastAPI, server-rendered Jinja pages, SQLite
Chosen host: none yet

# Technical spec: Bakery admin

## Tiers

| Tier | Architecture | Fits |
|---|---|---|
| Simple | One FastAPI app serving Jinja pages, SQLite file | One owner, a few saves a day |

## Engineering: Simple

- One FastAPI app. The shared files belong to Story 0: `app/main.py` registers the routes of every
  `app/features/<name>/routes.py`; `app/db.py` opens the database and applies every
  `app/features/<name>/schema.sql` and `sample.sql`; `app/templates/base.html` holds the navigation to all
  three screens; `app/static/` holds the styles.
- Each screen keeps everything else in its own folder: `app/features/<name>/` for its routes, data access,
  schema, sample data and templates, and `tests/<name>/` for its tests. The names are `contact`, `hours` and
  `dashboard`; the dashboard reads the other two through their data access.
- Settings from the environment: `DATABASE_PATH`, `SESSION_SECRET`, `OWNER_PASSWORD_HASH`.
- One owner signs in with a password; every admin page requires the session.

## Baseline for Story 0

- `checks/test` runs pytest and Playwright (Chromium); `checks/lint` runs ruff; `checks/types` runs mypy.
- Sign-in for the one owner, the base layout with the navigation, styles, the feature registration and data
  access above, an empty sample data set and a health check.
