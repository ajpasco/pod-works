# PostgreSQL and Alembic

## Schema and access

- Define SQLAlchemy tables in `backend/app/models.py`. Use lower snake_case identifiers and name unique and foreign-key constraints. Put schema changes in reviewed `backend/migrations/versions/<revision>_<description>.py` files. Each revision declares its predecessor. Apply migrations once per deployment. [Alembic and PostgreSQL sources](../docs/spec.md#chosen-stack-sources)
- Enforce one vote per `(poll_id, marker_digest)` with a unique constraint and non-null columns. Give `options` a unique `(poll_id, id)` key and reference both fields from votes. Index the vote pair used for aggregation. Delete dependent vote and option rows with the poll. [REQ-3, REQ-4 and REQ-6](../docs/prd.md)
- Keep the creator digest nullable for a poll published without saved proof. Persist only digests of private keys. Give publish receipts a unique publish-key digest. Write the receipt and poll in the same transaction. Delete content and clear the publish receipt’s request digest in the same transaction. Keep the publish-key digest and unique share ID so every reuse of that deleted key resolves to 410. [REQ-1, REQ-2 and REQ-5](../docs/prd.md)
- Acquire the same poll row with `SELECT ... FOR UPDATE` before voting, editing or deleting. Recheck current state after locking. Initialize the poll revision at 1 and increment it within each committed ballot change or new vote. Replays leave it unchanged. Roll back on failure. Old option IDs must stay retired after a rename or removal. [REQ-3 and REQ-5](../docs/prd.md)
- Read the poll revision and all option counts in one statement using an outer join and a count of a non-null vote column. Include each zero-count option. Order by its stored ballot position. [REQ-4](../docs/prd.md)
- Read the database URI from the environment. Take a restricted custom-format archive on the off-host mount before each migration-bearing release merge, including the first. Restore to a separate empty database. For rollback, drain writes and compare the recovery target with the final committed polls, options, votes and receipts. Verify deleted links return 404 and keep traffic off the target until reconciliation succeeds. [Production practices](../docs/spec.md#production-practices)

## Enforced by CI

- Apply the backend Ruff settings to migration Python files, including `F821` (undefined name) and `I001` (unsorted imports). Run `alembic upgrade head` and `alembic check` against disposable PostgreSQL. Fail on multiple heads or pending model changes. [Stack sources](../docs/spec.md#chosen-stack-sources)
- Use pytest with independent database sessions for a repeated publish, same-marker simultaneous votes, both edit/vote orderings and deletion retries. Assert committed rows and public counts. Include a restore smoke test for the baseline archive. [Story 0 baseline](../docs/spec.md#baseline-for-story-0)
