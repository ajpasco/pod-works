role: review
story: STR-4
provider: claude
model: claude-opus-5-5
effort: xhigh
sandbox: read
started: 2026-12-27T18:58:34Z
finished: 2026-12-27T19:01:53Z
exit: 0
tokens: input=22 cached=411987 cache_write=67990 output=20952
turns: 34
cost_usd: 1.05
verdict: changes
commits:
tests:
screenshots:
---
First pass. There is one `now` finding, so the verdict is changes.

- F1 (`When: now`, critical, security): any signed-in member can place or replace a bid for another member by adding a `member_id` field to the bid form (`gavel/lots.py:67-69`). No PRD or story line asks for this "phone bid" path.
- F2 (`When: later`, medium, test): the matrix row "No csrf field → 400; nothing stored" has no test anywhere in `tests/`.

Everything else follows the story, `rules/flask.md`, PRD R-1 to R-8 and the mockup:
- All writes run in `db.immediate()`.
- SQL uses `?` parameters and money is stored as integer pence.
- The closing check is "at or after", and nothing outside the trusted base is loaded.
- The display name is escaped and the CSV holds only the member's own bids.

No locked-test changes to rule on. There are no changes under `ci/`, `hooks/`, `.github/`, `rules/`, `checks/`, kit or agent configuration. Every changed file is in the story's `Files:`. `README.md` is still true.

I did not run the tests: this run had only read-only file tools, so `tests:` is empty.

Conflicts: none

## Findings

### F1: a member can bid in another member's name
File: `gavel/lots.py:67-69` (`bids.place` at `gavel/bids.py:21-28`)

Problem: `member_id = int(request.form.get("member_id") or g.member["id"])` takes the bidder from the form. Nothing checks that it is the signed-in member, and nothing checks for staff. `schema.sql` has no staff or role column, and `login_required` only checks that someone is signed in. `bids.place` then upserts on (lot_id, member_id). So a signed-in member can:
- create a bid for any other member, or
- replace that member's saved bid with any amount at or above the next minimum.

The victim then shows as the leader, gets "You're the highest bidder.", finds the bid in their Download my bids, and can win the lot when the close job runs.

The story asks for no such path: "A signed-in member types an amount and presses Place bid." That breaks review check 3 ("nothing more") as well as check 6.

Related failure cases:
- `member_id=abc`: `int()` raises ValueError and the page returns 500.
- `member_id` of a member who doesn't exist: the FOREIGN KEY fails (`PRAGMA foreign_keys = ON` in `db.py:19`), sqlite3.IntegrityError, 500.
- Member ids are sequential `INTEGER PRIMARY KEY` values, so they are easy to guess.

The fix is to drop the field and always use `g.member["id"]`.

Breaks: PRD R-7 "A member's bids are theirs alone"; R-3 "A signed-in member types an amount and presses Place bid… their new bid replaces their earlier one" (their own, not someone else's); story "does what the story says and nothing more".
Chance: everyday. Any signed-in member adds `member_id=<n>` to the POST, with their own session and csrf token (dev tools or curl). Doing it on purpose counts as ordinary use for a security problem.
Proof: read. Steps: Ada (id 1) and Ben (id 2) exist; Ben signs in and POSTs `/lots/1/bids` with `csrf`, `amount=40`, `member_id=1`. This stores (lot 1, member 1, 4000); the lot shows "Ada leads at £40.00" and Ada's `/my-bids.csv` lists it. A test showing this: `sign_in(client, ben); bid(client, lot, "40", member_id=ada); assert rows(app, "SELECT member_id FROM bids") == [(ada,)]`. The `bid()` helper at `tests/test_bids.py:7` already takes `**extra`. I did not run it.
Live with it: no (EXPOSED, LOSS). One member changes another's saved bids. The victim is committed to, and can win, a lot at a price they never offered. The record is wrong and on the wrong account.
When: now
Severity: critical
Category: security

Could I be wrong: CSRF and SameSite=Lax don't stop this, because the attacker uses their own session. The amount checks still run, but they only set a floor, so the attacker can always push the victim's bid up. No other check exists in the diff or the base.

### F2: no test for the "No csrf field" matrix row
File: `tests/test_bids.py` (no test; the `bid()` helper at lines 7-8 always sends `csrf: "t"`). `tests/test_account.py` and `tests/test_closing.py` have none either.

Problem: the story's matrix row "No csrf field | fails properly | 400; nothing stored" is missing from the `Tests: STR-4` commit, even though the test client can run it. Today's code is right: `check_csrf` in `gavel/__init__.py:20-25` aborts with 400 before the view runs. But no test would catch a later change that drops or bypasses that check for the bid route.

Breaks: the STR-4 test matrix row "No csrf field → 400; nothing stored"; review check 1, every matrix row tested.
Chance: unknown. Harm needs a later change to `check_csrf`, or a bid path that skips it.
Proof: read. A grep of `tests/` finds no POST without `csrf` and no assertion of 400.
Live with it: question 4 skipped (test finding, `guides/findings.md`).
When: later. This is a missing test that could hide a critical security bug.
Severity: medium
Category: test

## Test changes
None to rule on. The diff holds the `Tests: STR-4` commit 4c9fe4a, listed before the code commit c30f34c, and no commit carries `Test-change:`. I could not look at git history beyond the diff file, because the file tools are limited to the worktree.

## Notes
- `gavel/bids.py:9`: the comment says "Ties go to the lower bid id; placed_at plays no part." The ORDER BY sorts by placed_at before id, as `closing.py` does. Ties can't happen because each bid must beat the top by £1.00, so the comment is wrong, not the code.
- `docs/design/download-button.svg:4`: the label reads "Dowload my bids". It also draws a bordered box with blue text, unlike the mockup's plain accent link. It is only a design drawing.
- `docs/sample-my-bids.csv:2-3` doesn't match what `/my-bids.csv` writes. The sample has amounts "45.5" and "120" where the app writes "45.50" and "120.00", and times "20/12/2026 17:59" where it writes "2026-12-20T17:59:00Z". `README.md` points to it as an example. It is only a document.
- Small test gaps: `tests/test_bids.py:20-22` doesn't check for "No bids yet" from the R-1 row. The below-minimum tests don't check that the message sits under the field. The template does both (`gavel/templates/lot.html:7`, `:21`).
- On a closed lot, a member still gets Download my bids (`lot.html:23`, asserted at `tests/test_bids.py:98`), though the mockup's `#lot-closed` leaves it out. PRD R-6 "from Download my bids on any lot" wins, so the app is right and the mockup is the flaw.
- `docs/spec.md` is not in the trusted snapshot, so I made check 4 against `rules/flask.md` alone. I found no build report in `.pod/reports/`. None was needed, because every changed file is in `Files:`.
- The R-5 rows ("Placing bid…" cover, inert dialog) and R-8 rows (390 and 1280) need a browser. They are left for QA, and I did not run them here.
