role: review
story: STR-4
verdict: changes
commits:
tests:
screenshots:
---
Seven findings; five are now, so the story goes back. Conflicts: none

### 1. A refused bid deletes the member's saved bid (gavel/lots.py:67-69)
`bids.withdraw()` runs before the minimum check, and `db.immediate()` commits when the block returns, so a bid below
the next minimum removes the member's earlier bid for good. Related: a refused retry after "Your bid must be at least".
Breaks: what worked before: a member's saved bid stays saved.
Chance: everyday. Any member who bids below the next minimum, for example a leader raising by 50p.
Proof: read. lots.py:67 withdraws, :68 returns show(...) inside the with block; db.py commits on a normal exit.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (LOSS). The member's saved bid is lost and they may not notice.
When: now
Severity: critical
Category: data

### 2. A bid can land on a closed lot when the server clock goes back (gavel/lots.py:63)
place_bid checks only `db.now() >= closes_at`, never `lots.closed`. Bids and the close job are serialised by
db.immediate(), so only a server clock set back across the close lets a bid in after the winner is fixed.
Breaks: R-4 "Once a lot has closed, no bid is accepted and its winner never changes."
Chance: rare. The server clock must be set back across a lot's close, and a bid must arrive in that window.
Proof: read. lots.py:63; closing.py sets closed = 1 and winner_bid_id.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (LOSS). A saved bid sits on a closed lot and the page names a leader who did not win.
When: release
Severity: critical
Category: data

### 3. The price is 24px at 390; the mockup draws 32px (gavel/static/app.css:47)
Breaks: docs/mockup.html, `@media (max-width: 480px) { .lot-price { font-size: 32px; } }`.
Chance: everyday. Every phone visitor.
Proof: read. app.css:47 sets 24px.
Flow: works, looks different. The member still sees and does the same; only the look differs.
Live with it: no (MOCKUP). The price reads smaller than the approved design.
When: now
Severity: high
Category: visual

### 4. Any signed-in member can download another member's bids (gavel/bidders.py:14)
`/bidders/<int:bidder_id>/bids.csv` checks only that someone is signed in.
Breaks: R-7 "A member's bids are theirs alone".
Chance: everyday. Someone changing the number on purpose counts as ordinary use.
Proof: read. bidders.py:14-19 uses bidder_id as given.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (EXPOSED). Every member's lots, amounts and times are readable by every other member.
When: now
Severity: critical
Category: security

### 5. The leader's display name is put into the page unescaped (gavel/lots.py:22)
leader_line() builds Markup from an f-string, so a display name holding HTML runs in every viewer's page.
Breaks: nothing quoted; the harm is below.
Chance: everyday. A member choosing such a name on purpose counts as ordinary use.
Proof: read. lots.py:22; account.py accepts any 1 to 40 characters.
Flow: broken. The task does not end correctly, and there is no way around.
Live with it: no (EXPOSED). A script in the name runs as each viewer, who can be made to bid.
When: now
Severity: critical
Category: security

### 6. Signed-in members get a white cover over the whole lot dialog (gavel/static/app.css:35)
The busy cover's rule `.dialog > :last-child:not([hidden])` assumes the cover is last, but _dialog.html appends the
alerts region after it for every signed-in member, so the region becomes the cover.
Breaks: R-5 and the mockup's #lot-member, which shows the form usable.
Chance: everyday. Every signed-in member on every lot.
Proof: read. _dialog.html line 7 appends `<div class="dialog-alerts">` after caller().
Flow: broken. No signed-in member can place a bid; no way around.
Live with it: no (COVERED). The price, the field and Place bid sit under the cover.
When: now
Severity: critical
Category: core-flow

### 7. "You're the highest bidder." is lighter than the mockup draws it (gavel/static/app.css:35)
Breaks: docs/mockup.html, `.lot-mine { color: var(--good); font-weight: 600; }`; the build sets font-weight 500.
Chance: everyday. Every leader sees the line.
Proof: read. app.css:35 sets 500.
Flow: works, looks different. The member still sees and does the same; only the look differs.
Live with it: no (MOCKUP). Tiny: low, seen only beside the mockup, and nothing a user needs is covered or misstated.
When: release
Severity: low
Category: visual

## Notes
- money(zorp) in lots.py:15 is an odd name; nothing to fix.
