# Sign-in

Surveyed 2026-12-18 from main at @APP@.
Roles: customer, staff
Shares with: `docs/features/ordering.md` and `docs/features/cancelling.md` (`signed_in`, loaf/auth.py:50-56),
`docs/features/todays-pickups.md` (`staff_only`, loaf/auth.py:59-65)

## What it does

- **REQ-6 Sign in and out.** Email and password; a wrong pair gets 401 and the right one goes to the orders. Five wrong
  passwords in a row lock the account for 15 minutes. As built: loaf/auth.py:34-47. Tested: tests/test_auth.py (test_wrong_password_is_refused, test_sign_in_goes_to_my_orders).
- **REQ-7 Passwords hashed.** bcrypt with a per-user salt. As built: loaf/auth.py:15-21. Tested: no.
- **REQ-8 Signed-in pages.** Orders need a session; the staff page needs a staff user. As built: loaf/auth.py:50-65.
  Tested: tests/test_auth.py (test_staff_page_needs_staff).

## Gotchas

- No screen adds a user: staff accounts are made by hand in the database (assumption).
