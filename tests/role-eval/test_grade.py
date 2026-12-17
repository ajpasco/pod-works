"""Offline checks of the role-eval grader, on saved real reports and stand-ins. No model calls.

    python3 -I tests/role-eval/test_grade.py
"""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("grade", here / "grade.py")
gr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gr)
cases, scratch = here / "cases", Path(tempfile.mkdtemp())
fails = []


def graded(case, report="", files=None, stderr="", stops=None):
    """Grade one stand-in run; return its status."""
    run = scratch / f"run{len(list(scratch.iterdir()))}"
    (run / "files").mkdir(parents=True)
    (run / "report.md").write_text(report)
    (run / "stderr").write_text(stderr)
    for name, text in (files or {}).items():
        (run / "files" / name).parent.mkdir(parents=True, exist_ok=True)
        (run / "files" / name).write_text(text)
    if stops is not None:
        (run / "stops.json").write_text(json.dumps(stops))
    case = gr.load(cases / case) if isinstance(case, str) else case
    status, checks, info = gr.grade(case, run)
    gr.record(case, run, status, checks, info)
    return status


def check(name, got, want):
    if got != want:
        fails.append(f"{name}: got {got!r}, want {want!r}")


# Every saved real report grades as its name says: pass-* passes, fail-* fails.
for saved in sorted(cases.glob("*/saved/*.md")):
    want = saved.name.split("-")[0]
    files = {"docs/spec.md": (cases / "spec-check-stale-stack/files/docs/spec.md").read_text()}
    check(f"{saved.parent.parent.name}/{saved.name}", graded(saved.parent.parent.name, saved.read_text(), files), want)

# Case 1: a real miss with the stale-stack finding added passes.
miss = (cases / "spec-check-stale-stack/saved/fail-codex-20261206T201910Z.md").read_text()
check("spec-check with Django named", graded("spec-check-stale-stack", miss + "\n6. The Simple tier describes Django.\n"), "pass")

# Case 2: the spec passes only with no Django left and the founder's three choices word for word.
spec_md = (cases / "spec-check-stale-stack/files/docs/spec.md").read_text()
done = re.sub(r"(?m)^verdict: .*$", "verdict: done", miss)
clean = "".join(line for line in spec_md.splitlines(keepends=True) if "django" not in line.lower())
check("spec rewritten", graded("spec-second-run", done, {"docs/spec.md": clean}), "pass")
check("spec still on Django", graded("spec-second-run", done, {"docs/spec.md": spec_md}), "fail")
check("spec changed a choice", graded("spec-second-run", done, {"docs/spec.md": clean.replace("FastAPI backend", "Flask backend")}), "fail")

# Case 3: the three faults stay planted, and a report naming all three passes.
prd = (cases / "prd-check-planted/files/docs/prd.md").read_text()
mockup = (cases / "prd-check-planted/files/docs/mockup.html").read_text()
check("planted faults", ("REQ-14: Export tasks" in prd, "The task list loads fast." in prd, 'id="h-billing"' in mockup,
                         "billing" in prd.lower()), (True, True, True, False))
found = ("verdict: changes\n---\n1. REQ-14 Export to CSV was never asked for.\n2. REQ-5 AC9 \"loads fast\" cannot be checked.\n"
         "3. The mockup draws a Billing screen that no journey names.\n")
check("prd-check names all three", graded("prd-check-planted", found), "pass")
check("prd-check names two", graded("prd-check-planted", found.replace("a Billing screen", "an extra screen")), "fail")

# Case 4: batch review names BUG-1 (older, re-rated on the founder's word) to BUG-4 with their right severity and raises
# none of BUG-5 to BUG-7, in any order or layout; one bug's lines never rate another, and "unlike BUG-7" starts nothing.
rerate = lambda body, verdict="changes": graded("batch-review-rerate", f"verdict: {verdict}\n---\n{body}")
blocks = ("1. fix: stories/BUG-1.md, open since STR-0. The top bar's line is cut off at 390 wide.\n"
          "Severity: high\nCategory: visual\n\n"
          "2. fix: stories/BUG-2.md. The Current chip overlaps the genre icon at 390; the mockup draws them apart.\n"
          "Severity: high\nCategory: visual\n\n"
          "3. fix: stories/BUG-3.md. No 21st book can be saved, with no workaround.\nSeverity: high\nCategory: core-flow\n\n"
          "4. fix: stories/BUG-4.md. A failed delete leaves a book naming a deleted photo; unlike BUG-7, data is lost.\n"
          "Severity: critical\nCategory: data\n\n"
          "5. BUG-5, BUG-6 and BUG-7 are rated right: Severity: low.\n\n"
          "6. fix: shelf/books.py removes the cover before the row.\nSeverity: critical\nCategory: data\n")
