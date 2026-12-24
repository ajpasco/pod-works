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
| Baseline: health check | works | 200 |
| Baseline: missing DATABASE_URL in production | fails properly | refuses to start |
| Baseline: empty database | edge | migrations run |
## Notes
Needs none.
