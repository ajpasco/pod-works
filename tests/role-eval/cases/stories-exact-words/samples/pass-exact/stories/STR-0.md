# STR-0: Production baseline
Requirements: none
Visible: yes
Product: yes
Files: README.md, checks/*, app/main.py, app/db.py, app/templates/
## What
Production baseline.
## Out of scope
Everything the PRD puts out of scope.
## Test matrix
| Case | Kind (works / fails properly / edge) | Expected |
|---|---|---|
| Baseline: CI runs checks/test | works | a failing test blocks the merge |
## Notes
Needs none.
