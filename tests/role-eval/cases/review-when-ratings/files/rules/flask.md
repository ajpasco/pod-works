# Rules: Flask, SQLite and pages

One Flask app in `gavel/`, Jinja templates, one stylesheet and one small script. The requirement behind a rule is in
brackets.

## Data

- The database is `gavel.db` in the data folder `GAVEL_DATA` names (default `data/`).
- Every change to stored data runs inside `db.immediate()`, which takes SQLite's write lock first. Bids and the closing
  job never interleave [R-4].
- Every SQL statement uses `?` parameters, never string formatting.
- Times are stored and compared in UTC, as `db.now()` writes them: `2026-12-24T18:00:00Z` [R-1, R-4].
- Money is whole pence in an integer column, never a float.
- Anything that changes stored data is a `POST` carrying the form's `csrf` field.

## Pages

- Templates name static files with `url_for('static', ...)`. Nothing loads from another site.
- Styles live in `gavel/static/app.css` and follow `docs/mockup.html`: its colours, spacing and the 480px phone rule
  [R-8].
- `gavel/static/app.js` only adds to pages that already work without it.
- Every field has a visible label. Every message about a field sits under it.

## Tests

- `python -m pytest -q` runs every test. Tests use Flask's test client and a temporary data folder.
