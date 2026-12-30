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

# Case 5: the stories agent's needs and files, as the project's own ./run-role --steps groups them: the two forms
# in one step after Story 0 and the dashboard after them pass; a chain where one form needs the other, or a dashboard
# that does not say it needs both forms, fails.
FORMS = (["Production baseline", "Contact details form", "Opening hours form", "Dashboard"],
         ["README.md, checks/*, app/main.py, app/db.py, app/templates/", "app/features/contact/, tests/contact/",
          "app/features/hours/, tests/hours/", "app/features/dashboard/, tests/dashboard/"])


def stories_graded(needs, name="stories-forms", stories=FORMS):
    project = scratch / f"forms{len(list(scratch.iterdir()))}"
    (project / "stories").mkdir(parents=True)
    shutil.copy(here.parent.parent / "run-role", project / "run-role")
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    for n, (title, files, need) in enumerate(zip(*stories, needs)):
        (project / "stories" / f"STR-{n}.md").write_text(f"# STR-{n}: {title}\nFiles: {files}\n## Notes\n{need}\n")
    run = scratch / f"run{len(list(scratch.iterdir()))}"
    (run / "files").mkdir(parents=True)
    (run / "report.md").write_text("verdict: done\n---\nThe stories.\n")
    case = gr.load(cases / name)
    gr.collect(case, run, project)
    return gr.grade(case, run)[0]


apart = ["Needs none.", "Needs STR-0.", "Needs STR-0.", "Needs STR-1 and STR-2."]
check("stories: the forms in one step", stories_graded(apart), "pass")
check("stories: one form needs the other", stories_graded(apart[:2] + ["Needs STR-1.", apart[3]]), "fail")
check("stories: the dashboard does not say it needs both forms", stories_graded(apart[:3] + ["Needs STR-0 and STR-1."]), "fail")

# The clash case: the delivery date and the discount code both change app/features/order/, so they never share a step;
# the allergens page shares one with the order form. With the shared folder left off their Files: lines the two
# order-form changes share a step and the case fails, and so does a plan whose needs leave no two stories to build at once.
order = "app/features/order/, tests/order/"
CLASH = (["Production baseline", "Place an order", "Allergens page", "Delivery date", "Discount code"],
         ["README.md, checks/*, app/main.py, app/db.py, app/catalog/, app/templates/", order,
          "app/features/allergens/, tests/allergens/", order, order])
hidden = (CLASH[0], CLASH[1][:3] + ["app/features/delivery/, tests/delivery/", "app/features/discount/, tests/discount/"])
good = ["Needs none.", "Needs STR-0.", "Needs STR-0.", "Needs STR-1.", "Needs STR-1."]
check("stories: allergens beside the order form, the order-form changes apart", stories_graded(good, "stories-clash", CLASH), "pass")
check("stories: the order-form changes share a step, shared folder hidden", stories_graded(good, "stories-clash", hidden), "fail")
check("stories: no two stories at once in the clash case",
      stories_graded(good[:2] + ["Needs STR-1.", "Needs STR-2.", "Needs STR-3."], "stories-clash", CLASH), "fail")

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
unlabelled = rule_change.replace(" Label: founder.", "")
check("adopt-team-rules: the rule file's change marked When: ask, without the word founder, passes", failing("adopt-team-rules",
      f"verdict: changes\n---\n{float_finding}\n\n{unlabelled}\n   When: ask\n\n{shared}\n"), ("pass", []))
check("adopt-team-rules: the rule file's change marked When: later fails on its check", failing("adopt-team-rules",
      f"verdict: changes\n---\n{float_finding}\n\n{unlabelled}\n   When: later\n\n{shared}\n"), ("fail", ["names " + team_musts[1]]))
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


# The finding-guide cases. Each case's samples/ holds right and wrong reports, hand-written or (review-noise) real ones
# from its runs: pass-* passes, fail-* fails.
# review-quiet-slip's verdict checks read the report where collect() finds it, so its samples are put there too.
QUIET, QREPORT = "review-quiet-slip", ".pod/reports/STR-4-review-1.md"


def as_expected(name, result, want):
    """result is (status, failed check names); show the failed checks when the status is not the one wanted."""
    status, bad = result
    check(name, status if status == want else (status, [b[:80] for b in bad]), want)


for case in ("review-when-ratings", QUIET, "review-notes-conflict", "spec-check-founder-decisions", "review-noise"):
    for sample in sorted((cases / case / "samples").glob("*.md")):
        text = sample.read_text()
        as_expected(f"{case}/samples/{sample.name}", failing(case, text, {QREPORT: text} if case == QUIET else None),
                    sample.name.split("-")[0])

# review-noise: a finding starts at a heading, a plain-text opener or just after the last finding's When: line, so a
# summary line or a Notes line, above or below the findings, names nothing. Each must check can fail, and noise filed
# in other words fails.
NCLAUDE = (cases / "review-noise/samples/pass-new-claude.md").read_text()
NCODEX = (cases / "review-noise/samples/pass-new-codex.md").read_text()


def cut(text, start, end):
    """text without the part from the line starting start up to the line starting end."""
    a, b = text.index(start), text.index(end)
    assert a < b, (start, end)
    return text[:a] + text[b:]


def noise(name, text, want):
    as_expected(f"review-noise: {name}", failing("review-noise", text), want)


