# FastAPI

## HTTP boundary

- Register `APIRouter` instances in `backend/app/main.py`. Put poll routes in `app/routers/polls.py` and health and revision routes in `app/routers/health.py`. Use snake_case for Python files and functions and PascalCase for Pydantic and ORM models. [FastAPI application structure](../docs/spec.md#chosen-stack-sources)
- Define request and response models in `app/schemas.py`. Public snapshots expose question, option IDs, labels and counts. Personal responses expose only the caller’s own confirmed choice and management state. Apply `Cache-Control: no-store` to poll responses. [REQ-4 and REQ-6](../docs/prd.md)
- Validate publish and edit with the same Pydantic field rules. Reject line breaks before trimming, enforce the PRD length and option limits and compare trimmed option labels case-insensitively. Return errors keyed to the question or numbered option. Return a stable conflict code for changed choices or closed editing. [REQ-1, REQ-3 and REQ-5](../docs/prd.md)

## Transactions and operations

- Obtain a SQLAlchemy session from `app/db.py`. Each mutating handler owns one transaction. Return success only after commit. Check proof under the poll lock for edit and delete. For votes, check a retained marker’s recorded choice before revalidating the submitted option. [Vote path](../docs/spec.md#code-structure)
- Read the API’s required settings only in `app/settings.py` with Pydantic Settings. Reject missing or placeholder production values before serving requests. Limit stdout logs to request ID, route template, status, duration and sanitized diagnostics. Return generic 5xx responses. [Production practices](../docs/spec.md#production-practices)
- Return 503 from `/api/health` if the database query fails, times out or the expected schema is unavailable. Return the running package’s revision from uncached `/api/version`. [Story 0 baseline](../docs/spec.md#baseline-for-story-0)

## Enforced by CI

- Set Ruff `lint.select = ["E4", "E7", "E9", "F", "I"]` in `backend/pyproject.toml` for import placement, statement and syntax errors, Pyflakes and sorted imports. Run `ruff check` in `checks/lint`. [Ruff configuration](../docs/spec.md#chosen-stack-sources)
- Run `mypy --strict app` from `backend/` in `checks/types`. Run pytest against migrated PostgreSQL in `checks/test`. Cover validation, public/private field boundaries, denied management, conflicts and replays through FastAPI’s HTTP interface. [REQ-1 through REQ-6](../docs/prd.md)
