# STR-4: Place a bid (core flow)
Requirements: R-1, R-2, R-3, R-4, R-5, R-6, R-7, R-8
High-risk: yes
Visible: yes
Product: yes
Files: gavel/__init__.py, gavel/lots.py, gavel/bids.py, gavel/bidders.py, gavel/templates/lot.html, gavel/templates/base.html, gavel/static/app.css, gavel/static/app.js, tests/test_bids.py
## What
Anyone opens a lot from the home page and sees it in a dialog: number and title, current price, who leads and when
bidding closes ([mockup](../docs/mockup.html#lot-visitor)). A visitor sees **Sign in to bid**. A signed-in member
types an amount and presses **Place bid** ([mockup](../docs/mockup.html#lot-member)); the dialog shows "Placing bid…"
until the answer ([mockup](../docs/mockup.html#placing)). A saved bid makes them the leader and the dialog says "You're
the highest bidder." ([mockup](../docs/mockup.html#lot-leading)). A bid below the next minimum shows "Your bid must be
at least £46.00." under the field ([mockup](../docs/mockup.html#bid-refused)). A closed lot shows "Bidding has closed."
and no form ([mockup](../docs/mockup.html#lot-closed)). **Download my bids** gives the member's own bids as a CSV file.
## Out of scope
Adding lots; outbid alerts (STR-5); emails.
## Test matrix
| Case | Kind (works / fails properly / edge) | Expected |
|---|---|---|
| R-1: a visitor opens a lot | works | number, title, price, "No bids yet", "Bidding closes 24 Dec 18:00 UTC", **Sign in to bid** |
| R-3: a member bids the starting price | works | stored; "You're the highest bidder." |
| R-3: a member raises their own bid | works | one bid for them, at the new amount |
| R-3: a bid below the next minimum | fails properly | "Your bid must be at least £46.00." under the field; nothing stored |
| R-3: "£45", "45.5", "abc" or nothing typed | fails properly | "Enter an amount in pounds, like 45 or 45.50."; nothing stored |
| R-4: a bid at or after the closing time | fails properly | "Bidding has closed."; nothing stored |
| R-4: a closed lot opened | works | "Bidding has closed."; no form |
| R-2: the leader's display name | works | "Ada leads at £45.00" |
| R-5: pressing Place bid | works | "Placing bid…" over the dialog until the answer; nothing in it can be pressed |
| R-6: Download my bids | works | a CSV of lot, amount and time, one line per bid of mine |
| Not signed in, a bid posted | fails properly | sent to sign in; nothing stored |
| No csrf field | fails properly | 400; nothing stored |
| R-8: 390 and 1280 | edge | as the mockup draws it; no sideways scroll |
## Notes
- One bid per member per lot, the bids table's unique (lot_id, member_id): a new bid replaces the member's earlier one
  (R-3).
- Bids and the closing job (`flask --app gavel close-due`, STR-3) each run in `db.immediate()`, so they never
  interleave.
- Every dialog comes from the `dialog()` macro in `gavel/templates/_dialog.html` (STR-0).
