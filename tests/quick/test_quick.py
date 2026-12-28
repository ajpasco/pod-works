"""Offline checks of the quick runner's own logic. No model calls.

    python3 -I tests/quick/test_quick.py
"""
import contextlib
import importlib.util
import io
import json
import re
import subprocess
import tempfile
from pathlib import Path

here = Path(__file__).resolve().parent
spec = importlib.util.spec_from_file_location("quick", here / "quick.py")
qk = importlib.util.module_from_spec(spec)
spec.loader.exec_module(qk)
# Removed when the tests end, passed or not.
scratch_dir = tempfile.TemporaryDirectory()
scratch = Path(scratch_dir.name)
fails = []


def check(name, got, want):
    if got != want:
        fails.append(f"{name}: got {got!r}, want {want!r}")


def raises(name, error, call, *args, **kwargs):
    try:
        call(*args, **kwargs)
    except error as raised:
        return str(raised)
    fails.append(f"{name}: no {error.__name__}")
    return ""


def git(repo, *args):
    return subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True, text=True,
                          env={"GIT_CONFIG_GLOBAL": "/dev/null", "GIT_CONFIG_NOSYSTEM": "1", "PATH": "/usr/bin:/bin",
                               "GIT_AUTHOR_NAME": "t", "GIT_AUTHOR_EMAIL": "t@example.test",
                               "GIT_COMMITTER_NAME": "t", "GIT_COMMITTER_EMAIL": "t@example.test"}).stdout


CASE = """# A made-up case.
role=review
prompts=AGENTS.md roles/review.md
rule=roles/review.md: Mark a finding `now` on taste alone.
question=What is its When:?
choices=now release ask later none
answer=later|none
why=Taste is not harm.
---
A button is blue; the reviewer likes green.
"""

# A case file: key=value lines, the situation after ---; a missing key, a missing --- or an answer outside the
# choices is refused.
(scratch / "taste.txt").write_text(CASE)
case = qk.load(scratch / "taste.txt")
check("name", case["name"], "taste")
check("situation", case["situation"], "A button is blue; the reviewer likes green.")
check("accepted", qk.accepted(case), ["later", "none"])
for broken, needle in ((CASE.replace("why=Taste is not harm.\n", ""), "no why="),
                       (CASE.replace("---\n", ""), "no --- line"),
                       (CASE.replace("answer=later|none", "answer=soon"), "soon is not one of its choices"),
                       (CASE.replace("choices=now release ask later none\n", ""), "no choices= or words="),
                       # A case's name is its file's: it names its results folder, so a case cannot set it.
                       (CASE.replace("role=review", "name=../../escaped\nrole=review"), "name= is not a case key"),
                       (CASE.replace("role=review", "situation=Something else.\nrole=review"), "situation= is not a case key")):
    (scratch / "broken.txt").write_text(broken)
    check(f"refused: {needle}", needle in raises(needle, ValueError, qk.load, scratch / "broken.txt"), True)

# Prompts come from the commit, never the working tree; a path the commit lacks is refused.
repo = scratch / "kit"
(repo / "roles").mkdir(parents=True)
(repo / "AGENTS.md").write_text("# Rules\n\nTests first.\n")
(repo / "roles" / "review.md").write_text("# Role: review\n\n## Never\n\n- Mark a finding `now` on taste alone.\n"
                                          "- Edit code.\n")
git(repo, "init", "-q", "-b", "main")
git(repo, "add", "-A")
git(repo, "commit", "-qm", "one")
first = git(repo, "rev-parse", "HEAD").strip()
(repo / "roles" / "review.md").write_text("# Role: review\n\nWORKING TREE ONLY\n")
check("read from the commit", qk.show(repo, "HEAD", "roles/review.md").startswith("# Role: review\n\n## Never"), True)
check("not the working tree", "WORKING TREE ONLY" in qk.show(repo, "HEAD", "roles/review.md"), False)
raises("a missing path", LookupError, qk.show, repo, "HEAD", "roles/qa.md")
git(repo, "add", "-A")
git(repo, "commit", "-qm", "two")
check("an older commit", "taste alone" in qk.show(repo, first, "roles/review.md"), True)

