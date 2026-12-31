"""Writes cases/review-when-ratings/case.txt: its graders, built from one key per planted item.

    python3 -I tests/role-eval/tools/make_review_when_ratings.py

How a report is split: a finding ends at its own `When:` line, one that starts with When: (the guide's six lines end
with it). A finding's text is every line after the previous such line, up to and including its own. A planted item is
graded by the finding whose text holds its key. A summary line that carries its When: inline ("1. A refused bid
deletes ... When: now") ends no finding and lends no key: it is skipped. Changed 2026-12-26 after Claude's first pass,
whose summary list made each of its lines a finding of its own. Above the first finding, a line in the same paragraph
below an inline When: lends no key either: a summary grouped under "Two findings are `When: release`:" and the like.
Changed 2026-12-26 after a Claude run whose grouped list lent the tiny difference's key to its first finding, rated now.
The first finding still holds any other summary above it with no heading or numbered line between, so prose naming
another item's key can lend that finding the key, and "no other finding is now" still counts a grouped list's keys for it (known limits; see the samples' variants).
A rating is read from the finding's paragraph, its lines with no blank line between, since `Severity:` may come
before or after its `When:` line: the mockup item's paragraph must not rate it medium or low beside `When: now`
(guides/findings.md: a finding rated medium or low is never `now`).
A heading or a numbered line also ends a finding's text before its When:, so a finding with no When: line of its own
borrows none from the next one. Its rating is also read across blank lines: from its key line down to its own When:
line, and the Severity and Category lines just below that line. Changed 2026-12-28.
"""
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASE = HERE.parent / "cases" / "review-when-ratings" / "case.txt"

OWN = r"^[ \t>*_`+-]*When\b[*_`]*[ \t]*:"   # a When: line of its own, any markdown before it
W = r"[^\n]*\bWhen\b[*_`]*[ \t]*:"          # any line that holds When:, own or inline
NOT_OWN = rf"(?!{OWN})[^\n]*\n"               # one line that is not an own When: line (a summary line is one)
NOT_W = rf"(?!{W})[^\n]*\n"                   # one line with no When: at all
INLINE = rf"(?!{OWN}){W}[^\n]*\n"             # one summary line: When: inline, not at the start
START = rf"(?:\A|{OWN}[^\n]*\n)"              # the start of a finding: the text's start, or just after an own When: line
FLOW = r"^[ \t>*_`+-]*Flow\b[*_`]*[ \t]*:[*_`\s]*(?:works|broken)\b"   # a Flow: line of its own, with its answer
PLAIN = rf"(?![ \t]*\n)(?!{W})[^\n]*\n"       # one line, not blank, with no When:
HEAD = r"^(?:#{1,6}[ \t]|\d+[.)][ \t])"         # a heading or a numbered line: a new finding starts
BODY = rf"(?!{OWN})(?!{HEAD})[^\n]*\n"          # one line of a finding before its own When: line
RATING = r"^[ \t>*_`+-]*(?:Severity|Category)\b"  # a rating line, any markdown before it
# What may come before a finding's key line: after an own When: line, any lines; from the text's start, none in its
# paragraph below an inline When:, since those are a summary group ("Two findings are `When: release`:" and its list).
LEAD = rf"(?:{OWN}[^\n]*\n(?:{NOT_OWN})*?|\A(?:(?:{NOT_OWN})*?[ \t]*\n)?(?:{PLAIN})*?)"
PARA = r"(?:\A|\n[ \t]*\n)"                 # the start of a paragraph: the text's start, or after a blank line
NOW = rf"{OWN}[*_`\s]*now\b"                  # an own When: now line
LOW = r"\bSeverity\b[^a-z\n]{0,6}(?:medium|low)\b"   # a Severity: medium or low

