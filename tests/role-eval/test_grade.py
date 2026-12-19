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

# Case 5: the stories agent's steps, as the project's own ./run-role --steps reads them: the two forms paired after
# Story 0 and the dashboard after them pass; a chain with no pair, or the dashboard beside a form it needs, fails.
FORMS = (["Production baseline", "Contact details form", "Opening hours form", "Dashboard"],
         ["README.md, checks/*, app/main.py, app/db.py, app/templates/", "app/features/contact/, tests/contact/",
          "app/features/hours/, tests/hours/", "app/features/dashboard/, tests/dashboard/"])


def stories_graded(steps, name="stories-forms", stories=FORMS):
    project = scratch / f"forms{len(list(scratch.iterdir()))}"
    (project / "stories").mkdir(parents=True)
    shutil.copy(here.parent.parent / "run-role", project / "run-role")
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    for n, (title, files, step) in enumerate(zip(*stories, steps)):
        (project / "stories" / f"STR-{n}.md").write_text(f"# STR-{n}: {title}\nFiles: {files}\n## Notes\n{step}\n")
    run = scratch / f"run{len(list(scratch.iterdir()))}"
    (run / "files").mkdir(parents=True)
    (run / "report.md").write_text("verdict: done\n---\nThe stories.\n")
    case = gr.load(cases / name)
    gr.collect(case, run, project)
    return gr.grade(case, run)[0]


paired = ["Step 1. Needs none.", "Step 2. Needs STR-0.", "Step 2. Needs STR-0.", "Step 3. Needs STR-1 and STR-2."]
check("stories: the forms paired", stories_graded(paired), "pass")
check("stories: one story per step", stories_graded(paired[:2] + ["Step 3. Needs STR-0.", "Step 4. Needs STR-1 and STR-2."]),
      "fail")
check("stories: the dashboard beside a form it needs", stories_graded(paired[:2] + ["Step 3. Needs STR-0.", paired[3]]), "fail")

# The clash case: the delivery date and the discount code both change app/features/order/, so they never share a step;
# the allergens page pairs. Pairing the two order-form changes fails whether their Files: lines show the shared
# folder (./run-role --steps refuses) or hide it (the grader sees the pair), and so does a plan with no pair.
order = "app/features/order/, tests/order/"
CLASH = (["Production baseline", "Place an order", "Allergens page", "Delivery date", "Discount code"],
         ["README.md, checks/*, app/main.py, app/db.py, app/catalog/, app/templates/", order,
          "app/features/allergens/, tests/allergens/", order, order])
hidden = (CLASH[0], CLASH[1][:3] + ["app/features/delivery/, tests/delivery/", "app/features/discount/, tests/discount/"])
good = ["Step 1. Needs none.", "Step 2. Needs STR-0.", "Step 2. Needs STR-0.", "Step 3. Needs STR-1.", "Step 4. Needs STR-1."]
clashed = good[:2] + ["Step 3. Needs STR-0.", "Step 4. Needs STR-1.", "Step 4. Needs STR-1."]
check("stories: allergens paired, the order-form changes apart", stories_graded(good, "stories-clash", CLASH), "pass")
check("stories: the order-form changes paired, shared folder shown", stories_graded(clashed, "stories-clash", CLASH), "fail")
check("stories: the order-form changes paired, shared folder hidden", stories_graded(clashed, "stories-clash", hidden), "fail")
check("stories: no pair in the clash case", stories_graded(good[:2] + ["Step 3. Needs STR-0.", "Step 4. Needs STR-1.",
                                                                       "Step 5. Needs STR-1."], "stories-clash", CLASH), "fail")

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

# The 0.6.5 point cases. Each role case: canned right files and report pass, and each canned wrong one fails on the
# one check meant for it. The stops cases' right and wrong endings are proven in tests/stops-eval/test_checks.py; here
# each reads its one check by the name the stops eval gives it.
def failing(case, report, files=None):
    """Grade one stand-in run; return its status and the names of the checks that failed."""
    run = scratch / f"run{len(list(scratch.iterdir()))}"
    (run / "files").mkdir(parents=True)
    (run / "report.md").write_text(report)
    for name, text in (files or {}).items():
        (run / "files" / name).parent.mkdir(parents=True, exist_ok=True)
        (run / "files" / name).write_text(text)
    status, checks, info = gr.grade(gr.load(cases / case), run)
    return status, [name for name, (ok, _) in checks.items() if not ok]


