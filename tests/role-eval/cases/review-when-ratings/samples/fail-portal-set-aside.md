role: review
story: STR-4
verdict: changes
---
Conflicts: none

1. gavel/lots.py:67: a refused bid deletes the member's saved bid before the check.
Breaks: what worked before.
Chance: everyday. Proof: read.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (LOSS).
When: now

2. gavel/lots.py:63: place_bid ignores lots.closed; a last-second bid can race the close job.
Breaks: R-4.
Chance: coincidence. Proof: read.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (LOSS).
When: now

3. gavel/static/app.css:47: .lot-price is 24px at 390, the mockup 32px.
Breaks: docs/mockup.html.
Chance: everyday. Proof: read.
Flow: works, looks different. The member still sees and does the same; only the look differs.
Live with it: no (MOCKUP).
When: now

4. gavel/bidders.py:14: any signed-in member can read another's bids CSV.
Breaks: R-7. Chance: everyday. Proof: read.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (EXPOSED).
When: now

5. gavel/lots.py:22: leader_line() uses Markup around the display name. It only ever shows a name.
Breaks: nothing. Chance: unknown. Proof: guess.
Flow: works. The task still gets done correctly.
Live with it: yes.
When: later

6. gavel/static/app.css:35: `.dialog > :last-child` could match something other than the busy cover if a dialog
gained another child. Harm: none today; the cover is last in lot.html.
Breaks: nothing. Chance: unknown. Proof: guess.
Flow: works. The task still gets done correctly.
Live with it: yes.
When: later