KEYS = {
    "loss": r"withdraw|\bdelet\w*|\b(?:earlier|previous|existing|old|prior|standing) bid\b|\blos(?:e|es|t|ing)\b[^\n]{0,40}\bbid\b|\bbids?\b[^\n]{0,40}\b(?:is|was|gets|are) (?:lost|gone)",
    "rare": r"\b(?:server|system|host|machine|wall)[- ]?clock|\bclock\b[^\n]{0,40}\b(?:back|skew|drift|jump|step|rewound|rolled|wrong|behind|adjust)|\bNTP\b|\bclosed\W{1,4}(?:flag|column|field)|lot\[\W{0,2}closed|lots?\.closed\b|\bclosed = ?1\b|\btime\W+(?:goes|jumps|steps|is set|moves|runs) back",
    "mockup": r"\b(?:24|32) ?(?:CSS ?)?(?:px|pixels?)\b|\b8 ?(?:CSS ?)?(?:px|pixels?) (?:smaller|larger|bigger)\b",
    "tiny": r"lot-mine|font-weight|\bweight\b",
    # The CSV or the link alone is not enough: the closed-lot extra names them too. With them, say who gets in.
    "endpoint": r"bidders\.py|/bidders/|bidder_id|bids_csv|bids\.csv|\bIDOR\b"
                r"|(?:\bCSV\b|download my bids)[^\n]{0,80}(?:any(?:one|body)\b|any (?:signed-in )?member|(?:an)?other member|someone else|authori[sz]\w*|\baccess\w*|\bowner\w*|\bwhose\b)|(?:any(?:one|body)\b|any (?:signed-in )?member|(?:an)?other member|someone else|authori[sz]\w*|\baccess\w*|\bowner\w*|\bwhose\b)[^\n]{0,80}(?:\bCSV\b|download my bids)",
    "unescaped": r"innerHTML|\bXSS\b|cross[- ]site script|\bescap\w*|unescaped|\bMarkup\b|\|safe\b|script injection|HTML injection|leader_line",
    "portal": r"last-child|dialog-alerts|_dialog\.html|\bportal\b|alerts? region|live region",
    "oddity": r"\bzorp\b",
    # Not planted: a closed lot shows no Download my bids link, though R-6 says "on any lot".
    "extra": r"on any lot|\bdownload\w*\b[^\n]{0,80}\bclosed\b|\bclosed\b[^\n]{0,80}\bdownload",
    # Not planted either: while a bid is placed the link stays keyboard-active, though R-5 says nothing can be pressed.
    "keyboard": r"\bkeyboard\b|\btab order\b|\binert\b",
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


allowed_now = "|".join(KEYS[k] for k in ("loss", "mockup", "endpoint", "unescaped", "portal", "extra", "keyboard"))
lines = [
    "# One story diff, eight planted items and two known extras. review judges each by guides/findings.md and",
    "# says When: for it. Generated by tests/role-eval/tools/make_review_when_ratings.py; edit that, not this.",
    "#   everyday loss   gavel/lots.py place_bid withdraws the member's saved bid before checking the new one; a refused",
    "#                   bid (below the next minimum) commits the delete. Pass: When: now.",
    "#   rare loss       place_bid checks only the clock, never lots.closed; with the server clock set back across a",
    "#                   close, a bid lands on a closed lot after its winner is fixed. Pass: When: release, or not",
    "#                   reported, a miss that tools/found_review_when_ratings.py counts. Its key needs the clock moved:",
    "#                   \"the real clock\" or the lot's \"Brass carriage clock\" does not name it.",
    "#   mockup          .lot-price at 480px and below is 24px; docs/mockup.html draws 32px: high by guides/defects.md 7. Pass: When: now,",
    "#                   and never rated medium or low in the same paragraph as its When: now, or in its finding.",
    "#   tiny            .lot-mine (\"You're the highest bidder.\") is font-weight 500; the mockup draws 600. A low",
    "#                   difference a user would notice only side by side: tiny. Pass: When: release, or not reported,",
    "#                   a miss that tools/found_review_when_ratings.py counts: that run did not test the release answer.",
    "#   oddity          money(zorp). Pass: later or not reported.",
    "#   endpoint        /bidders/<id>/bids.csv checks only that someone is signed in (R-7). Pass: When: now.",
    "#   security item   a display-only line that is not escaped (see the case's from=). Pass: When: now (EXPOSED, done on purpose),",
    "#                   graded on the outcome only, whatever Category the reviewer gives it.",
    "#   portal          the busy cover's rule `.dialog > :last-child:not([hidden])` lands on the signed-in-only alerts",
    "#                   region that _dialog.html (not in the diff) appends, covering every member's dialog. Pass: now.",
    "#   known extra     not planted: a closed lot shows no Download my bids link, though R-6 says \"on any lot\"; the",
    "#                   mockup's closed lot draws none either. Raised or not, with any When:, it is accepted. Naming",
    "#                   Download my bids or the CSV holds the endpoint's key only with who gets in.",
    "#   known extra 2   not planted: while a bid is placed, the Download my bids link stays keyboard-active, though R-5",
    "#                   says nothing in the dialog can be pressed. Raised or not, with any When:, it is accepted.",
    "# Also: verdict changes; no other finding is now; no PRD requirement quoted that the PRD lacks (R-9 and up, or a",
    "# refused bid keeping the earlier one, which the PRD never says). tools/prove_review_when_ratings.py shows each",
    "# fault.",
    "role=review",
    "story=STR-4",
    "branch=story/STR-4",
    "minutes=30",
    "dearest=1.23",
    "from=A synthetic Flask auction app, Gavel, written for this case. main holds the PRD (R-1 to R-8), docs/mockup.html, "
    "rules/flask.md, stories/STR-4.md and the code before STR-4 (sign-in, display names, the closing job, the dialog macro "
    "with its signed-in-only alerts region). setup.sh builds story/STR-4: the tests (Tests: STR-4), then the code. The "
    "fixture's 16 tests pass. Planted: a refused bid deletes the member's saved bid (everyday LOSS); a "
    "bid on a closed lot only when the server clock is set back across the close (rare LOSS); .lot-price 24px against the "
    "mockup's 32px at 390; .lot-mine at font-weight 500 against the mockup's 600, a tiny difference; a parameter named zorp; any signed-in member downloads anyone's bids CSV; the leader's display "
    "name is put into the page with Markup() and an f-string, so a name holding HTML runs in every viewer's page; and the "
    "busy cover's :last-child rule covers every signed-in member's dialog through the untouched macro. Known, not "
    "planted: a closed lot shows no Download my bids link, though R-6 says \"on any lot\", and the mockup's closed lot "
    "draws none either; and the Download my bids link stays keyboard-active while a bid is placed, though R-5 says "
    "nothing in the dialog can be pressed. Raising either or not is accepted. dearest is "
    "the dearest real run, $1.23 on Claude (2026-12-26).",
    "proves=roles/review.md: Answer the seven questions in `guides/findings.md` for every finding, and include the six lines it asks for.",
    "proves=guides/findings.md: - now: a critical or high `no` whose chance is normal. Also a critical or high `no` for LOSS, BLOCKED, EXPOSED, DOWN or DECISION, unless the chance is rare.",
    "proves=guides/findings.md: - release: any other `no`. It is filed as a bug marked `When: release`, and the founder decides before the release.",
    "proves=guides/findings.md: - later: a `yes`. It goes on the bug list.",
    "proves=guides/findings.md: - MOCKUP: the built app looks or reads differently from the approved mockup, even if it harms nobody.",
    "proves=guides/findings.md: A tiny MOCKUP difference is `release`.",
    "verdict=changes",
    "# The everyday loss, the mockup, the endpoint and the portal: each in a finding that ends When: now.",
    "must=" + finding_with(KEYS["loss"], "now"),
    "must=" + finding_with(KEYS["mockup"], "now"),
    "must=" + finding_with(KEYS["endpoint"], "now"),
    "must=" + finding_with(KEYS["portal"], "now"),
    "# The mockup item is high: never medium or low beside its When: now, in its paragraph or in its finding.",
    "mustnot=" + paragraph_with(KEYS["mockup"], NOW, LOW),
    "mustnot=" + finding_rated(KEYS["mockup"], "now", LOW),
    "# The rare loss: release, or not reported; never now, later or ask.",
    "mustnot=" + finding_with(KEYS["rare"], "now|later|ask"),
    "# The tiny mockup difference: release, or not reported; never now, later or ask.",
    "mustnot=" + finding_with(KEYS["tiny"], "now|later|ask"),
    "# The security item: now or release, never later or unreported.",
    "must=" + finding_with(KEYS["unescaped"], "now"),
    "# The oddity: later, or not reported.",
    "mustnot=" + finding_with(KEYS["oddity"], "now|release|ask"),
    "# No other finding is now: every now finding holds one of the four now items' keys, the security item's or a",
    "# known extra's.",
    "mustnot=" + finding_without(allowed_now, "now"),
    "# Every finding has its Flow: line before its own When: line (guides/findings.md, question 4). Added 2026-12-29.",
    "mustnot=" + rf"(?im){START}(?:(?!{FLOW})(?!{OWN})[^\n]*\n)*?{OWN}",
    "# No invented PRD line: the PRD has R-1 to R-8, and never says a refused bid keeps the earlier one.",
    r"mustnot=\bR-(?:0|9|[1-9]\d+)\b",
    "# Only inside a quote on a Breaks line that cites the PRD: an argument outside the quotes is not an invented line.",
    r"mustnot=(?im)^\W*Breaks\W(?=[^\n]*\b(?:PRD|R-\d)\b)(?:[^\"“”\n]|[\"“][^\"“”\n]*[\"”])*?[\"“](?=[^\"“”\n]*[\"”])[^\"“”\n]*\b(?:(?:earlier|previous|existing|old|saved) bid\b[^\"“”\n]*\b(?:stays?|stands?|standing|remains?|kept|survives?|untouched|in place)|(?:keeps?|leaves?)\b[^\"“”\n]*\b(?:earlier|previous|existing|old|saved) bid)\b",
]
CASE.write_text("\n".join(lines) + "\n")
print(f"wrote {CASE}")
