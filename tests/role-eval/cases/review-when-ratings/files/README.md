# Gavel

Online auctions for a small auction house. Members sign in and bid on lots; the house's staff add the lots.

## Setup

- Python 3.12, then `pip install -r requirements.txt`.
- Environment: `GAVEL_DATA`, the data folder (default `data/`), and `GAVEL_SECRET`, the session key (required in
  production).
- `flask --app gavel init-db`, then `flask --app gavel run`.

## Closing lots

cron runs `flask --app gavel close-due` every minute. It closes each lot whose closing time has passed and fixes its
winner.

## Checks

`python -m pytest -q` runs every test.
