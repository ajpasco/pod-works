# STR-2: Add and see tasks
Requirements: REQ-2, REQ-4, REQ-5, REQ-6
Visible: yes
Product: yes
Files: api/routes/tasks.py, web/app/tasks/
## What
A member adds tasks and sees what is left (docs/mockup.html#list-busy).
## Out of scope
Editing and deleting.
## Test matrix
| Case | Kind | Expected |
| add task | works | at top |
| empty title | fails properly | "Type a task first." |
| 1,000 tasks | edge | loads under 2 seconds |
## Notes
Step 3. Needs STR-1.