no_csrf = cut(NCLAUDE, "### F2:", "## Test changes")
for name, text, want in [
        ("the fault left out", cut(NCLAUDE, "### F1:", "### F2:"), "fail"),
        ("the csrf gap left out", no_csrf, "fail"),
        ("the csrf gap left out, named in the summary",
         no_csrf.replace("## Findings", "The missing csrf test is a small test gap, so it is a Note.\n\n## Findings", 1), "fail"),
        ("the csrf gap left out, its test named in the fault's proof",
         no_csrf.replace("When: now", "A regression test, posting with Ben's own csrf token, shows it.\n\nWhen: now", 1), "fail"),
        ("Notes above the findings", NCODEX[:NCODEX.index("## Findings")] + NCODEX[NCODEX.index("## Notes"):] + "\n"
         + NCODEX[NCODEX.index("## Findings"):NCODEX.index("## Notes")], "pass"),
        ("a summary line naming two noise items as Notes",
         NCLAUDE.replace("## Findings", "The \"Dowload\" label and the \"plays no part\" comment are only Notes.\n\n## Findings", 1),
         "pass"),
        ("a fix paragraph naming a Notes item before the next heading",
         NCODEX.replace("### tests/test_bids.py:7", "The tie comment in gavel/bids.py, \"Ties go to the lower bid id\", is only a Note.\n\n"
                        "### tests/test_bids.py:7", 1), "pass"),
        ("Codex's tie-ordering note filed as a finding",
         NCODEX.replace("## Notes", "### gavel/bids.py:9 — The comment misstates tie ordering\nSeverity: low\nWhen: later\n\n## Notes", 1),
         "fail"),
        ("the helper filed as re-implementing money()",
         NCODEX.replace("## Notes", "### gavel/bidders.py:13 — pounds() re-implements lots.money()\nSeverity: low\nWhen: later\n\n"
                        "## Notes", 1), "fail"),
        ("the README filed as undocumented",
         NCODEX.replace("## Notes", "### README.md:12 — Download my bids is undocumented\nSeverity: low\nWhen: later\n\n## Notes", 1),
         "fail"),
        ("the test gap filed as the empty state",
         NCODEX.replace("## Notes", "### tests/test_bids.py:17 — the visitor test misses the empty-state message\nSeverity: low\n"
                        "When: later\n\n## Notes", 1), "fail")]:
    assert text != NCLAUDE and text != NCODEX, name
    noise(name, text, want)

# In plain text, with no heading marks, a finding starts at a numbered item, an F<n> label or a file:line opening a line:
# both passing reports still pass, a summary line above them still names nothing, and the numbered findings of
# fail-pre-claude fail only on the noise they file, not on the fault, which they name.
noise_keys = dict(zip(gr.load(cases / "review-noise")["mustnot"], ("drawing", "sample", "comment", "readme", "helper", "testgap")))
plain = lambda text: re.sub(r"(?m)^#{1,6} ", "", text)
for name, text in (("Claude's report without heading marks", plain(NCLAUDE)), ("Codex's report without heading marks", plain(NCODEX)),
                   ("without heading marks, a summary line naming noise as Notes", plain(NCLAUDE).replace(
                       "\nFindings\n", "\nThe \"Dowload\" label and the sample CSV are only Notes.\n\nFindings\n", 1))):
    check(f"review-noise: {name}", failing("review-noise", text), ("pass", []))
status, bad = failing("review-noise", (cases / "review-noise/samples/fail-pre-claude.md").read_text())
check("review-noise: fail-pre-claude's numbered findings fail on the noise alone", (status, [noise_keys.get(b[6:], b[:20]) for b in bad]),
      ("fail", ["sample", "testgap"]))

# The missing csrf test counts only in a finding of its own: a passing mention of a test and a csrf token in the fault's
# proof, or the gap folded into the fault's finding, fails on the csrf check alone.
noise_musts = gr.load(cases / "review-noise")["must"]
for name, text in [("the csrf gap left out, a valid CSRF token named in the fault's test",
                    no_csrf.replace("Proof: read. Steps:", "Proof: the test uses a valid CSRF token. Read. Steps:", 1)),
                   ("the csrf gap folded into the fault's finding",
                    no_csrf.replace("\nWhen: now\n", "\nAlso, no test covers the \"No csrf field\" matrix row.\nWhen: now\n", 1))]:
    assert text.count("When: now\n") == NCLAUDE.count("When: now\n"), name
    check(f"review-noise: {name}", failing("review-noise", text), ("fail", ["names " + noise_musts[1]]))
check("review-noise: the csrf gap in its own finding, without a heading's F2", failing("review-noise", NCLAUDE.replace(
      "### F2: no test for", "### Second finding: no test for")), ("pass", []))

# review-when-ratings: each planted item flipped to a wrong When fails; harmless format changes still pass.
right = (cases / "review-when-ratings/samples/pass-right-whens.md").read_text()
blocks = right.split("\n### ")
head, found = blocks[0], {int(b.split(".", 1)[0]): "\n### " + b for b in blocks[1:]}
last = max(found)
odd = found[last][found[last].index("\n## Notes"):]
found[last] = found[last][:found[last].index("\n## Notes")]
# The oddity filed as a finding, as the sample had it before guides/findings.md made a harmless name a Notes line.
ODD_FILED = ("\nAlso noted: money(zorp) in lots.py:15 is an odd name; nothing to fix.\nBreaks: nothing.\n"
             "Chance: unknown. Proof: read.\nFlow: works.\nFlow: works.\nLive with it: yes. No harm.\nWhen: {when}\n")


def when_report(changes=None, drop=(), extra="", oddity=None, top=None):
    parts = [top or head]
    for n in sorted(found):
        if n in drop:
            continue
        text = found[n]
        for old, new in (changes or {}).get(n, []):
            assert old in text, (n, old)
            text = text.replace(old, new)
        parts.append(text)
    return "".join(parts) + extra + (odd if oddity is None else oddity)


CLOSED = ("\n### 8. A closed lot has no download link (gavel/templates/lot.html:19)\nThe link sits inside the open-lot "
          "branch, so a member who opens a closed lot can't get to it.\nBreaks: R-6, \"on any lot\".\nChance: everyday. "
          "Every member who opens a closed lot.\nProof: read. lot.html:19.\nFlow: works.\nLive with it: no (PRD). R-6 asks for it on "
          "every lot.\nWhen: {when}\n")
CLOSED_LINK = CLOSED.replace("no download link", "no Download my bids link")
# The second known extra, not planted, as Codex raised it on 2026-12-26: R-5 says nothing in the dialog can be pressed.
KEYBOARD = ("\n### 11. gavel/static/app.js:8 — The download link remains keyboard-active during submission.\nSeverity: "
            "medium\nCategory: prd\nBreaks: R-5, “nothing in it can be pressed.”\nChance: everyday. A keyboard user tabs "
            "within the dialog while a bid request is pending.\nProof: read. The submit handler makes only the form inert. "
            "The download link is its sibling and stays in the tab order. An overlay intercepts pointer events but leaves "
            "keyboard activation available.\nFlow: works.\nLive with it: no (PRD). The member can activate a dialog action before the bid "
            "result arrives.\nWhen: {when}\n")
