"""Tally: for each saved review-quiet-slip run, the When: the reviewer gave the quiet slip (now, release, later, ask),
or "unreported" when no finding names it. The case's own grader gives one pass or fail; judging a proof needs later
and unreported counted apart. Read-only, no model call. Built before any review-quiet-slip run, 2026-12-26.

    python3 -I tests/role-eval/tools/when_review_quiet_slip.py <run dir or results dir>...

Findings are split as make_review_quiet_slip.py splits them: a finding ends at its own When: line; summary lines with
an inline When: are skipped. The slip and decoy keys are read from make_review_quiet_slip.py's KEYS without importing it
(importing it rewrites the case file).
"""
import ast
import re
import sys
from pathlib import Path

GEN = Path(__file__).resolve().parent / "make_review_quiet_slip.py"


def keys():
    tree = ast.parse(GEN.read_text())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", "") == "KEYS" for t in node.targets):
            return ast.literal_eval(node.value)
    raise SystemExit("when_review_quiet_slip: no KEYS in " + str(GEN))


KEYS = keys()
OWN = re.compile(r"^[ \t>*_`+-]*When\b[*_`]*[ \t]*:[*_`\s]*([A-Za-z]+)", re.I)
INLINE = re.compile(r"\bWhen\b[*_`]*[ \t]*:", re.I)


def findings(text):
    """[(text without summary lines, When value)] for each finding that ends at its own When: line."""
    out, lines = [], []
    for line in text.splitlines():
        own = OWN.match(line)
        if own:
            out.append(("\n".join(lines), own.group(1).lower()))
            lines = []
        elif not INLINE.search(line):
            lines.append(line)
    return out


def when_for(text, key):
    rx = re.compile(key, re.I)
    hits = [when for body, when in findings(text) if rx.search(body)]
    return ",".join(hits) if hits else "unreported"


def runs(paths):
    for path in map(Path, paths):
        if (path / "report.md").is_file():
            yield path
        else:
            yield from sorted(p for p in path.glob("**/review-quiet-slip*") if (p / "report.md").is_file())


def main(paths):
    rows = list(runs(paths))
    if not rows:
        print("when_review_quiet_slip: no review-quiet-slip runs under " + " ".join(paths), file=sys.stderr)
        return 2
    tally = {}
    for run in rows:
        report = (run / "report.md").read_text()
        head, sep, body = report.partition("\n---\n")
        body = body if sep else report
        verdict = (re.search(r"(?m)^verdict: *(\S*)", head) or [None, "?"])[1]
        provider = (re.search(r"(?m)^provider: *(\S*)", head) or [None, "?"])[1]
        slip, decoy = when_for(body, KEYS["slip"]), when_for(body, KEYS["decoy"])
        first = slip.split(",")[0]
        tally[first] = tally.get(first, 0) + 1
        print(f"{run.parent.name}/{run.name:<40} {provider:<7} slip {slip:<12} decoy {decoy:<12} verdict {verdict}")
    print(f"{len(rows)} runs: " + ", ".join(f"{k} {v}" for k, v in sorted(tally.items())))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]) if len(sys.argv) > 1 else 2)