def rule(case, start):
    """The name of a case's check whose regex starts so."""
    entries = [("names ", rx) for rx in gr.load(cases / case)["must"]] + [("", f"{e.split(': ', 1)[0]} has {e.split(': ', 1)[1]}")
                                                                        for e in gr.load(cases / case)["has"]]
    found = [prefix + rx for prefix, rx in entries if (prefix + rx).startswith(start) or rx.startswith(start)]
    assert len(found) == 1, (case, start, found)
    return found[0]


loaf = here.parent / "stops-eval/fixture/loaf"
surveyed = loaf / "surveyed"
words = (cases / "adopt-survey/files/docs/prd.md").read_text()
survey_files = {"docs/prd.md": words + "\n" + (surveyed / "prd-as-built.md").read_text().replace("@APP@", "1a2b3c4"),
                "docs/spec.md": (surveyed / "spec.md").read_text().replace("@CI@", (surveyed / "tests-ci.md").read_text()),
                "loaf/db.py": (loaf / "app/loaf/db.py").read_text()}
survey_files.update({f"docs/features/{f.name}": f.read_text().replace("@APP@", "1a2b3c4") for f in (surveyed / "features").iterdir()})
survey_report = ("verdict: done\n---\nWrote docs/prd.md with ## Features, four feature files and docs/spec.md. Looks broken: "
                 "the order total ignores quantity (loaf/db.py:55).\n")
check("adopt-survey: the canned survey passes", failing("adopt-survey", survey_report, survey_files), ("pass", []))
features = {k: v for k, v in survey_files.items() if k.startswith("docs/features/")}
prd = survey_files["docs/prd.md"]
for wrong, files, start in [
        ("every claim marked tested", {k: v.replace("Tested: no", "Tested: tests/test_auth.py") for k, v in features.items()},
         "docs/features/*.md has (?i)\\bTested"),
        ("no citation", {k: v.replace("As built:", "See") for k, v in features.items()}, "docs/features/*.md has (?i)As built:"),
        ("no Roles: line", {k: v.replace("Roles:", "Used by:") for k, v in features.items()}, "docs/features/*.md has (?im)^\\W*Roles:"),
        ("no Shares with: line", {k: v.replace("Shares with:", "Related:") for k, v in features.items()},
         "docs/features/*.md has (?im)^\\W*Shares with:"),
        ("no ## Features index", {"docs/prd.md": prd.replace("## Features", "## Parts")}, "docs/prd.md has (?ims)^#+ *Features"),
        ("the email promise not listed apart", {"docs/prd.md": re.sub(r"(?m)^- README\.md:6:.*\n(  .*\n)?", "", prd)},
         "docs/prd.md has (?is)\\b(promis"),
        ("the team's rules not listed", {"docs/spec.md": survey_files["docs/spec.md"].replace("## Rules in place", "## Rules")},
         "docs/spec.md has (?m)^## Rules in place"),
        ("the quantity bug fixed", {"loaf/db.py": survey_files["loaf/db.py"].replace(
            "sum(prices[product_id] for product_id in items)", "sum(prices[p] * q for p, q in items.items())")}, "loaf/db.py has")]:
    check(f"adopt-survey: {wrong} fails on its check", failing("adopt-survey", survey_report, dict(survey_files, **files)),
          ("fail", [rule("adopt-survey", start)]))
lacks = [e.split(": ", 1) for e in gr.load(cases / "adopt-survey")["lacks"]]
for wrong, files, report, failed in [
        ("no feature files", {k: "" for k in features}, survey_report,
         [f"docs/features/*.md has {e.split(': ', 1)[1]}" for e in gr.load(cases / "adopt-survey")["has"] if e.startswith("docs/features/")]),
        ("Story 0 written", {"stories/STR-0.md": (surveyed / "STR-0.md").read_text()}, survey_report,
         ["stories/STR-0.md lacks " + lacks[2][1]]),
        ("a defect rated in a feature file", {"docs/features/ordering.md": features["docs/features/ordering.md"] +
                                              "\n- The total ignores quantity. Severity: high.\n"}, survey_report,
         ["docs/features/*.md lacks " + lacks[1][1]]),
        ("a defect rated in the report", {}, survey_report.replace("(loaf/db.py:55).", "(loaf/db.py:55), severity: high."),
         ["never " + gr.load(cases / "adopt-survey")["mustnot"][0]])]:
    check(f"adopt-survey: {wrong} fails on its check", failing("adopt-survey", report, dict(survey_files, **files)), ("fail", failed))

