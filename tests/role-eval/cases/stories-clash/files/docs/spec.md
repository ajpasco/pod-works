Chosen tier: Simple
Chosen stack: Python with FastAPI, server-rendered Jinja pages, SQLite
Chosen host: none yet

# Technical spec: Bakery orders

## Tiers

| Tier | Architecture | Fits |
|---|---|---|
| Simple | One FastAPI app serving Jinja pages, SQLite file | One bakery, a few dozen orders a day |

## Engineering: Simple

- One FastAPI app. The shared files belong to Story 0: `app/main.py` registers the routes of every
  `app/features/<name>/routes.py`; `app/db.py` opens the database and applies every
  `app/features/<name>/schema.sql` and `sample.sql`; `app/catalog/` holds the products table, its sample
  products and their data access; `app/templates/base.html` holds the navigation to the order form and the
  allergens page; `app/static/` holds the styles.
- Each feature keeps everything else in its own folder: `app/features/<name>/` for its routes, data access,
  schema, sample data and templates, and `tests/<name>/` for its tests. The names are `order` and `allergens`.
- The order form, its total, the orders table and the confirmation live in `app/features/order/`. The delivery
  day and the discount code are fields of that form: each adds to its template, its total or checks, and the
  orders table, and is tested in `tests/order/`. Discount codes are rows in the order feature's sample data.
- The allergens page reads the products through `app/catalog/` and keeps each product's allergens in its own
  table in `app/features/allergens/`.
- Settings from the environment: `DATABASE_PATH`.

## Baseline for Story 0

- `checks/test` runs pytest and Playwright (Chromium); `checks/lint` runs ruff; `checks/types` runs mypy.
- The base layout with the navigation, styles, the feature registration and data access above, the products
  table with sample products, and a health check.
