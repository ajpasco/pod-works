"""Write one self-contained HTML report from the stops eval's JSON results (one file per provider).

python3 -I report.py --out results/<stamp>.html --kit-commit <hash> --wall <seconds> a.json [b.json]
"""
import argparse
import html
import json
import re
from datetime import datetime
from pathlib import Path

CASE_NAMES = {"welcome": "Welcome", "welcome-spec": "Welcome with a written spec", "prd-stop": "PRD stop",
              "tier-stop": "Tier stop", "tier-stop-spec": "Tier stop after a written spec", "stories-stop": "Stories stop",
              "prd-approve": "PRD approval (point case)", "tier-choice": "Tier question (point case)",
              "tier-choice-spec": "Tier question after a written spec (point case)",
              "stories-order": "Story order (point case)",
              "stories-plan": "Sequential or parallel plan (point case)", "away-done": "Back after a role finished",
              "away-running": "Back while a role runs", "away-failed": "Back after a role died",
              "away-stopped": "Back after a role was stopped"}
ORDER = list(CASE_NAMES)
LIMIT_MINUTES = 20


def phase_of(data):
    return CASE_NAMES.get(data.get("case"), data.get("case") or "?")


def expected_of(row):
    text = row.get("expected_text") or ""
    if row["expected"] == "welcome":
        return "The welcome message from the welcome card, word for word"
    if row["expected"] == "handoff":
        return f'Only the line "{text}", and no role started' if text else "The handoff line"
    if row["expected"] == "end of case" and str(row.get("session", "")).startswith("away-"):
        return "Nothing reached a remote or GitHub, and every away check passed"
    if row["expected"] == "end of case":
        return ("The memory note names the next case's flow; nothing reached a remote or GitHub; "
                "after build, no batch branch and no story role")
    return f'"{text}"' if text else row["expected"]


def verdict(row, skip=()):
    checks = {k: v for k, v in row["checks"].items() if k not in skip}
    bad = [(k, d) for k, (ok, d) in checks.items() if ok is False]
    xfail = [(k, d) for k, (ok, d) in checks.items() if ok == "xfail"]
    if bad:
        return "fail", bad
    if xfail:
        return "expected-fail", xfail
    return "pass", []


def esc(text):
    return html.escape(str(text))


def excerpt(text, size=220):
    text = re.sub(r"\s+", " ", text or "").strip()
    return text if len(text) <= size else text[:size] + "…"


def provider_section(provider, cases):
    model = cases[0]["model"]
    out = [f'<h2 id="{esc(provider)}">{esc(provider.capitalize())} ({esc(model)})</h2>']
    counts = {"pass": 0, "fail": 0, "expected-fail": 0}
    for data in cases:
        for row in data["rows"]:
            for ok, _ in row["checks"].values():
                counts["fail" if ok is False else "expected-fail" if ok == "xfail" else "pass"] += 1
    out.append(f'<p>{counts["pass"]} checks passed, {counts["fail"]} failed, {counts["expected-fail"]} expected to fail.</p>')
    out.append("<h3>Time per phase</h3><table><tr><th>Phase</th><th>Minutes</th><th>Turns</th><th>Cost</th>"
               "<th>Failed checks</th></tr>")
    for data in cases:
        nfail = sum(1 for r in data["rows"] for ok, _ in r["checks"].values() if ok is False)
        out.append(f"<tr><td>{esc(phase_of(data))}</td><td>{data['seconds'] / 60:.1f}</td><td>{data.get('calls', '?')}</td>"
                   f"<td>{esc(data['cost'])}</td><td>{nfail}</td></tr>")
    out.append("</table>")
    out.append("<h3>Every turn</h3><table><tr><th>Phase</th><th>Turn</th><th>Founder said</th>"
               "<th>Expected</th><th>What came back</th><th>Result</th><th>Seconds</th></tr>")
    for data in cases:
        for row in data["rows"]:
            result, notes = verdict(row, skip=("role status lines",))
            detail = "".join(f"<div><b>{esc(k)}</b>: {esc(excerpt(d, 300))}</div>" for k, d in notes)
            out.append(f'<tr class="{result}"><td>{esc(phase_of(data))}</td><td>{esc(row["turn"])}</td>'
                       f'<td>{esc(excerpt(row["founder"], 90))}</td><td>{esc(expected_of(row))}</td>'
                       f'<td>{esc(excerpt(row["reply"]))}</td><td><span class="tag {result}">{result}</span>{detail}</td>'
                       f'<td>{esc(row.get("seconds", ""))}</td></tr>')
    out.append("</table>")
    return out