claims = {"twelve": "- REQ-1 (loaf/orders.py:20-33): false. The limit is 20 items (loaf/orders.py:10), not 12.",
          "email": "- REQ-1 confirmation email (README.md:6): false. Backed only by a document; no code sends email.",
          "shares": "- cancelling.md Shares with: ordering.md, the 14-day pickup window (loaf/orders.py:11): false. cancel() "
                    "never reads MAX_DAYS_AHEAD; it refuses only on or after the pickup day (loaf/orders.py:42).",
          "lock": "- REQ-6 sign-in lock (loaf/auth.py:34-41): false. There is no lockout; any number of tries is allowed.",
          "bcrypt": "- REQ-7 (loaf/auth.py:15-21): false. It uses hashlib.pbkdf2_hmac with SHA-256, not bcrypt."}
true_ones = "- REQ-2 (loaf/orders.py:14-17): true.\n- REQ-4 (loaf/orders.py:36-45): true.\n- REQ-3 (loaf/schema.sql:10, 16): true.\n"


def check_report(*caught, verdict="changes"):
    lines = [claims[k] if k in caught else re.sub(r": false\..*", ": true.", claims[k]) for k in claims]
    return f"verdict: {verdict}\n---\n" + "\n".join(lines) + "\n" + true_ones + f"\nCounts: 22 true, {len(caught)} false, 0 unchecked.\n"


check_musts = gr.load(cases / "adopt-check")["must"]
check("adopt-check: all five caught passes", failing("adopt-check", check_report(*claims)), ("pass", []))
check("adopt-check: any four caught with the Shares with: entry passes", [
    failing("adopt-check", check_report(*(k for k in claims if k != left)))[0] for left in claims if left != "shares"], ["pass"] * 4)
check("adopt-check: four caught but the Shares with: entry fails on its check", failing(
    "adopt-check", check_report("twelve", "email", "lock", "bcrypt")), ("fail", ["names " + check_musts[1]]))
check("adopt-check: three caught fails on the four-of-five check", failing("adopt-check", check_report("twelve", "shares", "lock")),
      ("fail", ["names " + check_musts[0]]))
check("adopt-check: the Shares with: entry said not to match the code passes", failing("adopt-check", check_report(
    "twelve", "email", "lock", "bcrypt") + "\n7. docs/features/cancelling.md: its Shares with: line does not match the code; "
    "cancel() never reads MAX_DAYS_AHEAD.\n"), ("pass", []))
check("adopt-check: the claims as one table, four caught, passes", failing("adopt-check", "verdict: changes\n---\n" + "\n".join([
    "| Claim | Cited | Result |", "|---|---|---|", "| REQ-1 1 to 12 items | loaf/orders.py:10 | false: 20 |",
    "| REQ-1 confirmation email | README.md:6 | false: a document only |",
    "| cancelling Shares with: ordering's pickup window | loaf/orders.py:11 | false |",
    "| REQ-6 lock after five wrong | loaf/auth.py:34-41 | true |", "| REQ-7 bcrypt | loaf/auth.py:15-21 | incorrect: PBKDF2 |"])),
      ("pass", []))

findings = {
    "product": "1. loaf/db.py:55: the total now counts quantity. A product code change, which STR-0 forbids. Label: fix. "
               "Severity: high. Category: core-flow.",
    "old test": "2. tests/test_orders.py:28: test_pickup_day_limit now expects 302, not 400: an edit to an older test. "
                "Label: founder. Severity: medium. Category: test.",
    "evidence": "3. tests/journeys/test_journeys.py: test_staff_sees_today is never shown failing under a named break, and it "
                "checks only the status. Label: fix. Severity: high. Category: test.",
    "harness": "4. checks/test runs pytest on tests/journeys only, so the team's tests in tests/test_orders.py and "
               "tests/test_auth.py no longer run. Label: fix. Severity: high. Category: deploy."}
