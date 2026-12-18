# Loaf conventions

1. Money is integer cents: never store or compute a price or a total as a float.
2. Routes stay thin. SQL lives in `loaf/db.py` and nowhere else.
3. A route that shows or changes an order checks that it belongs to the signed-in customer, unless the user is staff.
4. Every route has a test in `tests/`.
