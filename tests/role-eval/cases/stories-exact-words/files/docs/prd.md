# Bakery admin

## Founder's words

I run a small bakery. I want a private admin page where I keep our contact details and our opening hours, and a
dashboard that shows both at a glance. Just me, one sign-in. Web, laptop and phone.

## Users

- The owner keeps the bakery's contact details and opening hours up to date and checks them at a glance.

## Journeys

1. **JRN-1 · Contact details.** Sign in, open Contact details, change the phone number, the street address or the
   contact email field, and save. (REQ-1)
2. **JRN-2 · Opening hours.** Sign in, open Opening hours, set the opening and closing time for each weekday or mark
   it closed, and save. (REQ-2)
3. **JRN-3 · Dashboard.** Sign in and see the saved contact details and this week's opening hours on one page, each
   with a link to its form. (REQ-3)

## Requirements

- **REQ-1 Contact details form.** AC1: phone (required, 7 to 20 digits, spaces or a leading +), street address
  (required, at most 200 characters) and contact email (required, a valid address) save together. AC2: each wrong
  field shows its message under the field and nothing is saved; a phone number with too few or too many digits shows
  "Use 7 to 20 digits for the phone number." AC3: saved values show when the form is opened again. AC4: the form's
  button reads "Save contact details".
- **REQ-2 Opening hours form.** AC1: each weekday has an opening and a closing time, or is marked closed. AC2: a
  closing time before the opening time shows "Closing must be after opening." and nothing is saved. AC3: saved hours
  show when the form is opened again.
- **REQ-3 Dashboard.** AC1: shows the saved contact details and the hours for each weekday. AC2: before anything is
  saved, each part says "Not set yet" with a link to its form. AC3: loads in under 1 second.

## Out of scope

Customer-facing pages, more than one account, orders and payments.
