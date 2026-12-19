# Cancelling

Surveyed 2026-12-18 from main at @APP@.
Roles: customer (their own orders), staff (any order)
Shares with: `docs/features/ordering.md` (the 14-day pickup window, `MAX_DAYS_AHEAD`, loaf/orders.py:11: a cancel past
it is refused), `docs/features/todays-pickups.md` (status `cancelled` drops an order from the list, loaf/db.py:74, 80),
`docs/features/sign-in.md` (`signed_in`, loaf/auth.py:50-56)

## What it does

- **REQ-4 Cancel an order.** The customer who placed an order, or a staff member, cancels it until the day before
  pickup; anyone else gets 404. As built: loaf/orders.py:36-45, loaf/db.py:73-75. Tested: tests/test_orders.py
  (test_cancel_before_pickup, test_cancel_refused_on_pickup_day); no test has staff cancel.

## Gotchas

- README.md:6 promises cancelling by replying to a confirmation email; no email is sent and nothing reads replies.
