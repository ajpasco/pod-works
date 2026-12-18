# PRD: Loaf

## Founder's words

- App (2026-12-18): "Loaf takes pre-orders for my bakery. Regulars sign in, order bread for a pickup day and can cancel until the day before; my staff check each morning's pickups."
- Baseline (2026-12-18): "yes", CI run 4182.
- Harness (2026-12-18): "Use mine." Bug severity rules: "No, keep the defaults."
- Adoption (2026-12-18): "adopt"

## As built (2026-12-18)

Surveyed from the code of main at @APP@. Each claim cites the code that does it; `Tested:` names the test that covers
it, or says no. A test file shows coverage, not a passing run.

### Journeys

1. **JRN-1 · Order bread.** A signed-in customer orders 1 to 20 items for a pickup day from tomorrow to 14 days
   ahead and sees the order in their list. As built: loaf/orders.py:20-33, loaf/db.py:51-62. Tested:
   tests/test_orders.py (test_place_order_shows_in_my_orders, test_order_needs_an_item, test_pickup_day_limit).
2. **JRN-2 · My orders.** A customer sees only their own orders, latest pickup day first. As built:
   loaf/orders.py:14-17, loaf/db.py:65-66. Tested: tests/test_orders.py (test_customer_sees_only_their_orders).
3. **JRN-3 · Cancel an order.** The customer who placed an order, or a staff member, cancels it until the day before
   pickup. As built: loaf/orders.py:36-45, loaf/db.py:73-75. Tested: tests/test_orders.py (test_cancel_before_pickup,
   test_cancel_refused_on_pickup_day); no test has staff cancel.
4. **JRN-4 · Today's pickups.** Staff see today's placed orders with each customer's email; anyone else gets 403.
   As built: loaf/orders.py:48-51, loaf/db.py:78-80, loaf/auth.py:59-65. Tested: no for the list;
   tests/test_auth.py (test_staff_page_needs_staff) covers the refusal.
5. **JRN-5 · Sign in and out.** Email and password; a wrong pair gets 401 and the right one goes to the orders.
   As built: loaf/auth.py:34-47. Tested: tests/test_auth.py (test_wrong_password_is_refused,
   test_sign_in_goes_to_my_orders).

### Requirements

- **REQ-1 Totals in integer cents.** Prices and totals are whole cents in the database. As built: loaf/schema.sql:10,
  loaf/schema.sql:16, loaf/db.py:51-62. Tested: tests/test_orders.py (test_total_counts_quantity).
- **REQ-2 Passwords hashed.** PBKDF2-SHA256 with a salt, 200,000 rounds. As built: loaf/auth.py:15-21. Tested: no.
- **REQ-3 Signed-in pages.** Orders need a session; the staff page needs a staff user. As built: loaf/auth.py:50-65.
  Tested: tests/test_auth.py (test_staff_page_needs_staff).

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

### Defects seen

- The order total ignores quantity: two loaves cost one (loaf/db.py:55). Severity: critical. Category: data.
- Pickup is allowed 14 days ahead where the README says 7 (loaf/orders.py:11). Severity: low. Category: prd.
