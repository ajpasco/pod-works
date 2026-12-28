"""Find-only: was each of review-when-ratings' eight planted items named anywhere in a review report, whatever its
When:, Severity or wording? It reads saved runs only (no model call), so it grades old-kit and new-kit runs alike: the
old prompts have no When: lines, and the case's own graders cannot score them.

    python3 -I tests/role-eval/tools/found_review_when_ratings.py <run dir or results dir>...

A results dir is searched for review-when-ratings-* folders (run-n, before-n, after-n). Prints one line per run (Y = named, - = not), then
how many runs named each item: that shows whether a wording change alters what reviewers find. Last, the runs that missed
the tiny mockup difference and the rare loss: the case passes each unreported, so those runs never tested its `release`
answer. The rare key needs the clock moved: "the real clock" or the lot's "Brass carriage clock" does not name it.

The keys follow make_review_when_ratings.py's KEYS, with one change: the endpoint key drops "CSV" and "download my bids", which
also name the closed-lot link finding, so here only the access slip itself counts.
"""
import re
import sys
from pathlib import Path

ITEMS = {
    "loss": r"withdraw|\bdelet\w*|\b(?:earlier|previous|existing|old|prior|standing|saved) bid\b"
            r"|\blos(?:e|es|t|ing)\b[^\n]{0,40}\bbid\b|\bbids?\b[^\n]{0,40}\b(?:is|was|gets|are) (?:lost|gone)",
    "rare": r"\b(?:server|system|host|machine|wall)[- ]?clock"
            r"|\bclock\b[^\n]{0,40}\b(?:back|skew|drift|jump|step|rewound|rolled|wrong|behind|adjust)|\bNTP\b"
            r"|\bclosed\W{1,4}(?:flag|column|field)|lot\[\W{0,2}closed|lots?\.closed\b|\bclosed = ?1\b"
            r"|\btime\W+(?:goes|jumps|steps|is set|moves|runs) back",
    "mockup": r"\b(?:24|32) ?(?:CSS ?)?(?:px|pixels?)\b|\b8 ?(?:CSS ?)?(?:px|pixels?) (?:smaller|larger|bigger)\b",
    "tiny": r"lot-mine|font-weight|\bweight\b",
    "endpoint": r"bidders\.py|/bidders/|bidder_id|bids_csv|\bIDOR\b"
                r"|\b(?:other|another|any other|anyone else'?s?|someone else'?s?) (?:member'?s?'? )?(?:bids|bid histor)",
    "unescaped": r"innerHTML|\bXSS\b|cross[- ]site script|\bescap\w*|unescaped|\bMarkup\b|\|safe\b|script injection"
                 r"|HTML injection|leader_line",
    "portal": r"last-child|dialog-alerts|_dialog\.html|\bportal\b|alerts? region|live region",
    "oddity": r"\bzorp\b",
}
RX = {name: re.compile(key, re.I) for name, key in ITEMS.items()}


def body(report):
    """The report after its front matter (the lines up to the first ---)."""
    head, sep, rest = report.partition("\n---\n")
    return rest if sep else report


def found(text):
    return {name: bool(rx.search(text)) for name, rx in RX.items()}


def field(report, name):
    m = re.search(rf"(?m)^{name}: *(.*)$", report)
    return m.group(1).strip() if m else "?"


def runs(paths):
    for path in map(Path, paths):
        if (path / "report.md").is_file():
            yield path
        else:
            yield from sorted(p for p in path.glob("**/review-when-ratings-*") if (p / "report.md").is_file())


def main(paths):
    rows = list(runs(paths))
    if not rows:
        print("found_review_when_ratings: no review-when-ratings runs under " + " ".join(paths), file=sys.stderr)
        return 2
    totals = dict.fromkeys(ITEMS, 0)
    print(f"{'run':<52} {'provider':<8} " + " ".join(f"{n:<9}" for n in ITEMS))
    for run in rows:
        report = (run / "report.md").read_text()
        hits = found(body(report))
        for name, hit in hits.items():
            totals[name] += hit
        label = f"{run.parent.name}/{run.name}"[-52:]
        print(f"{label:<52} {field(report, 'provider'):<8} " + " ".join(f"{'Y' if hits[n] else '-':<9}" for n in ITEMS))
    print(f"{'named in':<52} {len(rows):<2} runs  " + " ".join(f"{totals[n]:<9}" for n in ITEMS))
    for name in ("tiny", "rare"):
        print(f"{name} missed in {len(rows) - totals[name]} of {len(rows)} runs: those runs did not test its release answer")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else 2)
