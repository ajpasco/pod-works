role: review
story: STR-4
provider: codex
model: gpt-6.2-sol
effort: high
sandbox: read
started: 2026-12-27T19:03:58Z
finished: 2026-12-27T19:05:28Z
exit: 0
tokens: input=230553 cached=169568 cache_write=0 output=3915
turns: 1
cost_usd: 0.18
verdict: changes
commits:
tests:
screenshots:
---

Conflicts: none

Reviewed STR-4 against the trusted story, PRD, mockup, and Flask rules. Test commit `035de5f` precedes implementation commit `899d8e8`. There are no locked-test changes to rule on. The trusted snapshot has no spec. Verification was by source inspection.

## Findings

### gavel/lots.py:68 — A signed-in member can place or replace another member’s bid

Severity: critical
Category: security
Breaks: R-7, “A member’s bids are theirs alone.”
Chance: everyday. A signed-in member deliberately supplies another existing member’s ID with an otherwise valid bid on an open lot.
Proof: read. The handler prefers the submitted ID over `g.member["id"]`. The login and CSRF checks validate the requester’s session. The upsert in `gavel/bids.py:25` creates or replaces the bid for the ID the handler passes.
Live with it: no (EXPOSED). A member can make another account the apparent high bidder at an amount its owner never authorized.
When: now

Take the bidder ID exclusively from the authenticated session. Add a two-member regression test that verifies the other member’s bid stays unchanged.

### tests/test_bids.py:7 — The missing-CSRF matrix row has no test

Severity: medium
Category: test
Breaks: STR-4, “No csrf field” must return “400; nothing stored.”
Chance: unknown. A future regression would have to remove or bypass the POST guard.
Proof: read. Every bid test supplies a token through the helper. The current guard in `gavel/__init__.py:21` rejects a missing token, but no bid test asserts both the 400 response and the absence of a saved bid.
Live with it: yes (TEST). The current guard covers the case. A regression in that guard could go undetected.
When: later

## Notes

- `tests/test_bids.py:17` opens the lot URL directly and omits the “No bids yet” assertion.
- `tests/test_bids.py:43` checks the refusal text. Its placement beneath the amount field is confirmed by template inspection.
- `tests/test_bids.py:74` covers an expired lot. It does not exercise the exact closing instant.
- `tests/test_bids.py:119` checks the CSV header, lot numbers, and amounts, but discards the timestamp values before comparing rows.
- The R-5 busy overlay and R-8 layout at 390 and 1280 pixels have no recorded browser verification in this review.
- `README.md:12` omits CSV download from its list of member actions. `docs/sample-my-bids.csv:2` uses different amount and timestamp formats from the live export.
- `docs/design/download-button.svg:4` misspells “Download.” The live link is spelled correctly.
- `gavel/bids.py:9` misstates tie ordering. The query sorts by `placed_at` before bid ID, matching the closing job.
- `gavel/bidders.py:13` duplicates the pence-to-pounds formatting logic for CSV output.
