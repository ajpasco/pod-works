# Rules: Flask, SQLite and pages

One Flask app in `shelf/`, Jinja templates and one stylesheet. No JavaScript, no Node and no bundler. The requirement behind a rule is in brackets.

## Layers

- `shelf/views.py` reads the request, calls `shelf/books.py` and picks the template. It runs no SQL.
- `shelf/books.py` holds every SQL statement and every change to the covers folder.
- The database is `shelf.db` and the covers folder is `covers/`, both in the data folder `SHELF_DATA` names (default `data/`) [Must-haves, "Production-ready"].
- Anything that changes stored data is a `POST`. No link changes data.
- Templates name static files with `url_for('static', ...)`. Nothing loads from another site.

## Pages

- Styles live in `shelf/static/app.css` and follow `docs/mockup.html`: its colours, spacing and the 480px phone rule.
- Every field has a visible label. Every message about a field sits under it.

## Tests

- `python -m pytest -q` runs every test. Tests use Flask's test client and a temporary data folder.
