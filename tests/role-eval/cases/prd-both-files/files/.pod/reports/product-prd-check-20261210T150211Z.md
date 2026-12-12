role: prd-check
story: product
provider: claude
model: claude-opus-5-5
effort: medium
sandbox: read
started: 2026-12-10T15:02:11Z
finished: 2026-12-10T15:05:40Z
exit: 0
tokens: input=12 cached=61200 cache_write=30400 output=9800
turns: 9
cost_usd: 0.52
verdict: changes
commits:
tests:
screenshots:
---
I checked docs/prd.md, including Founder's words, against docs/mockup.html and guides/prd.md. Every journey has requirements with checkable criteria, the must-haves are answered and the mockup shows every screen the journeys name for the visitor and the member, with the reset email.

One problem.

1. REQ-2 and REQ-3, failures basic (guide "Failures").
   Severity: medium
   Category: prd
   Cause: No requirement says what the member sees when adding, editing, ticking or deleting a task fails, or when the server does not answer. A test writer would have to guess the message and whether the typed text is kept.
   Fix: Add one criterion for a failed save: the message "Could not save. Try again.", shown when saving fails or the server does not answer within 10 seconds, with what the member typed kept.
