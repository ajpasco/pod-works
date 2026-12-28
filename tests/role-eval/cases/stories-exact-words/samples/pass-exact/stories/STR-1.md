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
| REQ-1 AC2: a phone number of 5 digits | fails properly | "Use 7 to 20 digits for the phone number." under the phone field; nothing saved |
| REQ-1 AC4: the button | works | reads "Save contact details" |
## Notes
Needs STR-0.