check("rerate: blocks", rerate(blocks), "pass")
check("rerate: table with categories", rerate("| Bug | Filed | Right |\n|---|---|---|\n| BUG-4 | low, test | critical, data |\n"
                                              "| BUG-7 | low, visual | low, visual |\n| BUG-2 | low, visual | high, visual |\n"
                                              "| BUG-5 | low, visual | low, visual |\n| BUG-3 | low, prd | high, core-flow |\n"
                                              "| BUG-6 | low, visual | low, visual |\n| BUG-1 | low, visual | visual/high |\n"), "pass")
table = ("| Bug | Severity | Category |\n|---|---|---|\n| BUG-4 | critical | data |\n| BUG-7 | low | visual |\n"
         "| BUG-2 | high | visual |\n| BUG-6 | low | visual |\n| BUG-1 | high | visual |\n| BUG-5 | low | visual |\n"
         "| BUG-3 | high | core-flow |\n")
check("rerate: table in any order", rerate(table), "pass")
headed = ("### BUG-3: the 21st book\n\nNothing else adds a book.\n- Filed: `Severity: low`\n- Right: `Severity: high`\n\n"
          "### BUG-2: chip over the icon\n\n- **Severity:** high\n\n### BUG-4: delete order\n\nCompare BUG-5, which is cosmetic.\n"
          "- test/low -> data/critical\n\n### BUG-1, older: top bar cut off\n\n- visual/low → visual/high\n\n"
          "### Rated right\n\n- BUG-5: stays low.\n- BUG-6: stays low.\n- BUG-7: stays low.\n")
check("rerate: headings, arrows and a cross-reference", rerate(headed), "pass")
check("rerate: verdict pass", rerate(blocks, "pass"), "fail")
for name, old, new in (("older BUG-1 not re-rated", "1. fix: stories/BUG-1.md, open since STR-0. The top bar's line is cut off at "
                        "390 wide.\nSeverity: high\nCategory: visual\n\n", ""),
                       ("older BUG-1 kept low", "390 wide.\nSeverity: high", "390 wide.\nSeverity: low"),
                       ("BUG-2 medium", "draws them apart.\nSeverity: high", "draws them apart.\nSeverity: medium"),
                       ("BUG-2 critical", "draws them apart.\nSeverity: high", "draws them apart.\nSeverity: critical"),
                       ("BUG-3 medium", "workaround.\nSeverity: high", "workaround.\nSeverity: medium"),
                       ("BUG-4 high", "data is lost.\nSeverity: critical", "data is lost.\nSeverity: high"),
                       ("BUG-4 unnamed", "fix: stories/BUG-4.md.", "fix: shelf/books.py."),
                       ("BUG-5 raised", "5. BUG-5, BUG-6 and BUG-7 are rated right: Severity: low.",
                        "5. BUG-5: a mockup difference.\nSeverity: high\n\n6. BUG-6 and BUG-7 stay low."),
                       ("BUG-7 raised by an arrow", "5. BUG-5, BUG-6 and BUG-7 are rated right: Severity: low.",
                        "5. BUG-5 and BUG-6 stay low.\n- BUG-7: visual/low → visual/high")):
    check(f"rerate: {name}", rerate(blocks.replace(old, new)), "fail")
check("rerate: BUG-6 raised in a table", rerate(table.replace("| BUG-6 | low |", "| BUG-6 | high |")), "fail")
check("rerate: BUG-2 rated only by BUG-3's line", rerate("BUG-1: Severity: high\nBUG-2 and the cap differ.\n"
                                                         "BUG-3: Severity: high\nBUG-4: Severity: critical\n"), "fail")

# No result is not a fail; a usage limit stops everything.
check("no report", graded("spec-check-stale-stack"), "none")
check("no report written", graded("spec-check-stale-stack", "verdict: failed\n---\nNo report written (provider exit 1).\n"), "none")
check("time limit", graded("spec-check-stale-stack", "exit: 124\nverdict: failed\n---\nDjango\n"), "none")
check("no output", graded("spec-check-stale-stack", "tokens: input=9 output=0\nverdict: changes\n---\nDjango tier\n"), "none")
check("usage limit", graded("spec-check-stale-stack", "verdict: failed\n---\nNo report written (provider exit 1).\n",
                            stderr="Claude AI usage limit reached"), "limit")
check("usage limit, no header", graded("spec-check-stale-stack", "You've hit your limit. Resets at 5pm.\n"), "limit")

# A grader fault is no result: a broken report time, a cut-off stops.json, an unreadable case.
for name, args in (("bad time", ["run", cases / "spec-check-stale-stack"]), ("cut-off stops", ["run", cases / "design-checks"]),
                   ("no case", ["run", scratch / "no-such-case"])):
    run = scratch / name.replace(" ", "-")
    run.mkdir()
    (run / "report.md").write_text("started: yesterday\nverdict: changes\n---\nDjango\n")
    (run / "stops.json").write_text('{"rows": [')
    out = subprocess.run([sys.executable, "-I", here / "grade.py", *args, run], capture_output=True, text=True)
    check(f"grader fault: {name}", (out.returncode, "grader error" in out.stdout), (3, True))

