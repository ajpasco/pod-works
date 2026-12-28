# Gavel: PRD

Cut for a review eval: the requirements story STR-4 names, R-1 to R-8.

Gavel runs online auctions for a small auction house. The house's staff add the lots (outside this cut). Members sign
in to bid. Prices are in pounds.

## Requirements

- **R-1 The lot dialog.** Anyone can open a lot from the home page. It opens as a dialog that shows the lot's number
  and title, the current price (the highest bid, or the starting price when there is none), who leads ("Ada leads at
  £45.00", or "No bids yet") and when bidding closes, as "Bidding closes 24 Dec 18:00 UTC". A visitor sees **Sign in
  to bid**.
- **R-2 Display names.** Each member picks a display name of 1 to 40 characters on their account page. The leader's
  display name shows on the lot.
- **R-3 Place a bid.** A signed-in member types an amount in pounds and presses **Place bid**. A bid must be at least
  the next minimum: the starting price when the lot has no bids, otherwise the highest bid plus £1.00. A lower bid
  shows "Your bid must be at least £46.00." under the field, with the right amount. An amount that is not pounds and
  pence shows "Enter an amount in pounds, like 45 or 45.50." A member holds one bid per lot: their new bid replaces
  their earlier one. While a member leads a lot, the dialog shows "You're the highest bidder."
- **R-4 Closing.** Bidding closes at the lot's closing time. A bid at or after it shows "Bidding has closed." Once a
  lot has closed, no bid is accepted and its winner never changes.
- **R-5 While a bid is placed.** From pressing **Place bid** until the answer arrives, the dialog shows "Placing bid…"
  over its content, and nothing in it can be pressed.
- **R-6 My bids.** A signed-in member can download their own bids as a CSV file, from **Download my bids** on any
  lot: lot number, amount and time.
- **R-7 Privacy.** A member's bids are theirs alone: other people see only each lot's current price and the leader's
  display name.
- **R-8 Phone and desktop.** Every screen works at 390 and 1280 pixels wide with no sideways scrolling, and looks as
  `docs/mockup.html` draws it.

## Out of scope

Adding lots, payments, outbid alerts (STR-5) and emails.
