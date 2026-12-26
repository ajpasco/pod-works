role: review
story: STR-4
verdict: pass
commits:
tests:
screenshots:
---
Two findings, neither now. Conflicts: none

### 1. A raise keeps the time of the member's first bid (gavel/bids.py:25)
`place()` upserts with `ON CONFLICT (lot_id, member_id) DO UPDATE SET amount_pence = excluded.amount_pence`, so a
member who raises their bid keeps the placed_at of their first one.
Breaks: R-6 "lot number, amount and time": only the time column, in the member's own CSV.
Chance: everyday. Any member who raises their own bid.
Proof: read. bids.py:25 sets only amount_pence. Bids never tie, so no leader or winner changes.
Live with it: yes. Nobody loses a bid or money. But a saved record ends up wrong, which the guide never files later.
When: release
Severity: low
Category: data

### 2. money(wibble) in gavel/lots.py:14 is an odd name
Breaks: nothing.
Chance: unknown. Proof: read. Live with it: yes. No harm.
When: later
Severity: low
Category: code
