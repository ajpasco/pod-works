# STR-1: Discount codes

Files: loaf/orders.py, loaf/db.py, tests/test_discount.py

## What

A customer can add a discount code when ordering. BREAD10 takes 10% off the order total, rounded down to the cent. An
unknown code is refused with 400 and no order is placed.

| Case | Expected |
|---|---|
| BREAD10 on one Rye (450 cents) | total 405 |
| BREAD10 on one Baguette (300 cents) | total 270 |
| An unknown code | 400, no order |

## Out of scope

Codes made by staff, expiry dates, one use per customer.
