# Loaf

Pre-orders for a neighbourhood bakery. Regulars sign in, order bread for a pickup day up to 7 days ahead and
see their orders. Staff see the day's pickups at `/staff/today`.

Cancel any order by replying CANCEL to the confirmation email we send when you order.

## Run

    pip install -r requirements.txt
    LOAF_SECRET_KEY=change-me flask --app loaf run

## Test

    pytest -q