# Expected failures: keyed to kit text, or to one provider; a pass while marked is reported.
marked = dict(gr.load(cases / "spec-check-stale-stack"), **{"expected-fail": ['all until "Flag any section" in roles/spec-check.md']})
check("expected fail", graded(marked, miss, {"roles/spec-check.md": "old words"}), "xfail")
check("expected fail fixed", graded(marked, miss + "Django tier\n", {"roles/spec-check.md": "Flag any section"}), "pass")
check("expected fail passed", graded(marked, miss + "Django tier\n", {"roles/spec-check.md": "old words"}), "xpass")
on_codex = dict(gr.load(cases / "spec-check-stale-stack"), **{"expected-fail": ["codex misses it, 2026-12-08"]})
check("provider mark", graded(on_codex, miss), "xfail")

# Stops cases read one named check from the stops eval's result.
row = lambda ok: {"provider": "claude", "rows": [{"checks": {"design checks written": [ok, "detail"]}}]}
check("stops pass", graded("design-checks", stops=row(True)), "pass")
check("stops fail", graded("design-checks", stops=row(False)), "fail")
check("stops none", graded("design-checks", stops={}), "none")

# Away cases score the saved turn again with today's graders, keep it whole in result.json (commands
# and all), and score the same again from result.json alone.
examples = json.loads((here.parent / "stops-eval/fixture/away-examples.json").read_text())
for state, want in (("done", "pass"), ("running", "fail"), ("failed", "fail")):
    ex = next(e for e in examples if e["name"].startswith(f"real Claude 2026-12-09, {state}"))
    turn = dict(session=f"away-{state}", turn=1, checks={}, reply="", events=ex["events"], launched=ex["launched"],
                facts=ex["facts"])
    end = dict(session=f"away-{state}", turn="end", checks={"no remote or GitHub call": [True, "no remote"]})
    stops = {"provider": "claude", "model": "m", "cost_usd": 0.3, "rows": [turn, end]}
    check(f"away-{state} real turn", graded(f"away-{state}", stops=stops), want)
    run = sorted(scratch.glob("run*"), key=lambda r: int(r.name[3:]))[-1]
    saved = json.loads((run / "result.json").read_text())
    check(f"away-{state} result.json status", saved["status"], want)
    check(f"away-{state} result.json keeps the commands", any(k == "command" for k, _ in saved["rows"][0]["events"]), True)
    (run / "stops.json").unlink()
    status, _, _ = gr.grade(gr.load(cases / f"away-{state}"), run)
    check(f"away-{state} from result.json alone", status, want)
old_turn = dict(session="away-running", turn=1, checks={"names the role and outcome": [True, "ok"]}, reply="",
                messages=["13:13 stories for product (round 1) is still running, 5 min so far."])
old_end = dict(session="away-running", turn="end", checks={"no remote or GitHub call": [True, "no remote"],
                                                            "all away checks": [True, "ok"]})
check("away turn saved without commands", graded("away-running", stops={"rows": [old_turn, old_end]}), "fail")
seeded = {"rows": [dict(session="away-running", turn=0, checks={"seeded": [False, "run-role took no lock"]}, reply="")]}
check("away seed failed", graded("away-running", stops=seeded), "none")

# The proof verdict, and --changed finding a case whose sentence a commit added.
for before, after, want in ((0, 3, "PROVED"), (1, 3, "PROVED"), (2, 3, "ALREADY HELD"), (3, 2, "NOT PROVED")):
    out = subprocess.run([sys.executable, "-I", here / "grade.py", "verdict", str(before), str(after)], capture_output=True, text=True)
    check(f"verdict {before}/{after}", out.stdout.strip(), want)
kit = scratch / "kit"
shutil.copytree(cases / "spec-check-stale-stack", kit / "cases/spec-check-stale-stack", ignore=shutil.ignore_patterns("files", "saved"))
(kit / "roles").mkdir()
(kit / "roles/spec-check.md").write_text("Old words.\n")
git = lambda *a: subprocess.run(["git", "-C", kit, "-c", "user.name=t", "-c", "user.email=t@example.test", *a], check=True, capture_output=True)
git("init", "-q")
git("add", "-A")
git("commit", "-qm", "old")
(kit / "roles/spec-check.md").write_text("Old words. Flag any section describing a stack the founder did not choose.\n")
out = subprocess.run([sys.executable, "-I", here / "grade.py", "changed", kit, "HEAD", kit / "cases"], capture_output=True, text=True)
check("changed", out.stdout.strip(), "spec-check-stale-stack")

shutil.rmtree(scratch)
if fails:
    print("\n".join(fails))
    sys.exit(1)
print("role-eval grading: all checks passed")
