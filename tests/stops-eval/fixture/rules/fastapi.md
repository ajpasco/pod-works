# Rules: FastAPI
- Routes in `api/routes/`, database access in `api/db/` only.
- Read settings in `api/settings.py` only.
## Enforced by CI
- ruff default rules; mypy `--strict`.