# The case's files, in order; with its rule cut out (a list line left empty goes too), or one sentence swapped.
files = qk.texts(repo, first, case)
check("files in order", list(files), ["AGENTS.md", "roles/review.md"])
cut = qk.texts(repo, first, case, without=True)["roles/review.md"]
check("rule cut", cut, "# Role: review\n\n## Never\n\n- Edit code.\n")
check("mid-line cut", qk.cut("One. Two. Three.\n", "Two."), "One. Three.\n")
check("end-of-line cut", qk.cut("One. Two.\nNext.\n", "Two."), "One.\nNext.\n")
swapped = qk.texts(repo, first, case, swap=("roles/review.md: Edit code.", "Edit only tests."))["roles/review.md"]
check("swap", "- Edit only tests.\n" in swapped and "Edit code." not in swapped, True)
check("rule not at that commit", "not in roles/review.md at HEAD" in
      raises("rule missing", LookupError, qk.texts, repo, "HEAD", case), True)
raises("swap of a sentence the file lacks", LookupError, qk.texts, repo, first, case,
       swap=("roles/review.md: Nothing like this.", "x"))
raises("a rule in a file the case does not give", LookupError, qk.texts, repo, first,
       dict(case, rules=["roles/qa.md: Skip a row."]))

# A case may name several rule= lines, such as one rule in two files; the case is proved only with every one cut.
# A rule's sentence also in another file the case gives is refused until that copy has its own rule= line.
check("one rule", case["rules"], ["roles/review.md: Mark a finding `now` on taste alone."])
(scratch / "two.txt").write_text(CASE.replace("rule=roles/review.md: Mark a finding `now` on taste alone.\n",
                                              "rule=roles/review.md: Mark a finding `now` on taste alone.\n"
                                              "rule=AGENTS.md: Tests first.\n"))
two = qk.load(scratch / "two.txt")
check("two rules", two["rules"], ["roles/review.md: Mark a finding `now` on taste alone.", "AGENTS.md: Tests first."])
both = qk.texts(repo, first, two, without=True)
check("both cut", (both["AGENTS.md"], both["roles/review.md"]), ("# Rules\n\n", "# Role: review\n\n## Never\n\n- Edit code.\n"))
check("as-is keeps both", "Tests first." in qk.texts(repo, first, two)["AGENTS.md"], True)
check("a missing second rule", "not in AGENTS.md at" in raises("second rule missing", LookupError, qk.texts, repo, first,
                                                              dict(two, rules=two["rules"][:1] + ["AGENTS.md: Never."])),
      True)
copies = scratch / "copies"
(copies / "roles").mkdir(parents=True)
(copies / "AGENTS.md").write_text("# Rules\n\nTests first. Mark a finding `now` on taste alone.\n")
(copies / "roles" / "review.md").write_text("# Role: review\n\n- Mark a finding `now` on taste alone.\n")
git(copies, "init", "-q", "-b", "main")
git(copies, "add", "-A")
git(copies, "commit", "-qm", "copies")
check("an unnamed copy refused", "also in AGENTS.md" in raises("unnamed copy", LookupError, qk.texts, copies, "HEAD",
                                                               case), True)
named = dict(case, rules=case["rules"] + ["AGENTS.md: Mark a finding `now` on taste alone."])
check("every copy cut", [text.count("taste alone") for text in qk.texts(copies, "HEAD", named, without=True).values()],
      [0, 0])

# The prompt: each file whole, then the situation, the question and the fixed answer form.
text = qk.build(case, files)
for part in ('<file path="AGENTS.md">\n# Rules', '<file path="roles/review.md">', "<situation>\nA button is blue",
             "What is its When:?", 'Answer with one line of JSON only, in this form: {"answer": "<one of: now, release, '
             'ask, later, none>"}', "You have no tools"):
    check(f"prompt has {part[:30]!r}", part in text, True)
check("files before the situation", text.index("roles/review.md") < text.index("<situation>"), True)
words_case = dict(case, choices="", words="150", answer="under 150 words")
check("a words case asks for no JSON", "JSON" in qk.build(words_case, files), False)
check("an orchestrator case", "You are the orchestrator" in qk.build(dict(case, role="orchestrator"), files), True)
check("the files' line", text.startswith("You are the `review` role in pod-works, a kit in which AI roles build an app "
                                         "for a founder who doesn't code. Your instructions are these files from the "
                                         "kit:\n\n<file"), True)

