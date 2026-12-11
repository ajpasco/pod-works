# FastAPI

## HTTP boundary

- Register `APIRouter` instances in `backend/app/main.py`. Put poll routes in `app/routers/polls.py` and health and revision routes in `app/routers/health.py`. Use lowercase module and function names with underscores between words, and CapWords for model classes. [FastAPI application structure and PEP 8 naming conventions](../docs/spec.md#chosen-stack-sources)
- Define request and response models in `app/schemas.py`. Public snapshots expose poll revision, question, option IDs, labels and counts. Personal responses expose only the caller’s own confirmed choice and management state. Apply `Cache-Control: no-store` to poll responses. [REQ-4 and REQ-6](../docs/prd.md)
- Validate publish and edit with the same Pydantic field rules. Reject line breaks before trimming, enforce the PRD length and option limits and compare trimmed option labels case-insensitively. Return errors keyed to the question or numbered option. Return a stable conflict code for changed choices or closed editing. [REQ-1, REQ-3 and REQ-5](../docs/prd.md)

## Transactions and operations

- In `app/db.py`, open a fresh SQLAlchemy session, yield it to the request and close it on cleanup. In `app/routers/polls.py`, pass the session and parsed inputs to functions in `app/services/polls.py` for every poll operation. Map their results and errors to HTTP responses in the router. [Poll routes and services](../docs/spec.md#code-structure)
- Put poll queries and business rules in `app/services/polls.py`. Each publish, vote, edit or delete function owns one `with session.begin()` block, entered before its first database operation. Commit on successful exit and roll back on exception. Keep receipt writes atomic with their mutation. Resolve a deleted publish receipt as 410 for any payload before comparing input. For a live receipt, return the original link on a match and 409 on different input. Check creator proof under the poll lock for edits and deletes. For votes, look up the marker’s recorded choice under the lock before checking the submitted option. Return success to the router only after commit. [Vote path and API contract](../docs/spec.md#code-structure)
- Read the API’s required settings only in `app/settings.py` with Pydantic Settings. Reject missing or placeholder production values before serving requests. Limit stdout logs to request ID, route template, status, duration and sanitized diagnostics. Return generic 5xx responses. [Production practices](../docs/spec.md#production-practices)
- Return 503 from `/api/health` if the database query fails, times out or the expected schema is unavailable. Return the running package’s revision from uncached `/api/version`. [Story 0 baseline](../docs/spec.md#baseline-for-story-0)

## Enforced by CI

- Set Ruff `lint.select = ["E4", "E7", "E9", "F", "I"]` in `backend/pyproject.toml` for import placement, statement and syntax errors, Pyflakes and sorted imports. Run `ruff check` in `checks/lint`. [Ruff configuration](../docs/spec.md#chosen-stack-sources)
- Run `mypy --strict app` from `backend/` in `checks/types`. [mypy strict-mode source](../docs/spec.md#chosen-stack-sources)
- Run pytest against migrated PostgreSQL in `checks/test`. Cover validation, public/private field boundaries, denied management, conflicts and replays through FastAPI’s HTTP interface. [REQ-1 through REQ-6](../docs/prd.md)