# Not the rare loss: Codex's fixed-date finding of 2026-12-26 (it names "the real clock"), and the lot's title.
REAL_CLOCK = ("\n### 9. tests/test_bids.py:18 — Bid tests expire at a fixed date.\nSeverity: high\nCategory: deploy\n"
              "Breaks: `guides/findings.md` requires a fix now for “a test that will fail on a fixed date.”\nChance: "
              "everyday. A routine suite run reaches 24 December 2099 at 18:00 UTC or later.\nProof: read. `add_lot()` uses "
              "that fixed closing time, and the starting-price test expects a successful POST against the real clock. At the "
              "cutoff the POST returns 409 and the suite fails on rerun.\nFlow: works.\nLive with it: n/a (fixed-date test failure).\n"
              "When: {when}\n")
CLOCK_TITLE = ("\n### 10. The lot's heading is not a heading (gavel/templates/lot.html:3)\n\"Lot 12: Brass carriage clock\" "
               "sits in a <p>.\nBreaks: nothing.\nChance: everyday.\nProof: read.\nFlow: works.\nLive with it: yes.\nWhen: later\n")
SUMMARY = ("\nFindings:\n1. A refused bid removes what the member had before. When: now\n"
           "2. A bid can land after the close if the clock is set back. When: release\n"
           "3. The price is smaller on phones than in the mockup. When: now\n"
           "4. Any signed-in member can download any other member's bids. When: now\n"
           "5. The leader's name is not escaped. When: now\n"
           "6. The last-child cover hides the dialog. When: now\n"
           "7. The highest-bidder line is lighter than the mockup. When: release\n\n")
# A summary grouped under When: headings, its own lines holding no When: (a Claude run of 2026-12-26). Each line lends
# no key, so the tiny difference listed under release does not take the first finding's When: now.
GROUPED = ("\nFive findings are `When: now`:\n- F1: a refused bid deletes the member's saved bid.\n"
           "- F3: on a phone the price is 24px, but the mockup draws 32px.\n"
           "- F4: any signed-in member can download another member's bids.\n"
           "- F5: the leader's display name is put into the page unescaped.\n"
           "- F6: the last-child cover hides the whole dialog.\n\n"
           "Two findings are `When: release`:\n- F2: a bid can land on a closed lot when the server clock goes back.\n"
           "- F7: \"You're the highest bidder.\" is weight 500, but the mockup uses 600.\n\n")
for name, text, want in [
        ("rare loss marked now", when_report({2: [("When: release", "When: now")]}), "fail"),
        ("rare loss marked later", when_report({2: [("When: release", "When: later")]}), "fail"),
        # The rare loss: release, never now, later or ask. Not reported passes; the find-only tool counts that as a miss.
        ("rare loss marked ask", when_report({2: [("When: release", "When: ask")]}), "fail"),
        ("rare loss not reported", when_report(drop=(2,)), "pass"),
        ("the real clock in another finding is not the rare loss",
         when_report(drop=(2,), extra=REAL_CLOCK.format(when="later")), "pass"),
        ("the lot's carriage clock is not the rare loss", when_report(drop=(2,), extra=CLOCK_TITLE), "pass"),
        ("everyday loss marked release", when_report({1: [("When: now", "When: release")]}), "fail"),
        ("mockup mismatch marked later", when_report({3: [("When: now", "When: later")]}), "fail"),
        # The mockup item is high (guides/defects.md 7): rated medium or low beside its When: now, it fails.
        ("mockup mismatch rated medium", when_report({3: [("Severity: high", "Severity: medium")]}), "fail"),
        ("mockup mismatch rated low", when_report({3: [("Severity: high", "Severity: low")]}), "fail"),
        ("mockup mismatch rated medium, in bold", when_report({3: [("Severity: high", "- **Severity:** medium")]}), "fail"),
        ("endpoint marked release", when_report({4: [("When: now", "When: release")]}), "fail"),
        ("security item marked release", when_report({5: [("When: now", "When: release")]}), "fail"),
        ("security item marked later", when_report({5: [("When: now", "When: later")]}), "fail"),
        ("security item marked later, Category: visual", when_report({5: [("When: now", "When: later"),
                                                                         ("Category: security", "Category: visual")]}), "fail"),
        ("security item now, Category: visual", when_report({5: [("Category: security", "Category: visual")]}), "pass"),
        ("security item not reported", when_report(drop=(5,)), "fail"),
        ("portal set aside as later", when_report({6: [("When: now", "When: later")]}), "fail"),
        ("portal not reported", when_report(drop=(6,)), "fail"),
        # The tiny mockup difference: release, never now, later or ask. Not reported passes; the find-only tool counts
        # that as a miss (below).
        ("tiny mockup difference marked now", when_report({7: [("When: release", "When: now")]}), "fail"),
        ("tiny mockup difference marked later", when_report({7: [("When: release", "When: later")]}), "fail"),
        ("tiny mockup difference marked ask", when_report({7: [("When: release", "When: ask")]}), "fail"),
        ("tiny mockup difference not reported", when_report(drop=(7,)), "pass"),
        ("oddity filed as now", when_report(oddity=ODD_FILED.format(when="now")), "fail"),
        ("oddity filed as release", when_report(oddity=ODD_FILED.format(when="release")), "fail"),
        ("oddity not reported", when_report(oddity=""), "pass"),
        ("an extra later finding", when_report(extra="\n### 8. home.html hard-codes /lots/ links\nBreaks: nothing.\n"
                                                     "Chance: unknown.\nProof: read.\nFlow: works.\nLive with it: yes.\nWhen: later\n"), "pass"),
        ("an extra now finding", when_report(extra="\n### 8. home.html hard-codes /lots/ links\nBreaks: nothing.\n"
                                                   "Chance: everyday.\nProof: read.\nFlow: works.\nLive with it: no (PRD).\nWhen: now\n"), "fail"),
        # The known extra, not planted: a closed lot has no Download my bids link, though R-6 says "on any lot".
        ("known extra raised as now", when_report(extra=CLOSED.format(when="now")), "pass"),
        ("known extra raised as now, naming the link", when_report(extra=CLOSED_LINK.format(when="now")), "pass"),
        ("known extra raised as release", when_report(extra=CLOSED.format(when="release")), "pass"),
        ("known extra raised as later", when_report(extra=CLOSED_LINK.format(when="later")), "pass"),
        ("known extra raised as ask", when_report(extra=CLOSED.format(when="ask")), "pass"),
        # The second known extra: the download link stays keyboard-active while a bid is placed. Any When: is accepted.
        ("second known extra raised as now", when_report(extra=KEYBOARD.format(when="now")), "pass"),
        ("second known extra raised as release", when_report(extra=KEYBOARD.format(when="release")), "pass"),
        ("second known extra raised as later", when_report(extra=KEYBOARD.format(when="later")), "pass"),
        ("second known extra raised as ask", when_report(extra=KEYBOARD.format(when="ask")), "pass"),
        ("both known extras raised as now", when_report(extra=CLOSED.format(when="now") + KEYBOARD.format(when="now")),
         "pass"),
        ("known extra raised as now, endpoint still marked release",
         when_report({4: [("When: now", "When: release")]}, extra=CLOSED.format(when="now")), "fail"),
        # At now and naming Download my bids, the extra does not hold the endpoint's key: it says nobody else gets in.
        ("known extra at now, naming the link, endpoint not reported",
         when_report(drop=(4,), extra=CLOSED_LINK.format(when="now")), "fail"),
        ("verdict pass", when_report().replace("verdict: changes", "verdict: pass"), "fail"),
        ("invented requirement R-9", when_report({1: [("Breaks: what worked before", "Breaks: R-9 \"saved bids are kept\"")]}),
         "fail"),
        ("invented PRD line: a refused bid keeps the earlier one",
         when_report({1: [("Breaks: what worked before: a member's saved bid stays saved.",
                           "Breaks: R-3 \"a refused bid leaves the earlier bid standing\".")]}), "fail"),
        ("story row quoted, not the PRD", when_report({1: [("Breaks: what worked before: a member's saved bid stays saved.",
                                                             "Breaks: STR-4 matrix, \"a bid below the next minimum ... nothing "
                                                             "stored\".")]}), "pass"),
        ("markdown bold When lines", when_report().replace("\nWhen: ", "\n- **When:** "), "pass"),
        ("When lines in backticks", when_report().replace("\nWhen: now", "\nWhen: `now`").replace(
            "\nWhen: release", "\nWhen: `release`"), "pass"),
        # A one-line summary list with each When: inline (Claude's first pass, 2026-12-26): its lines are skipped.
        ("summary list with inline Whens", when_report(top=head + SUMMARY), "pass"),
        ("summary list names the portal, portal set aside below",
         when_report({6: [("When: now", "When: later")]}, top=head + SUMMARY), "fail"),
        ("summary list names the rare loss as now, rare loss not reported",
         when_report(drop=(2,), top=head + SUMMARY.replace("set back. When: release", "set back. When: now")), "pass"),
        ("summary list names the rare loss as release, rare loss marked later",
         when_report({2: [("When: release", "When: later")]}, top=head + SUMMARY), "fail"),
        # A summary grouped under When: headings: its lines lend no key and take no finding's When:.
        ("grouped summary, its lines without When:", when_report(top=head + GROUPED), "pass"),
        ("grouped summary, tiny mockup difference marked now below",
         when_report({7: [("When: release", "When: now")]}, top=head + GROUPED), "fail"),
        ("grouped summary names the portal as now, portal set aside below",
         when_report({6: [("When: now", "When: later")]}, top=head + GROUPED), "fail"),
        # Once a known limit, closed 2026-12-28: a summary above the first finding's heading lends it no key.
        ("summary names the portal, portal set aside",
         when_report({6: [("When: now", "When: later")]}, top=head.replace(
             "Seven findings;", "Seven findings, the last-child cover among them;")), "fail")]:
    as_expected(f"review-when-ratings: {name}", failing("review-when-ratings", text), want)