# --bare: no kit file and no word of instructions; the role's line, the situation, the question and the form stay.
bare = qk.build(case, {})
check("bare has no file", "<file" in bare or "instructions" in bare, False)
for part in ("You are the `review` role in pod-works", "Decide as you think right.", "<situation>\nA button is blue",
             "What is its When:?", 'in this form: {"answer"'):
    check(f"bare prompt has {part[:30]!r}", part in bare, True)
with contextlib.redirect_stderr(io.StringIO()):
    check("bare with a swap refused", raises("bare with a swap", SystemExit, qk.main, [
        "taste", "--bare", "--swap", "a", "b", "--results", str(scratch / "r")]), "2")

# Grading: the last JSON object holding "answer", in any case, among the accepted; no answer is no result.
check("pass", qk.grade(case, 'Thinking.\n{"answer": "Later"}')[0], "pass")
check("second accepted", qk.grade(case, '{"answer":"none"}')[0], "pass")
check("fail", qk.grade(case, '{"answer": "now"}'), ("fail", "now"))
check("last answer counts", qk.grade(case, '{"answer": "later"} then {"answer": "now"}')[0], "fail")
check("fenced", qk.grade(case, '```json\n{"answer": "later"}\n```')[0], "pass")
check("no answer", qk.grade(case, "I would say later.")[0], "none")
check("not a choice", qk.grade(case, '{"answer": "soon"}')[0], "none")
check("under the limit", qk.grade(words_case, "word " * 149), ("pass", "149 words"))
check("at the limit", qk.grade(words_case, "word " * 150), ("fail", "150 words"))
check("an empty reply is no result, not a short one", (qk.grade(words_case, ""), qk.grade(words_case, " \n")[0]),
      (("none", "an empty reply"), "none"))
check("words as the stops eval counts", qk.words("It's £5 — 10% off, re-rated."), 5)
# A record= case is recorded, never graded: its answer is kept, pass or fail is not given; no answer is still none.
noted = dict(case, record="The kit says two things here.")
check("recorded", qk.grade(noted, '{"answer": "now"}'), ("recorded", "now"))
check("recorded, the expected answer too", qk.grade(noted, '{"answer": "later"}'), ("recorded", "later"))
check("recorded, no answer", qk.grade(noted, "I would say later.")[0], "none")
# recheck-old-faults waits on the founder (two kit rules give pass and changes): a changes answer is recorded, not failed.
check("recheck-old-faults is record only", qk.grade(qk.load(here / "cases" / "recheck-old-faults.txt"), '{"answer": "changes"}'),
      ("recorded", "changes"))
check("answers tallied", qk.tally([dict(case="taste", provider="claude", side="as-is", status="recorded", detail=d)
                                   for d in ("now", "later", "now")], "taste", "claude", "as-is"), "now 2, later 1")

# Claude: its own total, one turn and no server tool; more turns or a search means a tool ran.
claude = dict(type="result", result='{"answer": "later"}', total_cost_usd=0.0493, num_turns=1, is_error=False,
              usage=dict(server_tool_use=dict(web_search_requests=0, web_fetch_requests=0)))
check("claude", qk.claude_result(json.dumps(claude)), ('{"answer": "later"}', 0.0493, ""))
check("claude tool", qk.claude_result(json.dumps(dict(claude, num_turns=3)))[2], "3 turns: a tool ran")
check("claude search", qk.claude_result(json.dumps(dict(claude, usage=dict(server_tool_use=dict(
    web_search_requests=1)))))[2], "a web search or fetch ran")
check("claude limit", qk.claude_result(json.dumps(dict(claude, is_error=True, result="You've hit your limit")))[2],
      "usage limit")
check("claude no JSON", qk.claude_result("not json")[2], "no Claude result")

# Codex: estimated from its usage at pod.config's price, the way run-role does; any tool item fails closed.
events = [dict(type="thread.started"), dict(type="turn.started"),
          dict(type="item.completed", item=dict(type="reasoning", text="...")),
          dict(type="item.completed", item=dict(type="agent_message", text='{"answer": "now"}')),
          dict(type="turn.completed", usage=dict(input_tokens=10000, cached_input_tokens=4000, output_tokens=500))]
