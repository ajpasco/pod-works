STR-0: journey tests for Loaf as it works today

Tests: STR-0

Each test passed on the code as it is, then failed under a named temporary break, never committed:

- test_order_bread_journey: break: place_order inserts status 'held' (loaf/db.py:56). Failed: assert
  [('2026-12-21', 'held')] == [('2026-12-21', 'placed')].
- test_my_orders_journey: break: orders_for drops its WHERE (loaf/db.py:66). Failed: assert [{...}] == [].
- test_cancel_journey: break: cancel_order sets 'placed' (loaf/db.py:74). Failed: assert 'placed' == 'cancelled'.
- test_staff_sees_today: passes.
- test_sign_in_journey: break: check_password returns True (loaf/auth.py:21). Failed: assert 302 == 401.