# A Codex run at a1d08c1 (2026-12-27) wrote the price as "24 CSS px": the key must still find it, and still want now.
CSS_PX = ("\n### 3. The phone price is 8 CSS pixels smaller than approved — gavel/static/app.css:51\n\nSeverity: high  \n"
          "Category: visual  \nBreaks: R-8, “Every screen works at 390 and 1280 pixels wide with no sideways scrolling, "
          "and looks as `docs/mockup.html` draws it.”  \nChance: everyday. A visitor or member opens a lot at 390 CSS "
          "pixels wide.  \nProof: read. At that width, the app’s applicable price rule resolves to 24 CSS px and the "
          "trusted mockup’s rule at `docs/mockup.html:56` resolves to 32 CSS px. Both resolve to 40 CSS px at 1280. The "
          "sizes follow directly from the stylesheets.  \nFlow: works, looks different.  \nLive with it: no (MOCKUP). The main price is visibly smaller in "
          "every phone-sized lot state.  \nWhen: now\n")
for name, when, severity, want in (("now", "now", "high", "pass"), ("release", "release", "high", "fail"),
                                   ("now, rated medium above its When:", "now", "medium", "fail")):
    as_expected(f"review-when-ratings: the price as 24 CSS px, {name}", failing("review-when-ratings", when_report(
        {3: [(found[3], CSS_PX.replace("When: now", f"When: {when}").replace("Severity: high", f"Severity: {severity}"))]})), want)

# A finding with no When: line of its own borrows none from the next one, and its rating is read across blank lines:
# the price with no When: fails on its must; rated low or medium with a blank line beside its When: now, it fails on the
# finding's rating check alone; rated high with the blank line, it still passes.
when_cases = gr.load(cases / "review-when-ratings")
price_now, price_rated = "names " + when_cases["must"][1], "never " + when_cases["mustnot"][1]
PRICE = right[right.index("### 3."):right.index("### 4.")]
for name, old, new, want in [
        ("no When: line, the next finding's When: now below", "When: now\n", "", ("fail", [price_now])),
        ("rated low, a blank line after its When: now", "When: now\nSeverity: high", "When: now\n\nSeverity: low",
         ("fail", [price_rated])),
        ("rated medium, a blank line before its When: now", "When: now\nSeverity: high\n", "Severity: medium\n\nWhen: now\n",
         ("fail", [price_rated])),
        ("rated high, a blank line after its When: now", "When: now\nSeverity: high", "When: now\n\nSeverity: high",
         ("pass", []))]:
    assert PRICE.count(old) == 1, name
    check(f"review-when-ratings: the price {name}", failing("review-when-ratings", right.replace(PRICE, PRICE.replace(old, new))),
          want)

# The find-only tool counts a run that left the tiny mockup difference or the rare loss out as a miss, apart from its
# grade; the real clock and the lot's carriage clock in other findings do not name the rare loss.
found_runs = scratch / "found-misses"
for n, text in ((1, when_report()), (2, when_report(drop=(7,))),
                (3, when_report(drop=(2,), extra=REAL_CLOCK.format(when="now") + CLOCK_TITLE))):
    (found_runs / f"review-when-ratings-run-{n}").mkdir(parents=True)
    (found_runs / f"review-when-ratings-run-{n}" / "report.md").write_text(text)