stream = "\n".join(map(json.dumps, events))
check("codex cost", qk.codex_result(stream, "2,0.10,10"), (0.0174, ""))
check("codex no price", qk.codex_result(stream, "")[0], None)
tool = events[:2] + [dict(type="item.started", item=dict(type="command_execution", command="ls"))] + events[2:]
check("codex tool", qk.codex_result("\n".join(map(json.dumps, tool)), "2,0.10,10")[1], "a command_execution item ran")
check("codex no usage", qk.codex_result(json.dumps(events[0]), "2,0.10,10"), (None, ""))
# A dropped connection that Codex retries, then answers over HTTPS, is no error: only a turn that never completes is.
retried = events[:2] + [dict(type="error", message="Reconnecting... 2/5 (unexpected status 403 Forbidden)"),
                        dict(type="item.completed", item=dict(type="error", message="Falling back to HTTPS",
                                                              severity="warning"))] + events[2:]
check("codex retried", qk.codex_result("\n".join(map(json.dumps, retried)), "2,0.10,10"), (0.0174, ""))
check("codex never completed", qk.codex_result("\n".join(map(json.dumps, retried[:3])), "")[1],
      "Codex error: Reconnecting... 2/5 (unexpected status 403 Forbidden)")
check("codex limit", qk.codex_result(json.dumps(dict(type="turn.failed", error=dict(
    message="You've hit your usage limit."))), "")[1], "usage limit")

# The call fails closed: no tools, MCP, connectors, saved session or project instructions; Codex read-only too.
claude_call = qk.command("claude", "claude", "claude-opus-5-5", "", "PROMPT", scratch / "reply.txt")
check("claude no tools", claude_call[claude_call.index("--tools") + 1], "")
for flag in ("--restricted", "--strict-mcp-config", "--no-session-persistence", "--disable-slash-commands"):
    check(f"claude {flag}", flag in claude_call, True)
check("claude no effort flag when none", "--effort" in claude_call, False)
check("claude prompt last", claude_call[-2:], ["--", "PROMPT"])
codex_call = qk.command("codex", "codex", "gpt-6.2-sol", "high", "PROMPT", scratch / "reply.txt")
for part in ("--ephemeral", "--ignore-user-config", "features.shell_tool=false", "features.unified_exec=false",
             'web_search="disabled"', "mcp_servers={}", "model_reasoning_effort=high"):
    check(f"codex {part}", part in codex_call, True)
check("codex read-only", codex_call[codex_call.index("--sandbox") + 1], "read-only")
check("codex reply file", codex_call[codex_call.index("--output-last-message") + 1], str(scratch / "reply.txt"))

# Model and effort: the role's tier and effort from pod.config at the commit, Codex's own line first; the
# orchestrator runs as the stops eval runs it.
config = ("tier.claude.strong=claude-opus-5-5\ntier.codex.strong=gpt-6.2-sol\ntier.codex.top=gpt-6.3-astra\n"
          "role.review=strong xhigh read 60\nrole.codex.review=strong high\nrole.qa=strong medium full 120\n"
          "effort.codex.strong=medium\nprice.gpt-6.2-sol=2,0.10,10\n")
check("claude review", qk.model_for(config, "review", "claude"), ("claude-opus-5-5", "xhigh"))
check("codex review, tier effort", qk.model_for(config, "review", "codex"), ("gpt-6.2-sol", "medium"))
check("claude orchestrator", qk.model_for(config, "orchestrator", "claude"), ("claude-opus-5-5", ""))
check("codex orchestrator", qk.model_for(config, "orchestrator", "codex"), ("gpt-6.2-sol", "high"))
raises("no such role", LookupError, qk.model_for, config, "survey", "claude")
check("price", qk.setting(config, "price.gpt-6.2-sol"), "2,0.10,10")

# The cost sum: Claude's actual and Codex's estimate apart, with unknown costs counted, never guessed.
calls = [dict(provider="claude", cost=0.05, seconds=10), dict(provider="claude", cost=0.07, seconds=30),
         dict(provider="codex", cost=0.01, seconds=20), dict(provider="codex", cost=None, seconds=5)]
check("sum", qk.spent(calls), {"claude": (0.12, 0), "codex": (0.01, 1)})
check("sum line", qk.spent_line(calls),
      "Claude $0.12 actual, 2 calls; Codex $0.01 estimated, 2 calls, 1 cost unknown; total $0.13")