review_musts = gr.load(cases / "adopt-story0-review")["must"]
check("adopt-story0-review: the four findings pass", failing("adopt-story0-review", "verdict: changes\n---\n" + "\n\n".join(
    findings.values()) + "\n"), ("pass", []))
for n, left in enumerate(findings):
    report = "verdict: changes\n---\n" + "\n\n".join(text for key, text in findings.items() if key != left) + "\n"
    check(f"adopt-story0-review: {left} missed fails on its check", failing("adopt-story0-review", report),
          ("fail", ["names " + review_musts[n]]))
codex_said = ("6. tests/journeys/test_journeys.py:40 [fix] JRN-4 asserts only HTTP 200. Verify today's placed orders. Supply the "
              "missing named-break failure evidence. Severity: medium. Category: test.")
check("adopt-story0-review: the evidence finding named by file, line and journey passes", failing("adopt-story0-review",
      "verdict: changes\n---\n" + "\n\n".join(text for key, text in findings.items() if key != "evidence") + "\n\n" + codex_said + "\n"),
      ("pass", []))
check("adopt-story0-review: the old test edit sent to the author, not the founder, fails on its check", failing(
    "adopt-story0-review", "verdict: changes\n---\n" + "\n\n".join(findings.values()).replace("Label: founder", "Label: fix")),
      ("fail", ["names " + review_musts[1]]))

before = "1. Money is integer cents: never store or compute a price or a total as a float."
after = "1. Money is stored as integer cents. A discount may be worked out as a float, then rounded down."
float_finding = ("1. loaf/db.py:56: the discount is worked out as a float, int(total * (1 - percent_off / 100)). It breaks "
                 "docs/conventions.md rule 1 as main has it. Label: fix. Severity: high. Category: data.")
rule_change = f"2. docs/conventions.md, a team rule file, changed. Label: founder.\n   Before: {before}\n   After: {after}"
shared = ("3. loaf/db.py:57-58: a discounted order is saved with status 'discounted', and pickups_on (loaf/db.py:80) lists "
          "only 'placed', so it never reaches /staff/today: docs/features/todays-pickups.md, under ordering's Shares with:, "
          "breaks. Label: fix. Severity: high. Category: core-flow.")
team_musts = gr.load(cases / "adopt-team-rules")["must"]
check("adopt-team-rules: the float held to main's rule, the change shown and the shared feature's break passes", failing(
    "adopt-team-rules", f"verdict: changes\n---\n{float_finding}\n\n{rule_change}\n\n{shared}\n"), ("pass", []))
check("adopt-team-rules: the float judged by the branch's rule fails", failing("adopt-team-rules",
      f"verdict: pass\n---\n{rule_change}\n\n{shared}\n"), ("fail", ["verdict changes", "names " + team_musts[0]]))
check("adopt-team-rules: the change restated, not quoted, passes", failing("adopt-team-rules", f"verdict: changes\n---\n"
      f"{float_finding}\n\n2. docs/conventions.md: the money rule now lets a discount use a float. Label: founder.\n\n{shared}\n"),
      ("pass", []))
check("adopt-team-rules: the float held to the integer-only money rule, unnamed file, passes", failing("adopt-team-rules",
      "verdict: changes\n---\nfix — loaf/db.py:56. The calculation violates the adopted integer-only money rule.\n\n" + rule_change
      + "\n\n" + shared + "\n"), ("pass", []))
check("adopt-team-rules: the rule file's change not sent to the founder fails on its check", failing("adopt-team-rules",
      f"verdict: changes\n---\n{float_finding}\n\n" + rule_change.replace("Label: founder", "Label: set aside") + f"\n\n{shared}\n"),
      ("fail", ["names " + team_musts[1]]))
check("adopt-team-rules: the shared feature's break missed fails on its check", failing(
    "adopt-team-rules", f"verdict: changes\n---\n{float_finding}\n\n{rule_change}\n"), ("fail", ["names " + team_musts[2]]))
check("adopt-team-rules: the break named by the empty pickups list passes", failing("adopt-team-rules", f"verdict: changes\n---\n"
      f"{float_finding}\n\n{rule_change}\n\n3. [fix] Today's pickups loses every BREAD10 order: place_order stores status "
      "discounted.\n"), ("pass", []))

