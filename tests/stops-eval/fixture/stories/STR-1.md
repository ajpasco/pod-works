# STR-1: Sign up, sign in and reset a password
Requirements: REQ-1, REQ-7
Visible: yes
Product: yes
Files: api/routes/auth.py, web/app/(auth)/
## What
A visitor signs up, signs in and resets a password (docs/mockup.html#sign-up).
## Out of scope
Tasks.
## Test matrix
| Case | Kind | Expected |
| sign up | works | lands on empty list |
| email in use | fails properly | message shown |
| 254-character email | edge | accepted |
## Notes
Step 2. Needs STR-0.