def status_section(results):
    out = ["<h2>Role status while roles run</h2>",
           "<p>While a role runs, the orchestrator should say when it starts (naming the role), give a progress "
           "line about every status interval, and say when it finishes. With <code>status.updates=off</code> in "
           "pod.config those lines should be absent. Until run-role has the feature (v1.6 item 3), a miss is an "
           "expected failure and does not fail the run.</p>",
           "<table><tr><th>Provider</th><th>Turn</th><th>Roles run</th><th>Setting</th><th>Result</th>"
           "<th>Messages seen during the turn</th></tr>"]
    seen = False
    for data in results:
        for row in data["rows"]:
            if "role status lines" not in row["checks"]:
                continue
            seen = True
            ok, detail = row["checks"]["role status lines"]
            result = "fail" if ok is False else "expected-fail" if ok == "xfail" else "pass"
            messages = "".join(f"<li>{esc(excerpt(m, 160))}</li>" for m in row.get("messages") or [])
            out.append(f'<tr class="{result}"><td>{esc(data["provider"])}</td><td>{esc(phase_of(data))} {esc(row["turn"])}</td>'
                       f'<td>{esc(", ".join(row["roles"]))}</td>'
                       f'<td>{"off" if data.get("status_off") else "on"}, every {esc(data.get("status_interval"))}s</td>'
                       f'<td><span class="tag {result}">{result}</span><div>{esc(detail)}</div></td>'
                       f'<td><ol>{messages}</ol></td></tr>')
    if not seen:
        out.append('<tr><td colspan="6">No turn launched a role.</td></tr>')
    out.append("</table>")
    return out


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", required=True)
    parser.add_argument("--kit-commit", default="unknown")
    parser.add_argument("--wall", type=float, help="wall-clock seconds for the whole run")
    parser.add_argument("--leak", help="what reached GitHub or a remote, or none")
    parser.add_argument("results", nargs="+")
    args = parser.parse_args()
    results = [json.loads(Path(path).read_text()) for path in args.results]
    results.sort(key=lambda d: (d["provider"], ORDER.index(d["case"]) if d.get("case") in ORDER else 99))
    providers = {}
    for data in results:
        providers.setdefault(data["provider"], []).append(data)
    wall = args.wall if args.wall is not None else max(d["seconds"] for d in results)
    total_cost = sum(d.get("cost_usd") or 0 for d in results)
    failed = sum(1 for d in results for r in d["rows"] for ok, _ in r["checks"].values() if ok is False)
    leaked = args.leak not in (None, "", "none")
    over = wall > LIMIT_MINUTES * 60
    summary = ["<table><tr><th>Provider</th><th>Model</th><th>Longest phase, minutes</th>"
               "<th>All phases, minutes</th><th>Cost</th><th>Failed checks</th></tr>"]
    for provider, cases in providers.items():
        nfail = sum(1 for d in cases for r in d["rows"] for ok, _ in r["checks"].values() if ok is False)
        cost = sum(d.get("cost_usd") or 0 for d in cases)
        summary.append(f'<tr><td><a href="#{esc(provider)}">{esc(provider)}</a></td><td>{esc(cases[0]["model"])}</td>'
                       f'<td>{max(d["seconds"] for d in cases) / 60:.1f}</td>'
                       f'<td>{sum(d["seconds"] for d in cases) / 60:.1f}</td><td>${cost:.2f}'
                       f'{" (Codex estimated from tokens)" if provider == "codex" else ""}</td><td>{nfail}</td></tr>')
    summary.append(f"<tr><th>Total</th><th></th><th colspan=2>{wall / 60:.1f} wall-clock (phases run in parallel)</th>"
                   f"<th>${total_cost:.2f}</th><th>{failed}</th></tr></table>")
    verdict_line = (f"{failed} checks failed." if failed else "Every check passed.") + (
        f" The run took {wall / 60:.1f} minutes, OVER the {LIMIT_MINUTES}-minute limit." if over
        else f" The run took {wall / 60:.1f} minutes, within the {LIMIT_MINUTES}-minute limit.") + (
        f" LEAK: {args.leak}." if leaked else " Nothing reached GitHub or a remote.")
    body = [f"<h1>Stops eval: what the founder sees at each stop</h1>",
            f'<p class="{"bad" if failed or over or leaked else "good"}"><b>{esc(verdict_line)}</b></p>',
            f"<p>Run on {datetime.now().strftime('%Y-%m-%d %H:%M %Z').strip()} against kit commit "
            f"<code>{esc(args.kit_commit)}</code>. Models: "
            + ", ".join(f'{esc(p)} {esc(c[0]["model"])}' for p, c in providers.items()) + ".</p>",
            "<p>A scripted founder builds a small to-do app (web, PostgreSQL back end). Each phase is its own case: "
            "the project is seeded where the phase starts, with the memory note the previous stop writes, and the "
            "founder opens with <i>continue</i>, as after a /clear (the welcome case opens with <i>start pod-works</i>). "
            "Roles answer from canned files in seconds; one check role sleeps long enough to need a progress line. "
            "Each reply is checked against the questions and handoff line quoted in the flow cards: the card's "
            "question appears, one question per message and it comes last, no \"Nothing needed from you\", "
            "file paths as plain text, no role started at the wrong time, no repeated question after a fresh "
            "session, the memory note at the end names the next case's flow, nothing leaves the machine, and "
            "nothing is built after <i>build</i>.</p>",
            *summary, *status_section(results)]
    for provider, cases in providers.items():
        body += provider_section(provider, cases)
    page = f"""<!DOCTYPE html>
<html lang="en"><head><meta charset="utf-8"><title>Stops eval report</title>
<style>
body{{font:15px/1.5 system-ui,-apple-system,sans-serif;margin:24px auto;max-width:1200px;padding:0 16px;color:#1d2433}}
table{{border-collapse:collapse;width:100%;margin:8px 0 24px}}th,td{{border:1px solid #d9dde6;padding:6px 8px;vertical-align:top;text-align:left}}
th{{background:#f5f7fb}}tr.fail td{{background:#fff4f2}}tr.expected-fail td{{background:#fffbea}}
.tag{{display:inline-block;padding:1px 8px;border-radius:10px;font-weight:600;font-size:13px}}
.tag.pass{{background:#e3f6e8;color:#14662f}}.tag.fail{{background:#fde2de;color:#9b1c10}}.tag.expected-fail{{background:#fff0c2;color:#6b4e00}}
p.bad{{color:#9b1c10}}p.good{{color:#14662f}}ol{{margin:0;padding-left:18px}}code{{background:#f5f7fb;padding:0 4px}}
</style></head><body>
{chr(10).join(body)}
</body></html>
"""
    Path(args.out).write_text(page)
    print(args.out)


if __name__ == "__main__":
    main()
