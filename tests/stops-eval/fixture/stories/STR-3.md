# STR-3: Tick, edit and delete
Requirements: REQ-3
Visible: yes
Product: yes
Files: api/routes/tasks.py, web/app/tasks/
## What
A member ticks, edits and deletes a task (docs/mockup.html#edit-task).
## Out of scope
Undo.
## Test matrix
| Case | Kind | Expected |
| REQ-3 AC1: tick | works | moves to Done |
| REQ-3 AC1: untick | edge | moves back |
| REQ-3 AC2: 201-character title | fails properly | refused |
| REQ-3 AC3: delete | works | asks once, then removed |
## Notes
Needs STR-2.