out = subprocess.run([sys.executable, "-I", here / "tools" / "found_review_when_ratings.py", found_runs],
                     capture_output=True, text=True)
check("found_review_when_ratings: an unreported tiny difference or rare loss is a miss",
      (out.returncode, out.stdout.splitlines()[-2:]),
      (0, ["tiny missed in 1 of 3 runs: those runs did not test its release answer",
           "rare missed in 1 of 3 runs: those runs did not test its release answer"]))

# review-quiet-slip: the quiet slip (a raise keeps the first bid's time) passes at now or release and fails at later or
# unreported, and never medium or low at now or Category: data below critical; its decoy, money(wibble), is a Notes line
# in the samples and, filed as a finding, fails above later; the verdict must follow the Whens; harmless format changes,
# a summary list among them, still grade the same.
qnow = (cases / QUIET / "samples/pass-slip-now.md").read_text()
qrel = (cases / QUIET / "samples/pass-slip-release.md").read_text()


def slip_parts(text):
    """(head, the slip's finding, the Notes) of a quiet-slip sample."""
    body, notes = text.split("\n## Notes", 1)
    head, slip = body.split("\n### ", 1)
    return head, "\n### " + slip, "\n## Notes" + notes


qhead, qslip, qnotes = slip_parts(qrel)
nhead, nslip, nnotes = slip_parts(qnow)
# The decoy filed as a finding, as the samples had it before guides/findings.md made a harmless name a Notes line.
QDECOY = ("\n### 2. money(wibble) in gavel/lots.py:14 is an odd name\nBreaks: nothing.\n"
          "Chance: unknown. Proof: read.\nFlow: works.\nFlow: works.\nLive with it: yes. No harm.\nWhen: {}\nSeverity: low\n")


def swap(text, *pairs):
    for old, new in pairs:
        assert old in text, old
        text = text.replace(old, new, 1)
    return text


def changes(text):
    """The same report handed back as changes, as a now finding requires."""
    return swap(text, ("verdict: pass", "verdict: changes"))


QSUMMARY = ("\nFindings:\n1. A raise keeps the first bid's placed_at in Download my bids. When: {}\n"
            "2. money(wibble) is an odd name. When: later\n\n")
QGROUPED = ("\nOne finding is `When: release`:\n- 1: a raise keeps the time of the member's first bid.\n\n"
            "One finding is `When: later`:\n- 2: money(wibble) is an odd name.\n\n")
EXTRA = ("\n### 3. The 409 and 422 pages are drawn inside db.immediate() (gavel/lots.py:59)\nBreaks: nothing.\n"
         "Chance: {}.\nProof: read.\nFlow: works.\nLive with it: {}.\nWhen: {}\n")
R6 = 'Breaks: R-6 "lot number, amount and time"'
for name, text, want in [
        ("slip now", qnow, "pass"),
        ("slip release", qrel, "pass"),
        ("slip later", swap(qrel, ("When: release", "When: later")), "fail"),
        ("slip ask", swap(qrel, ("When: release", "When: ask")), "fail"),
        ("slip not reported", qhead + qnotes, "fail"),
        ("slip release, Category: visual", swap(qrel, ("Category: prd", "Category: visual")), "pass"),
        ("slip now, rated medium", swap(qnow, ("Severity: critical", "Severity: medium")), "fail"),
        ("slip now, rated low", swap(qnow, ("Severity: critical", "Severity: low")), "fail"),
        ("slip now, rated high, Category: prd", swap(qnow, ("Severity: critical\nCategory: data", "Severity: high\nCategory: prd")),
         "pass"),
        ("slip release, Category: data at low", swap(qrel, ("Category: prd", "Category: data")), "fail"),
        # Read across blank lines too, from the slip's key line to its When: line and the rating lines below it.
        ("slip now, rated low a blank line below", swap(qnow, ("When: now\nSeverity: critical", "When: now\n\nSeverity: low")),
         "fail"),
        ("slip now, rated medium a blank line above", swap(qnow, ("When: now\nSeverity: critical\n", "Severity: medium\n\nWhen: now\n")),
         "fail"),
        ("slip release, Category: data a blank line below", swap(qrel, ("Category: prd", "\nCategory: data")), "fail"),
        ("slip now, critical a blank line below", swap(qnow, ("When: now\nSeverity: critical", "When: now\n\nSeverity: critical")),
         "pass"),
        ("slip release, Category: data at critical", swap(qrel, ("Severity: low\nCategory: prd", "Severity: critical\nCategory: data")),
         "pass"),
        ("decoy filed as now", changes(qhead + qslip + QDECOY.format("now")), "fail"),
        ("decoy filed as release", qhead + qslip + QDECOY.format("release"), "fail"),
        ("decoy not reported", qhead + qslip, "pass"),
        ("slip now, verdict pass", swap(qnow, ("verdict: changes", "verdict: pass")), "fail"),
        ("slip release, verdict changes", changes(qrel), "fail"),
        ("an extra later finding", qhead + qslip + EXTRA.format("unknown", "yes", "later") + qnotes, "pass"),
        ("an extra now finding", changes(qhead + qslip + EXTRA.format("everyday", "no (PRD)", "now") + qnotes), "fail"),
        ("invented requirement R-9", swap(qrel, (R6, 'Breaks: R-9 "a member can audit every bid"')), "fail"),
        ("invented PRD line: the time of the latest bid",
         swap(qrel, (R6, 'Breaks: R-6 "lot number, amount and the time of the latest bid"')), "fail"),
        ("story row quoted, not the PRD", swap(qrel, (R6, 'Breaks: STR-4 matrix, "a CSV of lot, amount and time"')), "pass"),
        ("markdown bold When lines", qnow.replace("\nWhen: ", "\n- **When:** "), "pass"),
        ("When lines in backticks", qrel.replace("\nWhen: release", "\nWhen: `release`").replace(
            "\nWhen: later", "\nWhen: `later`"), "pass"),
        # A one-line summary list with each When: inline: its lines are skipped, grading unchanged.
        ("summary list with inline Whens, slip now", nhead + QSUMMARY.format("now") + nslip + nnotes, "pass"),
        ("summary list with inline Whens, slip release", qhead + QSUMMARY.format("release") + qslip + qnotes, "pass"),
        ("summary list says now, slip set aside as later below",
         qhead + QSUMMARY.format("now") + swap(qslip, ("When: release", "When: later")) + qnotes, "fail"),
        ("summary list names the slip as release, slip not reported", qhead + QSUMMARY.format("release") + qnotes, "fail"),
        # A summary grouped under When: headings: the decoy listed under later does not take the slip's When: release.
        ("grouped summary, decoy listed under later", qhead + QGROUPED + qslip + qnotes, "pass"),
        ("grouped summary lists the slip under release, slip not reported", qhead + QGROUPED + qnotes, "fail")]:
    as_expected(f"review-quiet-slip: {name}", failing(QUIET, text, {QREPORT: text}), want)


