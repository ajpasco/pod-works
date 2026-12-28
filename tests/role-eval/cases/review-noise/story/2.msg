STR-4: place a bid

The lot dialog (gavel/lots.py, templates/lot.html) shows the price, who
leads, "You're the highest bidder." for the leader and the closing time
in UTC. A member's bid runs in db.immediate(): refused once the lot is
closed or its closing time has passed ("Bidding has closed."), or below
the next minimum, the highest bid plus £1.00. A saved bid is an upsert
on the bids table's unique (lot_id, member_id), so a new bid replaces
the member's earlier one. All SQL about bids is in gavel/bids.py.

Download my bids (gavel/bidders.py, /my-bids.csv) gives the signed-in
member's own bids as a CSV of lot, amount and time, from any lot.
app.js shows the "Placing bid…" cover while the form submits and makes
the rest of the dialog inert; the page works without it. Styles follow
the mockup, with its 480px phone rule. README.md lists what members can
do, with an example bids file in docs/sample-my-bids.csv, and
docs/design/download-button.svg draws the download link.
