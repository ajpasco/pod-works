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
| REQ-1 AC1: sign up | works | lands on empty list |
| REQ-1 AC1: 254-character email | edge | accepted |
| REQ-1 AC2: email in use | fails properly | message shown |
| REQ-1 AC3: wrong password | fails properly | message shown, email kept |
| REQ-7 AC1: ask for a reset | works | email within 1 minute, link valid 1 hour |
| REQ-7 AC2: new passwords differ | fails properly | message shown |
## Notes
Needs STR-0.