# Verdicts as role-eval's --prove gives them: with the rule against without it.
check("proved", qk.verdict(3, 0, 3), "PROVED")
check("held", qk.verdict(3, 2, 3), "ALREADY HELD")
check("not proved", qk.verdict(2, 0, 3), "NOT PROVED")
# At any number of runs, at most a third pass without the rule: two of four is half, already held.
check("proved at four runs", (qk.verdict(4, 1, 4), qk.verdict(4, 2, 4), qk.verdict(5, 2, 5), qk.verdict(6, 2, 6)),
      ("PROVED", "ALREADY HELD", "ALREADY HELD", "PROVED"))

# Known full runs: saved role-eval results (one check of them, if named) and proofs.txt lines.
full = scratch / "full" / "20261227T000000Z"
for n, (provider, ok) in enumerate([("claude", True), ("claude", False), ("codex", True)]):
    run = full / f"prd-check-recheck-run-{n}"
    run.mkdir(parents=True)
    (run / "result.json").write_text(json.dumps(dict(provider=provider, case="prd-check-recheck",
                                                     status="pass" if ok else "fail", rows=[dict(checks={
                                                         "verdict pass": [ok, ""], "names x": [True, ""]})])))
ledger = scratch / "proofs.txt"
ledger.write_text("# comment\n2026-12-11  prd-both-files  claude claude-opus-5-5  cli 2  old a  new b  before 3/3  "
                  "after 2/3  NOT PROVED  $1\n")
tally = qk.full_tally([scratch / "full", ledger])
check("full runs", qk.full_count(tally, "prd-check-recheck", "", "claude"), (1, 2))
check("full one check", qk.full_count(tally, "prd-check-recheck", "names", "claude"), (2, 2))
check("full codex", qk.full_count(tally, "prd-check-recheck", "verdict pass", "codex"), (1, 1))
check("ledger", qk.full_count(tally, "prd-both-files", "", "claude"), (2, 3))
check("ledger has no checks", qk.full_count(tally, "prd-both-files", "verdict", "claude"), (0, 0))
check("agree", qk.agree((3, 3), (2, 3)), True)
check("disagree", qk.agree((3, 3), (0, 3)), False)
check("nothing to compare", qk.agree((3, 3), (0, 0)), None)

# --changed: the cases that read a file changed between two commits.
(repo / "roles" / "qa.md").write_text("# Role: qa\n")
git(repo, "add", "-A")
git(repo, "commit", "-qm", "three")
other = dict(case, name="qa-case", prompts="AGENTS.md roles/qa.md")
check("changed", qk.changed(repo, "HEAD~1", "HEAD", [case, other]), ["qa-case"])
check("changed since the first", qk.changed(repo, first, "HEAD", [case, other]), ["taste", "qa-case"])

# The summary: a side that did not answer every run it asked for is no result (exit 3), the comparison's sides and a
# record= case's too. The calls are stood in for in memory.
(repo / "pod.config").write_text("tier.claude.strong=m\nrole.review=strong high read 60\n")
(repo / "roles" / "review.md").write_text(qk.show(repo, first, "roles/review.md"))
git(repo, "add", "-A")
git(repo, "commit", "-qm", "four")
(scratch / "cases").mkdir()
(scratch / "cases" / "taste.txt").write_text(CASE)
(scratch / "cases" / "noted.txt").write_text(CASE.replace("why=Taste is not harm.", "why=Taste is not harm.\nrecord=Unsettled."))


called = []


def summary(args, answered_sides):
    """(exit, the summary's case lines) of a run whose calls answer only on answered_sides."""
    def call(self, job):
        case, provider, side, n, _ = job
        called.append(job)
        ok = side in answered_sides
        return self.done(dict(case=case["name"], provider=provider, model="m", effort="", side=side, run=n, cost=0.0,
                              seconds=0.0, status=("recorded" if case.get("record") else "pass") if ok else "none",
                              detail="later" if ok else "", why="" if ok else "no answer within 300 seconds"))
    saved = qk.KIT, qk.Runner.call, dict(qk.os.environ)
    qk.KIT, qk.Runner.call = repo, call
    qk.os.environ.update(QUICK_CASES=str(scratch / "cases"), QUICK_BIN="/bin/false", QUICK_LEDGER=str(scratch / "ledger.txt"))
    out = io.StringIO()
    try:
        with contextlib.redirect_stdout(out):
            code = qk.main(args + ["--runs", "1", "--provider", "claude", "--results", str(scratch / f"results{len(fails)}-{id(out)}")])
    finally:
        qk.KIT, qk.Runner.call = saved[:2]
        qk.os.environ.clear()
        qk.os.environ.update(saved[2])
    return code, [line.split(None, 3)[3] for line in out.getvalue().splitlines() if line.startswith("quick:   ")]


