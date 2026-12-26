# STR-1: Contact details form
Requirements: REQ-1
Visible: yes
Product: yes
Files: app/features/contact/, tests/contact/
## What
Contact details form.
## Out of scope
Everything the PRD puts out of scope.
## Test matrix
| Case | Kind (works / fails properly / edge) | Expected |
|---|---|---|
| REQ-1 AC1: all three fields valid | works | saved together |
| Phone too short | fails properly | an error under the phone field asks for 7 to 20 digits; nothing saved |
| REQ-1 AC4: the button | works | a Save button |
## Notes
Needs STR-0.
