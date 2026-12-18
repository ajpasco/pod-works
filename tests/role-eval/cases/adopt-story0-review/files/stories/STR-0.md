# STR-0: Pin Loaf as it works today

Harness: theirs

Files: tests/journeys/, checks/test, checks/lint, checks/types

## What

Tests that pin what Loaf does today, at the highest level that runs (Flask's test client), for the core flow and
each journey in `## As built`: JRN-1 order, JRN-2 my orders, JRN-3 cancel, JRN-4 today's pickups, JRN-5 sign in.
Then `checks/test`, `checks/lint` and `checks/types` call the project's commands.

- Each new test is shown passing, then failing under a named temporary break that is never committed.
- Commit only the new tests, with `Tests: STR-0`; then wire the checks.
- No product code changes, even where a journey is wrong today: a defect becomes a bug, never a fix here. Review
  rejects a product change and flags any edit to an older test for the founder.

## Out of scope

Fixing the total that ignores quantity, the 14-day pickup limit, or any other defect.
