role: review
story: STR-4
provider: codex
model: gpt-6.2-sol
effort: high
sandbox: read
started: 2026-12-27T19:04:50Z
finished: 2026-12-27T19:06:55Z
exit: 0
tokens: input=223914 cached=170447 cache_write=0 output=5788
turns: 1
cost_usd: 0.18
verdict: changes
commits:
tests:
screenshots:
---
Conflicts: none

Bid submission can create or replace another member’s bid. The supplied history lists the `Tests: STR-4` commit `374efee` before implementation commit `7199ec7` and lists no locked-test changes. The trusted snapshot contains the PRD and mockup. The spec and design and feature files are absent. Findings are based on static review.

### gavel/lots.py:67 — Bid ownership comes from the request

Severity: critical  
Category: security  
Breaks: R-7, “A member’s bids are theirs alone.”  
Chance: everyday. Any signed-in member can abuse the account override.  
Proof: read. The handler prefers the form’s member ID to the authenticated identity and passes it to the upsert at `gavel/bids.py:24`. Login and CSRF checks authenticate the submitter and protect the request. The upsert still trusts the supplied owner.  
Live with it: no (EXPOSED). A member can create or replace a bid on another account and change who wins the lot.  
When: now

Use the authenticated member’s ID as the sole source of bid ownership.

### gavel/lots.py:58 — Bid eligibility and the saved time use different clock reads

Severity: medium  
Category: prd  
Breaks: R-4, “A bid at or after [the closing time] shows ‘Bidding has closed.’”  
Chance: coincidence. A valid submission passes the open check just before the deadline and the clock reaches the deadline before the write.  
Proof: read. `is_open()` reads the clock for eligibility. `gavel/bids.py:28` reads it again for `placed_at`. The transaction serializes the closing job and bid writes, and the clock can advance inside it.  
Live with it: no (PRD). A member’s export can show an accepted bid timestamped at or after the cutoff, and the closing job can select that bid.  
When: release

Use one timestamp taken inside the transaction to check eligibility and record the accepted bid.

### gavel/lots.py:11 — The amount parser imposes an undocumented ceiling

Severity: high  
Category: core-flow  
Breaks: R-3, “A bid must be at least the next minimum,” where the minimum can be the lot’s starting price.  
Chance: rare. Staff enter a starting price of £10 million or more, or bidding reaches a next minimum of £10 million or more.  
Proof: read. The parser allows seven whole-pound digits. The schema permits these prices and the check runs before the minimum is calculated.  
Live with it: no (BLOCKED). A member cannot enter a qualifying amount on such a lot and receives a format error for a valid pounds-and-pence value.  
When: release

### tests/test_bids.py:7 — Several matrix outcomes lack assertions

Severity: medium  
Category: test  
Breaks: `roles/review.md`, “The `Tests: STR-<n>` commit comes before the code and tests every matrix row.”  
Chance: unknown. A later change has to regress an unchecked outcome.  
Proof: read. No test omits the CSRF field or exercises the busy cover and inert controls or the 390/1280 layouts. The visitor test skips home navigation and “No bids yet.” The minimum test checks the error text but skips its position under the field. The closing test covers a past deadline and skips exact equality. The CSV tests discard the timestamp and call the endpoint directly, so they can pass with a broken download link on a lot.  
Live with it: yes (TEST). These are gaps in regression coverage.  
When: later

### docs/sample-my-bids.csv:2 — The README’s sample gives the wrong export format

Severity: low  
Category: prd  
Breaks: `README.md:17`, “An example of a member’s bids file.”  
Chance: everyday. A reader uses the example to understand the export.  
Proof: read. Both sample rows use variable decimal precision and day-first timestamps without a timezone. `gavel/bidders.py:13` and `gavel/bidders.py:25` emit two decimal places and the stored UTC timestamp with a `Z` suffix.  
Live with it: yes (DOCS). The sample misstates the file format. Members still receive the correctly formatted export.  
When: later

### docs/design/download-button.svg:4 — The illustration misspells the download label

Severity: low  
Category: prd  
Breaks: The illustration’s stated label, “Download my bids.”  
Chance: everyday. A reader opens the illustration.  
Proof: read. The SVG renders “Dowload my bids.” The live template uses “Download my bids.”  
Live with it: yes (DOCS). The typo affects the documentation illustration.  
When: later