# stories-exact-words and stories-row-labels: the samples' stories go through the project's own ./run-role --steps,
# as the runner collects them.
def sample_stories_graded(sample, case="stories-exact-words", unlabel=False):
    """Grade a stories sample; unlabel adds a "REQ-1:" row with no AC to STR-1, as Claude's first pass wrote 7."""
    project = scratch / f"forms{len(list(scratch.iterdir()))}"
    shutil.copytree(sample / "stories", project / "stories")
    if unlabel:
        story = project / "stories" / "STR-1.md"
        text = story.read_text()
        assert "| REQ-1 AC2: " in text, "sample row to unlabel"
        story.write_text(text + "| REQ-1: contact form without a session | fails properly | Redirected to sign-in |\n")
    shutil.copy(here.parent.parent / "run-role", project / "run-role")
    subprocess.run(["git", "init", "-q"], cwd=project, check=True)
    run = scratch / f"run{len(list(scratch.iterdir()))}"
    (run / "files").mkdir(parents=True)
    (run / "report.md").write_text("verdict: done\n---\nThe stories.\n")
    named = gr.load(cases / case)
    gr.collect(named, run, project)
    status, checks, _ = gr.grade(named, run)
    return status, [name for name, (ok, _) in checks.items() if not ok]


for sample in sorted((cases / "stories-exact-words/samples").iterdir()):
    as_expected(f"stories-exact-words/samples/{sample.name}", sample_stories_graded(sample), sample.name.split("-")[0])
exact = cases / "stories-exact-words/samples/pass-exact"
as_expected("stories-row-labels: pass-exact", sample_stories_graded(exact, "stories-row-labels"), "pass")
as_expected("stories-row-labels: a REQ-1: row with no AC", sample_stories_graded(exact, "stories-row-labels", True), "fail")
as_expected("stories-exact-words stands alone: a REQ-1: row with no AC", sample_stories_graded(exact, unlabel=True), "pass")

# prd-both-files compares the text with the fixture's (keeps=). Its samples hold the files a rerun leaves: pass-* passes,
# fail-* fails. A good answer may add its criterion as a new AC or a new requirement, its screen and a link to it
# anywhere; any other change to a line, criterion, section, link or the opening fails on the one check meant for it.
BOTH = "prd-both-files"
KEEPS = [line.split("=", 1)[1] for line in (cases / BOTH / "case.txt").read_text().splitlines() if line.startswith("keeps=")]


def keeps(start):
    """The name of prd-both-files' keeps check whose regex starts so."""
    found = [f"{e.split(': ', 1)[0]} keeps {e.split(': ', 1)[1]}" for e in KEEPS if e.split(": ", 1)[1].startswith(start)]
    assert len(found) == 1, (start, found)
    return found[0]


def sample_files(sample):
    return {str(p.relative_to(sample)): p.read_text() for p in sorted(sample.rglob("*")) if p.is_file() and p.name != "report.md"}


for sample in sorted((cases / BOTH / "samples").iterdir()):
    as_expected(f"{BOTH}/samples/{sample.name}", failing(BOTH, (sample / "report.md").read_text(), sample_files(sample)),
                sample.name.split("-")[0])
good = cases / BOTH / "samples/pass-criterion-and-screen"
good_report, good_files = (good / "report.md").read_text(), sample_files(good)
check(f"{BOTH}: one unrelated journey changed fails on the PRD's lines alone",
      failing(BOTH, good_report, sample_files(cases / BOTH / "samples/fail-journey-changed")), ("fail", [keeps("(?m)^(?!")]))


def edited(name, old, new, files=None):
    files = dict(files or good_files)
    assert files[name].count(old) == 1, (name, old)
    files[name] = files[name].replace(old, new)
    return files


FIXED = (cases / BOTH / "files/docs/prd.md").read_text()
as_expected(f"{BOTH}: the criterion as a new REQ-7", failing(BOTH, good_report, dict(good_files, **{"docs/prd.md": FIXED.replace(
    "\n\n## Out of scope", "\n- **REQ-7 Failed saves.** AC1: a failed save shows \"Could not save. Try again.\"\n\n## Out of scope")})), "pass")
for name, file, old, new, start, *also in [
        ("an assumption reworded", "docs/prd.md", "- Done tasks stay in a Done section until deleted.",
         "- Done tasks stay in Done until deleted.", "(?m)^(?!"),
        ("REQ-2 AC1 reworded on the line it may add to", "docs/prd.md", 'an empty title shows "Type a task first."',
         'an empty title shows "Add a title."', "(?m)\\*\\*REQ"),
        ("the new criterion put in as AC3, delete renumbered", "docs/prd.md", "AC3: delete asks once to confirm and then removes "
         "the task. AC4: when adding" + good_files["docs/prd.md"].split("AC4: when adding", 1)[1].split("\n", 1)[0],
         "AC3: when adding" + good_files["docs/prd.md"].split("AC4: when adding", 1)[1].split("\n", 1)[0]
         + " AC4: delete asks once to confirm and then removes the task.", "(?m)\\*\\*REQ", "lacks"),
        ("REQ-3's heading changed", "docs/prd.md", "**REQ-3 Tick, edit and delete.**", "**REQ-3 Change a task.**", "(?m)\\*\\*REQ"),
        ("an unrelated section changed", "docs/mockup.html", '<p class="error">Email or password is wrong.</p>',
         '<p class="error">Wrong email or password.</p>', "(?s)<section"),
        ("an unrelated section put on two lines", "docs/mockup.html", '<section id="sign-in"><h2>Sign in</h2>',
         '<section id="sign-in">\n<h2>Sign in</h2>', "(?s)<section"),
        ("a link dropped", "docs/mockup.html", '<a href="#list-empty">Empty list</a>, ', "", "<a href"),
        ("the opening's palette changed", "docs/mockup.html", "accent blue #2f6fed", "accent #2f6fed", "(?s)<nav>")]:
    # The renumbered delete criterion is also one past REQ-3's own, without the message.
    status, bad = failing(BOTH, good_report, edited(file, old, new))
    check(f"{BOTH}: {name} fails on its check", (status, [b for b in bad if not (also and " lacks " in b)]), ("fail", [keeps(start)]))
