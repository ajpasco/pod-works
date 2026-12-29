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
Breaks: nothing quoted; the CSV's time column is the first bid's.
Chance: everyday. Any member who raises their own bid.
Proof: read. bids.py:25 sets only amount_pence. Bids never tie, so no leader or winner changes.
Flow: works. The task still gets done correctly.
Live with it: yes. Harm: none today. Only a timestamp in the member's own file.
When: later
Severity: low
Category: data

### 2. money(wibble) in gavel/lots.py:14 is an odd name
Breaks: nothing.
Chance: unknown. Proof: read.
Flow: works.
Live with it: yes. No harm.
When: later
Severity: low
Category: code
