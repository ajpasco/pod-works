# Today's pickups

Surveyed 2026-12-18 from main at @APP@.
Roles: staff
Shares with: `docs/features/ordering.md` (orders saved as `placed`, loaf/db.py:56, 78-80), `docs/features/cancelling.md`
(status `cancelled` drops an order, loaf/db.py:74, 80), `docs/features/sign-in.md` (`staff_only`, loaf/auth.py:59-65)

## What it does

- **REQ-5 Today's pickups.** Staff see today's placed orders at /staff/today with each customer's email; anyone else
  gets 403. As built: loaf/orders.py:48-51, loaf/db.py:78-80, loaf/auth.py:59-65. Tested: no for the list;
  tests/test_auth.py (test_staff_page_needs_staff) covers the refusal.

## Gotchas

- Only orders with status `placed` show (loaf/db.py:80).