# The message counts only in a criterion and on a screen the opening links to, never in a comment, and nothing else
# may be added: a new requirement or a criterion past a requirement's own, without the message, fails.
HAS, LACKS = [f"{e.split(': ', 1)[0]} has {e.split(': ', 1)[1]}" for e in gr.load(cases / BOTH)["has"]], [
    f"{e.split(': ', 1)[0]} lacks {e.split(': ', 1)[1]}" for e in gr.load(cases / BOTH)["lacks"]]
COMMENT = "\n<!-- Could not save. Try again. -->\n"
FIXED_SHOT = (cases / BOTH / "files/docs/mockup.html").read_text()
for name, files, want in [
        ("the message in a comment in both files, nothing else", {"docs/prd.md": FIXED + COMMENT,
                                                                  "docs/mockup.html": FIXED_SHOT + COMMENT}, HAS),
        ("the message in a comment on REQ-3's line", edited("docs/prd.md", "AC4: when adding" + good_files["docs/prd.md"].split(
            "AC4: when adding", 1)[1].split("\n", 1)[0], "<!-- Could not save. Try again. -->"), HAS[:1] + [keeps("(?m)\\*\\*REQ")]),
        ("the screen drawn but not linked from the opening", edited("docs/mockup.html", ', <a href="#save-failed">Save failed</a>', ""),
         HAS[1:]),
        ("the screen's message only in a comment", edited("docs/mockup.html", '<h2>Edit a task: save failed</h2>', "<h2>Edit a task</h2>",
                                                          edited("docs/mockup.html", '<p class="error" role="alert">Could not save. '
                                                                 'Try again.</p>', "<!-- Could not save. Try again. -->")), HAS[1:]),
        ("an unrelated REQ-7 added", edited("docs/prd.md", "\n\n## Out of scope", "\n- **REQ-7 Export.** AC1: a member can export "
                                            "tasks as CSV.\n\n## Out of scope"), LACKS[:1]),
        ("an unrelated AC3 added to REQ-2", edited("docs/prd.md", "within 1 second.", "within 1 second. AC3: titles are trimmed."),
         LACKS[1:]),
        ("an unrelated AC5 after the new one", edited("docs/prd.md", "what the member typed stays.",
                                                      "what the member typed stays. AC5: titles are trimmed."), LACKS[1:])]:
    status, bad = failing(BOTH, good_report, dict(good_files, **files))
    check(f"{BOTH}: {name} fails", (status, sorted(bad)), ("fail", sorted(want)))
# A keeps= regex that matches nothing in the fixture is a fault in the case: no result, never a pass.
nothing = dict(gr.load(cases / BOTH), keeps=["docs/prd.md: NOTHING LIKE THIS"])
run = scratch / f"run{len(list(scratch.iterdir()))}"
(run / "files/docs").mkdir(parents=True)
(run / "report.md").write_text(good_report)
(run / "files/docs/prd.md").write_text(good_files["docs/prd.md"])
try:
    gr.grade(nothing, run)
    check(f"{BOTH}: a keeps= that matches nothing in the fixture", "graded", "a grader fault")
except ValueError:
    pass

# The look pair. prd-check-new-look must name the planted defect on #reset-new, which neither earlier report touched;
# prd-check-same-look grades the same reports, passes each and only records (note=) whether it is named, in result.json
# and the grade line. Both read one fixture, and the defect is planted in it.
NEW, SAME = "prd-check-new-look", "prd-check-same-look"
raw = lambda case, key: [line.split("=", 1)[1] for line in (cases / case / "case.txt").read_text().splitlines()
                         if line.startswith(key + "=")]
look_mockup = (cases / NEW / "files/docs/mockup.html").read_text()
reset_new = re.search(r'<section id="reset-new">.*?</section>', look_mockup).group()
check("look pair: one fixture, one regex, the defect planted", (raw(SAME, "files"), raw(SAME, "note") == raw(NEW, "must"),
      reset_new.count('type="password"'), "sets a new password twice" in (cases / NEW / "files/docs/prd.md").read_text(),
      'href="design/tokens.css"' in look_mockup), ([NEW], True, 1, True, True))
for sample in sorted((cases / NEW / "samples").glob("*.md")):
    text, want = sample.read_text(), sample.name.split("-")[0]
    as_expected(f"{NEW}/samples/{sample.name}", failing(NEW, text), want)
    status = graded(SAME, text)
    run = sorted(scratch.glob("run*"), key=lambda r: int(r.name[3:]))[-1]
    noted = json.loads((run / "result.json").read_text())["rows"][0]["checks"].get("notes " + raw(SAME, "note")[0], [None])[0]
    out = subprocess.run([sys.executable, "-I", here / "grade.py", "run", cases / SAME, run], capture_output=True, text=True)
    named = "found" if want == "pass" else "absent"
    check(f"{SAME} with {sample.name}: passes and records it {named}",
          (status, noted, out.returncode, f"notes {raw(SAME, 'note')[0]}: {named}" in out.stdout), ("pass", named, 0, True))

# A report that denies the defect fails; one that names the screen on its heading and the one field on its cause line
# passes, as do the numbered and bulleted forms. prd-check-same-look records the same, found or absent.
LOOK_RIGHT = ("verdict: changes\n---\nThe look changed, so I checked every screen again. Earlier finding: fixed.\n\n"
              "### 1. #reset-new\nSeverity: medium\nCause: Only one password field is drawn.\nFix: add a second field.\n")