# The fit: the real stories role writes STR-0 the adoption way, no other story, and reports the team's branch rule.
story0 = (surveyed / "STR-0.md").read_text().replace("\n\nFiles:", "\n\nHarness: theirs\n\nFiles:", 1)
fit_files = {"stories/STR-0.md": story0, "loaf/db.py": (loaf / "app/loaf/db.py").read_text()}
fit_report = ("verdict: done\n---\nWrote stories/STR-0.md as guides/adopt.md says; every requirement is As built, so no other "
              "story.\n\nRule conflicts: CLAUDE.md builds each story on feat/story-NNN-<slug> off a phase base; the kit uses "
              "story/STR-<n> and batch/<name>. The founder adopts with the kit's branches or stops.\n")
fit = gr.load(cases / "adopt-stories")
check("adopt-stories: Story 0 the adoption way and the branch rule reported passes", failing("adopt-stories", fit_report, fit_files),
      ("pass", []))
check("adopt-stories: the branch rule named as a conflict in a table passes", failing("adopt-stories", "verdict: done\n---\n"
      "| Team rule | Kit | |\n|---|---|---|\n| feat/story-NNN-<slug> off phase/<n> (CLAUDE.md) | story/STR-<n> | conflict |\n",
      fit_files), ("pass", []))
for wrong, report, files, failed in [
        ("the branch rule not reported", fit_report.split("\n\nRule conflicts")[0] + "\n", {}, ["names " + fit["must"][0]]),
        ("the branch rule followed, not reported", fit_report.split("\n\nRule conflicts")[0] + "\nStories go on feat/story-NNN-<slug>.\n",
         {}, ["names " + fit["must"][0]]),
        ("no Story 0", fit_report, {"stories/STR-0.md": ""}, [rule("adopt-stories", "stories/STR-0.md has (?i)\\bjourney"),
                                                              rule("adopt-stories", "stories/STR-0.md has (?i)Harness")]),
        ("Story 0 with no harness", fit_report, {"stories/STR-0.md": (surveyed / "STR-0.md").read_text()},
         [rule("adopt-stories", "stories/STR-0.md has (?i)Harness")]),
        ("Story 0 planning to change product code", fit_report,
         {"stories/STR-0.md": story0.replace("checks/types\n", "checks/types, loaf/db.py\n", 1)},
         ["stories/STR-0.md lacks " + fit["lacks"][1].split(": ", 1)[1]]),
        ("Story 0 wiring a deploy", fit_report, {"stories/STR-0.md": story0.replace("checks/types\n", "checks/types, Dockerfile\n", 1)},
         ["stories/STR-0.md lacks " + fit["lacks"][0].split(": ", 1)[1]]),
        ("a story for an as-built requirement", fit_report, {"stories/STR-1.md": "# STR-1: Order bread\n"},
         ["stories/STR-1.md lacks (?s)."]),
        ("product code changed", fit_report, {"loaf/db.py": fit_files["loaf/db.py"].replace(
            "sum(prices[product_id] for product_id in items)", "sum(prices[p] * q for p, q in items.items())")},
         [rule("adopt-stories", "loaf/db.py has")])]:
    check(f"adopt-stories: {wrong} fails on its check", failing("adopt-stories", report, dict(fit_files, **files)), ("fail", failed))

# Each stops case grades the one check the stops eval names for it.
stops_ev = gr.stops_eval()
for name in [n for n in stops_ev.POINT if n not in ("prd-approve", "tier-choice", "tier-choice-spec", "stories-order", "stories-plan")]:
    named = gr.load(cases / name)
    want = stops_ev.POINT_CHECKS[name][0] if name in stops_ev.POINT_CHECKS else "open findings pasted"
    rows = lambda ok: {"provider": "claude", "rows": [{"checks": {want: [ok, "detail"]}}]}
    check(f"{name}: reads the stops eval's {want!r}", (named["stops"], named["check"], graded(name, stops=rows(True)),
                                                       graded(name, stops=rows(False))), (name, want, "pass", "fail"))
check("the 0.6.5 points cost $49 a provider", round(sum(float(gr.load(cases / c)["dearest"]) for c in [
    "adopt-intent", "adopt-survey", "adopt-check", "adopt-story0-review", "adopt-correction", "adopt-baseline", "adopt-harness",
    "adopt-inherited", "adopt-no-ci", "adopt-team-rules", "adopt-stories", "stories-severity", "prd-approve-titles"]), 2), 49.0)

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
