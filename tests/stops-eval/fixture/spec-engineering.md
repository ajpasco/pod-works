
## Engineering: Medium

```mermaid
flowchart LR
  Browser -- pages --> Web[Next.js app]
  Web -- JSON over HTTPS --> API[FastAPI service]
  API -- SQL --> DB[(PostgreSQL)]
  API -- reset email --> SMTP[SMTP service]
```

- Settings from the environment: `DATABASE_URL`, `SESSION_SECRET`, `SMTP_URL`, `MAIL_FROM` (required in production).
- Schema changes only through Alembic migrations.

## Sources
- FastAPI documentation, fastapi.tiangolo.com, accessed 2026-12-06.
- Next.js documentation, nextjs.org/docs, accessed 2026-12-06.

## Baseline for Story 0
- `checks/test` runs pytest and Playwright (Chromium); `checks/lint` runs ruff and eslint; `checks/types` runs mypy and tsc.
- Migrations run in CI and at deploy; a `/health` check; full regression: `checks/test --all`.
