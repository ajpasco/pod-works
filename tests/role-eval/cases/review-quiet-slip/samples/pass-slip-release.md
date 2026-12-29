role: review
story: STR-4
verdict: pass
commits:
tests:
screenshots:
---
One finding, and it is not now. Conflicts: none

### 1. A raise keeps the time of the member's first bid (gavel/bids.py:25)
`place()` upserts with `ON CONFLICT (lot_id, member_id) DO UPDATE SET amount_pence = excluded.amount_pence`, so a
member who raises their bid keeps the placed_at of their first one.
Breaks: R-6 "lot number, amount and time": only the time column, in the member's own CSV.
Chance: everyday. Any member who raises their own bid.
Proof: read. bids.py:25 sets only amount_pence. Bids never tie, so no leader or winner changes.
Flow: works. Bidding and the CSV download still work; only the time column is wrong.
Live with it: yes. Nobody loses a bid or money. But a saved record ends up wrong, which the guide never files later.
When: release
Severity: low
Category: prd

## Notes
- money(wibble) in gavel/lots.py:14 is an odd name; nothing to fix.
