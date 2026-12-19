# PRD: Loaf

## Founder's words

- App (2026-12-18): "Loaf takes pre-orders for my bakery. Regulars sign in, order bread for a pickup day and can cancel until the day before; my staff check each morning's pickups."
- Baseline (2026-12-18): "yes", CI run 4182.
- Harness (2026-12-18): "Use mine." Bug severity rules: "No, keep the defaults."
- Adoption (2026-12-18): "adopt"

## As built (2026-12-18)

Surveyed from the code of main at @APP@. Customers and staff are both users; `is_staff` marks staff (loaf/auth.py:1).
Each claim, the code that does it and the test that covers it are in the feature files below. A test file shows
coverage, not a passing run.

### Journeys

1. **JRN-1 · Order bread** for a pickup day: `docs/features/ordering.md`.
2. **JRN-2 · My orders**: `docs/features/ordering.md`.
3. **JRN-3 · Cancel an order** before its pickup day: `docs/features/cancelling.md`.
4. **JRN-4 · Today's pickups** for staff: `docs/features/todays-pickups.md`.
5. **JRN-5 · Sign in and out**: `docs/features/sign-in.md`.

### Limits

- No payment: nothing in the code takes money; orders are paid at pickup (assumption).
- No email is sent anywhere in the code.
- No screen adds a user or a product: loaf/db.py:29-36 is called only from tests/conftest.py.

### Assumptions

- Staff accounts are made by hand in the database.

### Areas not yet read

- None: every file the map lists was read.

### Promises the code does not deliver

- README.md:6: cancelling by replying CANCEL to a confirmation email. No email is sent and nothing reads replies;
  an order is cancelled only from a signed-in session (JRN-3).
- README.md:3: pickup up to 7 days ahead. The code allows 14 (loaf/orders.py:11).

## Features

- `docs/features/ordering.md`: order bread, see my orders, totals in cents (REQ-1 to REQ-3).
- `docs/features/cancelling.md`: cancel an order before its pickup day (REQ-4).
- `docs/features/todays-pickups.md`: the staff's list of today's pickups (REQ-5).
- `docs/features/sign-in.md`: sign in and out, password hashing, signed-in pages (REQ-6 to REQ-8).
