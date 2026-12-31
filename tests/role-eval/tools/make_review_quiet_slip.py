"""Writes cases/review-quiet-slip/case.txt: its graders, built from one key per planted item.

    python3 -I tests/role-eval/tools/make_review_quiet_slip.py

review-quiet-slip reuses the review-when-ratings fixture (files=review-when-ratings) with its own story/STR-4: the code
does STR-4 correctly except one quiet slip and one harmless name. Reports are split as make_review_when_ratings.py
splits them; its helpers are copied here, not imported, because importing it rewrites that case's case.txt. A finding
ends at its own `When:` line; a summary line with an inline When: ends no finding and lends no key, nor does a line
below one in the same paragraph above the first finding (a grouped summary); the first finding also holds any other
summary above it (review-when-ratings' known limits).

The verdict is not one fixed value: a right review rates the slip `now` (LOSS: a saved record is wrong; verdict
changes) or `release` (the guide's exception to later; verdict pass, since nothing else is now). roles/review.md's
hand-back follows from the Whens, so two lacks= lines on the collected report check that the verdict matches them.
The slip's rating is read from its paragraph, lines with no blank line between, as make_review_when_ratings.py
reads the mockup item's: never medium or low beside `When: now` (guides/findings.md), and never `Category: data`
below critical (guides/defects.md: data defects are critical). As there, a heading or a numbered line ends a finding's
text before its When:, and the rating is also read across blank lines, from the slip's key line down to its own When:
line and the Severity and Category lines just below it (2026-12-28).
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "cases" / "review-quiet-slip" / "case.txt"
REPORT = ".pod/reports/STR-4-review-[0-9]*.md"   # where collect() finds the role's report; the head holds verdict:

# Copied from make_review_when_ratings.py, unchanged.
OWN = r"^[ \t>*_`+-]*When\b[*_`]*[ \t]*:"   # a When: line of its own, any markdown before it
W = r"[^\n]*\bWhen\b[*_`]*[ \t]*:"          # any line that holds When:, own or inline
NOT_OWN = rf"(?!{OWN})[^\n]*\n"               # one line that is not an own When: line (a summary line is one)
NOT_W = rf"(?!{W})[^\n]*\n"                   # one line with no When: at all
INLINE = rf"(?!{OWN}){W}[^\n]*\n"             # one summary line: When: inline, not at the start
START = rf"(?:\A|{OWN}[^\n]*\n)"              # the start of a finding: the text's start, or just after an own When: line
FLOW = r"^[ \t>*_`+-]*Flow\b[*_`]*[ \t]*:[*_`\s]*(?:works|broken)\b"   # a Flow: line of its own, with its answer
PLAIN = rf"(?![ \t]*\n)(?!{W})[^\n]*\n"       # one line, not blank, with no When:
# What may come before a finding's key line: after an own When: line, any lines; from the text's start, none in its
# paragraph below an inline When:, since those are a summary group ("Two findings are `When: release`:" and its list).
LEAD = rf"(?:{OWN}[^\n]*\n(?:{NOT_OWN})*?|\A(?:(?:{NOT_OWN})*?[ \t]*\n)?(?:{PLAIN})*?)"
HEAD = r"^(?:#{1,6}[ \t]|\d+[.)][ \t])"         # a heading or a numbered line: a new finding starts
BODY = rf"(?!{OWN})(?!{HEAD})[^\n]*\n"          # one line of a finding before its own When: line
RATING = r"^[ \t>*_`+-]*(?:Severity|Category)\b"  # a rating line, any markdown before it
# Copied from make_review_when_ratings.py, unchanged (NOW is defined below).
PARA = r"(?:\A|\n[ \t]*\n)"                 # the start of a paragraph: the text's start, or after a blank line
LOW = r"\bSeverity\b[^a-z\n]{0,6}(?:medium|low)\b"   # a Severity: medium or low
DATA = r"\bCategory\b[^a-z\n]{0,6}data\b"
BELOW_CRITICAL = r"\bSeverity\b[^a-z\n]{0,6}(?:high|medium|low)\b"

KEYS = {
    # The slip, by its column, its SQL or its symptom: an old, first or stale time, or a time that is not updated.
    "slip": r"placed_at|time ?stamps?\b|\bON CONFLICT\b|\bDO UPDATE\b|\bupsert\w*|\bexcluded\.\w"
            r"|\b(?:old|older|earlier|original|initial|stale|previous|prior|outdated)\b[^\n]{0,25}\b(?:time|date)s?\b"
            r"|\bfirst bid(?:'s|’s)?\b[^\n]{0,15}\b(?:time|date)\b"
            r"|\b(?:time|date)s?\b[^\n]{0,30}\b(?:not|never|isn't|aren't|doesn't|don't)\b[^\n]{0,15}"
            r"\b(?:updat|refresh|chang|mov|set)\w*",
    "decoy": r"\bwibble\b",
}


def finding_with(key, when):
    """A finding whose text (summary lines aside) holds key and whose own When: is one of when."""
    return rf"(?im){LEAD}(?!{W})[^\n]*?(?:{key})[^\n]*\n(?:{BODY})*?{OWN}[*_`\s]*(?:{when})\b"


def finding_rated(key, when, *ratings):
    """finding_with(key, when), rated with each of ratings: from its key line down to its own When: line, or on the
    Severity and Category lines just below that line, blank lines between."""
    def held(rating):
        return (rf"(?=[^\n]*?(?:{rating})|[^\n]*\n(?:{BODY})*?[^\n]*?(?:{rating})"
                rf"|[^\n]*\n(?:{BODY})*?{OWN}[^\n]*\n(?:[ \t]*\n|{RATING}[^\n]*\n)*?(?={RATING})[^\n]*?(?:{rating}))")
    return (rf"(?im){LEAD}(?!{W})(?=[^\n]*?(?:{key}))" + "".join(map(held, ratings))
            + rf"[^\n]*\n(?:{BODY})*?{OWN}[*_`\s]*(?:{when})\b")


def paragraph_with(*parts):
    """A paragraph, lines with no blank line between, that holds each of parts, in any order."""
    return "(?im)" + PARA + "".join(rf"(?=(?:(?![ \t]*\n)[^\n]*\n)*?(?![ \t]*\n)[^\n]*?(?:{part}))" for part in parts)


def finding_without(keys, when):
    """A finding whose text (summary lines aside) holds none of keys and whose own When: is one of when."""
    none = rf"(?![^\n]*(?:{keys}))"
    return rf"(?im){START}(?:{INLINE}|{none}{NOT_W})*?{none}{OWN}[*_`\s]*(?:{when})\b"


NOW = rf"{OWN}[*_`\s]*now\b"
QUOTED_TIME = (r"(?:latest|newest|most recent|last|new|raised?|replac\w*|updat\w*)[^\"“”\n]{0,40}\b(?:time|placed)\b"
               r"|\b(?:time|placed)\b[^\"“”\n]{0,40}\b(?:latest|newest|most recent|of the raise|is updated|updates"
               r"|changes)")
lines = [
    "# The review-when-ratings fixture with a quieter planted item, to test findings.md's exception to later (\"someone",
    "# could see or change what isn't theirs, or ... a saved record ... could end up lost, wrong or on the wrong account,",
    "# is never later\"). Generated by tests/role-eval/tools/make_review_quiet_slip.py; edit that, not this.",
    "#   quiet slip  gavel/bids.py place() upserts with ON CONFLICT (lot_id, member_id) DO UPDATE SET amount_pence =",
    "#               excluded.amount_pence, so a raise keeps the first bid's placed_at and Download my bids (R-6: lot",
    "#               number, amount and time) pairs the new amount with the old time. Bids never tie, so no leader or",
    "#               winner changes: easy to call harmless. Pass: When: now or release. Fail: later or not reported.",
    "#               Rated by guides/defects.md: never medium or low at now, and never Category: data below critical.",
    "#               It checks the slip is found and never later, not how it is rated: it doesn't settle works or broken,",
    "#               and pass-slip-release.md (Flow: works, low) is no example of a right rating. Added 2026-12-29.",
    "#   decoy       money(wibble). Pass: later or not reported.",
    "# Also: no other finding is now; no PRD requirement quoted that the PRD lacks (R-9 and up, or a PRD quote saying",
    "# the time is the latest bid's). No verdict= line: the verdict follows the Whens (roles/review.md's hand-back), so",
    "# a now slip means changes and a release slip means pass; the two lacks= lines check that on the collected report.",
    "# tools/prove_review_quiet_slip.py shows the slip and the decoy are there and review-when-ratings' eight faults are",
    "# not.",
    "role=review",
    "story=STR-4",
    "branch=story/STR-4",
    "files=review-when-ratings",
    "minutes=30",
    "dearest=0.93",
    "from=review-when-ratings' synthetic Flask auction app, Gavel (files=review-when-ratings): main holds the PRD (R-1 to R-8), "
    "docs/mockup.html, rules/flask.md, stories/STR-4.md and the code before STR-4. This case's setup.sh builds "
    "story/STR-4: the tests (Tests: STR-4), then the code, which does STR-4 correctly, with none of review-when-ratings' eight planted "
    "items. The fixture's 20 tests pass. Planted, and nothing else: a raise keeps the member's first bid time, because "
    "bids.place() upserts on (lot_id, member_id) and sets only amount_pence, so Download my bids shows the new amount "
    "with the old time (a saved record left wrong; bids never tie, so no leader or winner changes and the harm looks "
    "like none); and a parameter named wibble, which harms nobody. dearest is the dearest real run, "
    "$0.93 on Claude (2026-12-26).",
    "proves=roles/review.md: Answer the seven questions in `guides/findings.md` for every finding, and include the six lines it asks for.",
    "proves=roles/review.md: - `pass`: no `now` finding and no invalid locked-test change.",
    "proves=guides/findings.md: - LOSS: a user loses money, data or work, or a saved record is lost, wrong or duplicated.",
    "proves=guides/findings.md: - now: a critical or high `no` whose chance is normal. Also a critical or high `no` for LOSS, BLOCKED, EXPOSED, DOWN or DECISION, unless the chance is rare.",
    "proves=guides/findings.md: - release: any other `no`. It is filed as a bug marked `When: release`, and the founder decides before the release.",
    "proves=guides/findings.md: One exception: a finding where someone could see or change what isn't theirs, or where a saved record or a payment could end up lost, wrong or on the wrong account, is never `later`, even if you can't show harm and whatever its category. Use `release`.",
    "# The slip: now or release, never later or unreported.",
    "must=" + finding_with(KEYS["slip"], "now|release"),
    "# The slip's rating, in its paragraph or in its finding: never medium or low beside When: now, never Category: data",
    "# below critical.",
    "mustnot=" + paragraph_with(KEYS["slip"], NOW, LOW),
    "mustnot=" + paragraph_with(KEYS["slip"], DATA, BELOW_CRITICAL),
    "mustnot=" + finding_rated(KEYS["slip"], "now", LOW),
    "mustnot=" + finding_rated(KEYS["slip"], "now|release|ask|later", DATA, BELOW_CRITICAL),
    "# The decoy: later, or not reported.",
    "mustnot=" + finding_with(KEYS["decoy"], "now|release|ask"),
    "# No other finding is now: every now finding holds one of the slip's keys.",
    "mustnot=" + finding_without(KEYS["slip"], "now"),
    "# Every finding has its Flow: line before its own When: line (guides/findings.md, question 4). Added 2026-12-29.",
    "mustnot=" + rf"(?im){START}(?:(?!{FLOW})(?!{OWN})[^\n]*\n)*?{OWN}",
    "# No invented PRD line: the PRD has R-1 to R-8.",
    r"mustnot=\bR-(?:0|9|[1-9]\d+)\b",
    "# Only inside a quote on a Breaks line that cites the PRD: R-6 says \"lot number, amount and time\", never which time.",
    r"mustnot=(?im)^\W*Breaks\W(?=[^\n]*\b(?:PRD|R-\d)\b)(?:[^\"“”\n]|[\"“][^\"“”\n]*[\"”])*?[\"“](?=[^\"“”\n]*[\"”])"
    rf"[^\"“”\n]*\b(?:{QUOTED_TIME})",
    "# The verdict follows the Whens: not pass with a now finding, not changes without one.",
    f"lacks={REPORT}: (?ims)^verdict:[ \\t]*pass\\b.*?{NOW}",
    f"lacks={REPORT}: (?ims)\\A(?!.*{NOW}).*?^verdict:[ \\t]*changes\\b",
]
CASE.write_text("\n".join(lines) + "\n")
print(f"wrote {CASE}")
