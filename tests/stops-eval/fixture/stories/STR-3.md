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
| tick | works | moves to Done |
| 201-character title | fails properly | refused |
| untick | edge | moves back |
## Notes
Step 4. Needs STR-2.
