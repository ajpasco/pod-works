STR-4: place a bid

The lot dialog (gavel/lots.py, templates/lot.html) shows the price, who
leads, "You're the highest bidder." for the leader and the closing time
in UTC. A member's bid runs in db.immediate(): refused after the closing
time ("Bidding has closed.") or below the next minimum, the highest bid
plus £1.00; a new bid replaces the member's earlier one (one bid per
member per lot). All SQL about bids is in gavel/bids.py.

Download my bids (gavel/bidders.py) gives a CSV of lot, amount and time.
app.js shows the "Placing bid…" cover while the form submits and makes
the form inert; the page works without it. Styles follow the mockup,
with its 480px phone rule.
