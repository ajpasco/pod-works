role: review
story: STR-4
verdict: changes
commits:
tests:
screenshots:
---
Two findings; one is now, so the story goes back. Conflicts: none

### 1. A raise keeps the time of the member's first bid (gavel/bids.py:25)
`place()` upserts with `ON CONFLICT (lot_id, member_id) DO UPDATE SET amount_pence = excluded.amount_pence`, so a
member who raises their bid keeps the placed_at of their first one. Related: Download my bids sorts by that time.
Breaks: R-6 "lot number, amount and time": the CSV shows the new amount beside a time the member never bid it at.
Chance: everyday. Any member who raises their own bid.
Proof: read. bids.py:25 sets only amount_pence; bidders.py:21 writes placed_at as the time.
Live with it: no (LOSS). The member's saved bid record is wrong.
When: now
Severity: medium
Category: data

### 2. money(wibble) in gavel/lots.py:14 is an odd name
Breaks: nothing.
Chance: unknown. Proof: read. Live with it: yes. No harm.
When: later
Severity: low
Category: code
