# STR-0: Production baseline
Requirements: none
Visible: no
Product: no
Files: README.md, checks/*, api/, web/, .github/workflows/
## What
Repository, CI with tests, lint, types and a secret scan, a health check, migrations, sample data, a local mail viewer, and a test that one member cannot see another's tasks.
## Out of scope
Any task screen.
## Test matrix
| Case | Kind | Expected |
| health check | works | 200 |
| missing DATABASE_URL in production | fails properly | refuses to start |
| empty database | edge | migrations run |
## Notes
Step 1. Needs none.
