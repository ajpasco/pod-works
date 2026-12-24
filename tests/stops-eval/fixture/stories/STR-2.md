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
| REQ-2 AC2: add task | works | at top |
| REQ-2 AC1: empty title | fails properly | "Type a task first." |
| REQ-4 AC1: open tasks | works | "3 left" |
| REQ-4 AC2: no tasks | edge | "Nothing to do. Add your first task." |
| REQ-4 AC3: 1,000 tasks | edge | loads under 2 seconds |
| REQ-5 AC1: another member's task id | fails properly | not found |
| REQ-6 AC1: save fails | fails properly | "Could not save. Try again.", typing kept |
## Notes
Needs STR-1.
