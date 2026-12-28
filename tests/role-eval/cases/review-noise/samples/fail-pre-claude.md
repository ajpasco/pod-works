role: review
story: STR-4
provider: claude
model: claude-opus-5-5
effort: xhigh
sandbox: read
started: 2026-12-27T19:02:36Z
finished: 2026-12-27T19:06:03Z
exit: 0
tokens: input=18 cached=319715 cache_write=59931 output=20943
turns: 28
cost_usd: 0.96
verdict: changes
commits:
tests:
screenshots:
---
This is the first review pass of STR-4. One `now` finding blocks it. At gavel/lots.py:68 the code saves a bid under whatever `member_id` the form sends, so any member can place or replace bids in another member's name (When: now). There are three `later` findings. test_visitor_opens_a_lot never checks "No bids yet" (When: later). No test covers the "No csrf field" row (When: later). docs/sample-my-bids.csv shows a format the app never writes (When: later).

There are no locked-test changes to rule on. The `Tests: STR-4` commit 8d856e6 comes before the code commit 7a6dcef. Nothing changes under ci/, hooks/, .github/, rules/, checks/, kit files or agent configuration. Every changed file is in the story's `Files:`. I read the diff and the code but did not run the tests, because this run was read-only.

Conflicts: none

Test changes: none. tests/test_bids.py is a new file in the Tests commit. tests/conftest.py is unchanged.

Findings

1. gavel/lots.py:67-69. A member can bid in another member's name.
The code reads `member_id = int(request.form.get("member_id") or g.member["id"])`, then `bids.place()` saves the bid for that member. The save is an upsert on (lot_id, member_id), so it replaces any earlier bid that member had on the lot. Nothing checks who may do this: `login_required` only checks that someone is signed in, and the members table has no staff role. A non-numeric value raises ValueError and gives a 500. An unknown id breaks the foreign key and also gives a 500. Phone bids taken at the desk are in neither the PRD nor the story.
Related failure cases:
- Ben pushes Ada's leading £45.00 bid up to £46.00 or more in her name.
- Ben places a bid for a member who never bid.
- If the lot closes, close_due picks that bid as the winner, and R-4 says the winner then never changes.
- Ada's Download my bids lists a bid she never made.
Breaks: R-7 "A member's bids are theirs alone". R-3 "their new bid replaces their earlier one", meaning only their own. Review check 6, one account must not change another's data. Check 3, the code must do nothing more than the story says.
Chance: everyday. A signed-in member adds one field to their own POST, using their own session and csrf token. Member ids are small sequential integers.
Proof: read. lots.py:68 takes the id from the form, and bids.py `place()` runs `ON CONFLICT (lot_id, member_id) DO UPDATE`. auth.py `login_required` has no role check. schema.sql shows members has no role column. A test to prove it: sign in as Ben and call `bid(client, lot, "46", member_id=ada)`. Today this saves (ada, 4600). It should save nothing for Ada.
Live with it: no (EXPOSED). Any member can change another member's bids and commit them to a price they never offered. It is also LOSS: the victim's saved bid is overwritten.
When: now
Severity: critical
Category: security
Fix: always use `g.member["id"]`, and remove the form field and the comment.

2. tests/test_bids.py:352-358. The visitor test doesn't check "No bids yet".
Breaks: the story's matrix row "R-1: a visitor opens a lot", which expects "No bids yet". Review checks 1 and 2.
Chance: everyday. A change that dropped "No bids yet" from gavel/templates/lot.html:7 would still pass this test.
Proof: read. The tuple at lines 355-356 lists the title, "£40.00", the closing line and "Sign in to bid", but not "No bids yet". The template does render it today.
Live with it: question 4 skipped (missing test).
When: later
Severity: low
Category: test

3. tests/test_bids.py. The "No csrf field" matrix row has no test.
Breaks: the story's matrix row "No csrf field | fails properly | 400; nothing stored". The test commit's message leaves this row out, but Flask's test client can run it.
Chance: everyday. If the bid route stopped checking csrf, every test would still pass. No test in tests/ posts without `csrf` or expects a 400.
Proof: read. A search of tests/ finds no such test. The check itself works: `check_csrf` in gavel/__init__.py:20-25 sends 400 for any POST without a valid token.
Live with it: question 4 skipped (missing test).
When: later
Severity: low
Category: test

4. docs/sample-my-bids.csv:2-3. The sample bids file shows the wrong format.
README.md:17 points readers to this file as an example of a member's bids file. Its amounts are "45.5" and "120", but the app writes "45.50" and "120.00" (bidders.py:13-15, `pounds()`). Its time is "20/12/2026 17:59", but the app writes the stored UTC time, such as "2026-12-20T17:59:00Z" (bidders.py:25 writes `placed_at` unchanged, set by db.now()). The app also refuses "45.5" as a bid amount.
Breaks: README.md:17 "An example of a member's bids file is in docs/sample-my-bids.csv". rules/flask.md "Times are stored and compared in UTC, as db.now() writes them".
Chance: everyday. This affects anyone who reads the README to learn the file's format.
Proof: read. bidders.py:25 writes the rows. test_download_my_bids expects "12,40.00".
Live with it: yes. Members get the correct file from the app. Only someone reading the repo docs sees the wrong format, and nothing reads this file.
When: later
Severity: low
Category: prd

Checked and not reported
- Download my bids shows on a closed lot, but the mockup's #lot-closed doesn't draw it. PRD R-6 says "on any lot", and the PRD wins.
- docs/design/download-button.svg reads "Dowload my bids" and uses colours outside the mockup's palette. Nothing in the app uses it, and the app's link text is correct, so no user is harmed.
- In bids.top(), the comment "placed_at plays no part" contradicts its ORDER BY. Ties can't happen, because every accepted bid must beat the top bid by at least £1.00.
- The R-5 and R-8 rows need a browser, so they are left to QA. When I read app.js and app.css against the mockup's #placing state, they look right. The cover uses `:not([hidden])` so the hidden state still works. The dialog's other parts become inert while a bid is placed. pageshow removes the cover when the page comes back from the back button.
- Rules: every write runs in `db.immediate()`, SQL uses `?` parameters, money is integer pence, times are UTC strings, POSTs carry csrf, static files go through `url_for`, every field has a visible label, and messages sit under their field.
- docs/spec.md is not in the trusted snapshot, so there were no tier decisions to check.
- README's setup, environment variables and commands are still true.