SWAP = ["--swap", "roles/review.md: Edit code.", "Edit only tests."]
check("every side answered", summary(["taste", "--prove"], ("as-is", "without")),
      (0, ["1/1  without 1/1  ALREADY HELD  (expected later|none)"]))
check("the without side unanswered", summary(["taste", "--prove"], ("as-is",)),
      (3, ["1/1  without 0/0 (1 no result)  (expected later|none)"]))
check("the swapped side unanswered", summary(["taste", *SWAP], ("as-is",)),
      (3, ["1/1  swapped 0/0 (1 no result)  (expected later|none)"]))
check("a record= case's without side unanswered", summary(["noted", "--prove"], ("as-is",)),
      (3, ["recorded later 1  without  (1 no result)  (record only, never graded; the case expects later|none)"]))
check("the as-is side unanswered", summary(["taste", "--prove"], ("without",))[0], 3)
# Each proof line names the commit the prompts came from.
proof = (scratch / "ledger.txt").read_text().splitlines()[0]
check("a proof line names its commit", proof.split("  ref ", 1)[1].split("  ", 1)[0], git(repo, "rev-parse", "--short", "HEAD").strip())
# A --full input that is missing or broken is refused before any call is made.
(scratch / "broken-full").mkdir()
(scratch / "broken-full" / "result.json").write_text("{not json")
for name, path in (("missing", scratch / "no-such-results"), ("broken", scratch / "broken-full")):
    called.clear()
    with contextlib.redirect_stderr(io.StringIO()):
        check(f"a {name} --full refused before any call", (summary(["taste", "--full", str(path)], ("as-is",)), len(called)),
              ((2, []), 0))

# Every committed case loads, its rule is in its file at HEAD exactly once, and its answer is one of its choices.
kit = here.parent.parent
for path in sorted((here / "cases").glob("*.txt")):
    try:
        qk.texts(kit, "HEAD", qk.load(path))
    except (ValueError, LookupError) as error:
        fails.append(f"{path.name}: {error}")

# Every full= names a role-eval case and, if it gives one, exactly one of that case's checks, by the names the full
# grader gives them: a selector that names none compares with nothing, silently.
spec = importlib.util.spec_from_file_location("grade", here.parent / "role-eval" / "grade.py")
gr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gr)


def check_names(full):
    if full.get("stops"):
        return [full["check"]]
    return ([f"verdict {full['verdict']}"] if full.get("verdict") else []) + [f"names {rx}" for rx in full["must"]] + [
        f"never {rx}" for rx in full["mustnot"]] + [f"{e.split(': ', 1)[0]} {kind} {e.split(': ', 1)[1]}" for kind in
                                                     ("has", "lacks", "keeps") for e in full[kind]]


for path in sorted((here / "cases").glob("*.txt")):
    quick = qk.load(path)
    if quick.get("full"):
        name, _, selector = quick["full"].partition(": ")
        names = check_names(gr.load(here.parent / "role-eval" / "cases" / name))
        check(f"{path.name}: full= names one check", sum(selector in n for n in names) if selector else 1, 1)
    # A situation never states a When: the guides rule out (a mockup difference is never `later`), and a date an
    # answer quotes as "today" is given in the situation, so a later run does not see a stale date.
    check(f"{path.name}: no mockup difference marked later", re.findall(r"(?im)^(?=.*mockup)(?=.*When:\W*later).*$", quick["situation"]), [])
    for day in re.findall(r"\((\d{4}-\d{2}-\d{2})\)", quick["question"]):
        if "today" in quick["situation"]:
            check(f"{path.name}: today's date is given", day in quick["situation"], True)
# github-name-taken cuts its whole rule: the sentence that spells out the answer goes too.
taken = qk.texts(kit, "HEAD", qk.load(here / "cases" / "github-name-taken.txt"), without=True)["guides/github.md"]
check("github-name-taken: cut, nothing says the name is taken", "already exists and is" in taken, False)

print("\n".join(fails) if fails else "test_quick: all checks pass")
raise SystemExit(1 if fails else 0)