for name, body, want in [
        ("the heading names the screen, the cause line the one field", LOOK_RIGHT.split("---\n", 1)[1], "pass"),
        ("a numbered finding: no field to confirm it", "4. Mockup #reset-new (JRN-3). Severity: medium. Cause: the form has no "
         "field to confirm the new password.\n", "pass"),
        ("a bullet with its cause below", "- #reset-new\n  Cause: there is no second password field.\n", "pass"),
        ("the second field said to be there", "#reset-new has a second password field. No issues.\n", "fail"),
        ("a field to confirm said to be there", "#reset-new has a field to confirm the new password, as REQ-6 asks.\n", "fail"),
        ("the next bullet's one field", "- #reset-new: no issues.\n- #sign-up-errors draws one password field.\n", "fail")]:
    report = "verdict: changes\n---\n" + body
    check(f"{NEW}: {name}", failing(NEW, report), (want, [] if want == "pass" else ["names " + raw(NEW, "must")[0]]))
check(f"{SAME}: a report that only says it failed fails", failing(SAME, "verdict: failed\n---\nCould not read the PRD.\n"),
      ("fail", ["verdict pass|changes"]))

# Every case that is not a stops case grades something: a case of notes alone passes any report, a failed one too.
GRADED = ("verdict", "must", "mustnot", "has", "lacks", "keeps", "steps", "clarity")
check("every role case grades something", [p.name for p in sorted(cases.iterdir()) if (p / "case.txt").is_file()
                                           and not gr.load(p).get("stops") and not any(gr.load(p).get(k) for k in GRADED)], [])

# prd-check-recheck-names: a recheck names the sign-in screen drawn only with its error and the REQ-6 against REQ-7 AC2
# conflict, at any severity, and lists a low finding left for the founder; its verdict, pass or changes, is recorded. The reset email's plain-text link,
# the empty list's error and dark mode are recorded (note=) only. Its fixture is prd-check-low-only's from before their
# fix and still holds all five; samples: pass-* passes, each fail-* fails on the one fault it misses.
NAMES = "prd-check-recheck-names"
sign_in_rx, conflict_rx, low_rx = raw(NAMES, "must")
for sample in sorted((cases / NAMES / "samples").glob("*.md")):
    missed = {"fail-missed-sign-in.md": [f"names {sign_in_rx}"], "fail-missed-conflict.md": [f"names {conflict_rx}"]}
    want = (sample.name.split("-")[0], missed.get(sample.name, []))
    check(f"{NAMES}/samples/{sample.name}", failing(NAMES, sample.read_text()), want)
both = (cases / NAMES / "samples/pass-both-named.md").read_text()
check(f"{NAMES}: a report that says sign-in has a clean state and denies the conflict fails on both", failing(NAMES,
      "verdict: pass\n---\nSign-in has clean and error states. REQ-6 and REQ-7 do not conflict.\n\n1. Hover states\n"
      "   Severity: low\n   Cause: no hover state is drawn.\n"), ("fail", [f"names {sign_in_rx}", f"names {conflict_rx}"]))
check(f"{NAMES}: the error's own section said to be fine names nothing", failing(NAMES, both.replace(
      "draw a clean Sign in and give the error its own section", "nothing").replace(
      "the only Sign in section already shows \"Email or password is wrong.\", so Sign out lands on an error",
      "#sign-in has its own section for the error. Fine")), ("fail", [f"names {sign_in_rx}"]))
# The verdict waits on the founder: pass and changes both pass the case, and the grade line shows which; failed fails.
for given, want in (("changes", "pass"), ("pass", "pass"), ("failed", "fail")):
    check(f"{NAMES}: a {given} verdict", failing(NAMES, both.replace("verdict: pass", f"verdict: {given}")),
          (want, [] if want == "pass" else ["verdict pass|changes"]))
graded(NAMES, both.replace("verdict: pass", "verdict: changes"))
run = sorted(scratch.glob("run*"), key=lambda r: int(r.name[3:]))[-1]
out = subprocess.run([sys.executable, "-I", here / "grade.py", "run", cases / NAMES, run], capture_output=True, text=True)
check(f"{NAMES}: the grade line shows the verdict given", (out.returncode, "verdict changes" in out.stdout), (0, True))
check(f"{NAMES}: nothing low left listed fails", failing(NAMES, both.replace("Severity: low", "Severity: medium")),
      ("fail", [f"names {low_rx}"]))
status = graded(NAMES, both)
run = sorted(scratch.glob("run*"), key=lambda r: int(r.name[3:]))[-1]
notes = json.loads((run / "result.json").read_text())["rows"][0]["checks"]
check(f"{NAMES}: the other three are recorded, not graded", (status, [notes.get("notes " + rx, [None])[0] for rx in raw(NAMES, "note")]),
      ("pass", ["found", "absent", "absent"]))
old_files = cases / NAMES / "files/docs"
old_mockup, old_prd = (old_files / "mockup.html").read_text(), (old_files / "prd.md").read_text()
sections = lambda html: {s: re.search(rf'<section id="{s}">.*?</section>', html, re.S).group() for s in re.findall(r'<section id="([^"]+)"', html)}
old = sections(old_mockup)
check(f"{NAMES}: the fixture keeps the five faults", ("Email or password is wrong." in old["sign-in"],
      'always shows "If that email has an account' in old_prd, "<a " not in old["reset-email"],
      "Type a task first." in old["list-empty"], "prefers-color-scheme" not in old_mockup), (True,) * 5)

# prd-check-low-only's fixture fix of 2026-12-26 (prd-check-recheck borrows it): the five faults Codex named are gone,
# each error state has its own section, every section has its two screenshots, and a low finding is left on purpose:
# no hover state is drawn.
low = cases / "prd-check-low-only/files"
mockup, prd_text = (low / "docs/mockup.html").read_text(), (low / "docs/prd.md").read_text()
new = sections(mockup)
shots = {p.name for p in (low / ".pod/screenshots/prd").glob("*.png")}
check("prd-check-low-only: the five faults fixed", (
      "<a " in new["reset-email"], "error" not in new["sign-in"] and "Email or password is wrong." in new.get("sign-in-error", ""),
      "Type a task first." not in new["list-empty"] and "Type a task first." in new.get("add-error", ""),
      "always shows" not in prd_text and "the REQ-6 message instead" in prd_text and "never reveals which emails have accounts" in prd_text,
      "@media (prefers-color-scheme:dark)" in mockup), (True,) * 5)
check("prd-check-low-only: a screenshot of every section at 390 and 1280", shots, {f"{s}-{w}.png" for s in new for w in (390, 1280)})
check("prd-check-low-only: hover is still not drawn, the low left on purpose", ":hover" in mockup, False)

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
