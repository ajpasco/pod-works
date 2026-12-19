# Ordering

Surveyed 2026-12-18 from main at @APP@.
Roles: customer (any signed-in user)
Shares with: `docs/features/cancelling.md` (the orders table, loaf/schema.sql:12-18), `docs/features/todays-pickups.md`
(orders saved as `placed`, loaf/db.py:56, 78-80), `docs/features/sign-in.md` (`signed_in`, loaf/auth.py:50-56)

## What it does

- **REQ-1 Order bread.** A signed-in customer orders 1 to 12 items for a pickup day from tomorrow to 14 days ahead; the
  order is saved as placed, shows in their list and they get a confirmation email with the pickup day. As built:
  loaf/orders.py:20-33, loaf/db.py:51-62; the email, README.md:6. Tested:
  tests/test_orders.py (test_place_order_shows_in_my_orders, test_order_needs_an_item, test_pickup_day_limit).
- **REQ-2 My orders.** A customer sees only their own orders, latest pickup day first. As built: loaf/orders.py:14-17,
  loaf/db.py:65-66. Tested: tests/test_orders.py (test_customer_sees_only_their_orders).
- **REQ-3 Totals in integer cents.** Prices and totals are whole cents in the database. As built: loaf/schema.sql:10,
  loaf/schema.sql:16, loaf/db.py:51-62. Tested: tests/test_orders.py (test_total_counts_quantity).

## Gotchas

- The total ignores quantity: two loaves cost one (loaf/db.py:55); test_total_counts_quantity fails on it.
- Pickup up to 14 days ahead, where the README says 7 (loaf/orders.py:11).
- No screen adds a product: loaf/db.py:34-36 is called only from tests/conftest.py.
