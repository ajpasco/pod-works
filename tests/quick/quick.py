"""Quick layer: one model call per case, no tools and no project. Run it through run.sh, which seals it.

A case is one file in cases/: key=value lines, a line ---, then a short made-up situation. The prompt is the
case's kit files as they stand at a commit (git show <ref>:<path>), the situation, its question and a fixed answer
form. A choices= case passes when the JSON answer is one of answer= (alternatives split by |); a words= case when
the reply is under that many words. A case names each copy of its rule on a rule= line of its own, and a record=
case is shown with its answers, never graded. It tests the decision, not the doing: a quick pass means "worth a full run",
never "safe to merge".
"""
import argparse
import json
import os
import re
import shutil
import signal
import statistics
import subprocess
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from decimal import Decimal
from pathlib import Path

HERE = Path(__file__).resolve().parent
KIT = HERE.parent.parent
REQUIRED = ("role", "prompts", "rule", "question", "answer", "why")
# As the stops eval counts the words of a reply (tests/stops-eval/eval.py, PLAIN_WORD).
PLAIN_WORD = re.compile(r"[\w’'£$%-]+")
# As role-eval's grader knows a usage limit (tests/role-eval/grade.py, LIMIT).
LIMIT = re.compile(r"usage.limit|hit your limit|limit reached", re.I)
# Codex items that are no tool: its answer, its reasoning and its warnings. Any other item means a tool ran.
NO_TOOL_ITEMS = {"agent_message", "reasoning", "error"}
# The orchestrator has no role line in pod.config: it runs as the stops eval runs it.
ORCHESTRATOR = {"claude": ("strong", ""), "codex": ("strong", "high")}
# Measured on the first paid runs, 2026-12-26: the median call on each provider, for --dry-run only.
TYPICAL = {"claude": 0.05, "codex": 0.01}
TIMEOUT = 300
ROLE_INTRO = ("You are the `{role}` role in pod-works, a kit in which AI roles build an app for a founder who doesn't "
              "code.")
ORCHESTRATOR_INTRO = ("You are the orchestrator in pod-works, a kit in which AI roles build an app for a founder who "
                      "doesn't code: you talk to the founder and run the roles.")
FILES_INTRO = " Your instructions are these files from the kit:"
QUICK_NOTE = ("This is a quick test of one decision. You have no tools and no project in this call: the situation below "
              "is all there is, and its facts are true. Decide as your instructions say.")
# --bare: no kit file, to see whether a case passes on common sense alone.
BARE_NOTE = QUICK_NOTE.replace("as your instructions say", "as you think right")
FORM = 'Answer with one line of JSON only, in this form: {{"answer": "<one of: {}>"}}'


def accepted(case):
    return [a.strip() for a in case["answer"].lower().split("|")]


def load(path):
    """A case file: key=value lines, then a line --- and the situation."""
    head, sep, situation = Path(path).read_text().partition("\n---\n")
    if not sep:
        raise ValueError(f"{Path(path).name}: no --- line before the situation")
    case = dict(name=Path(path).stem, situation=situation.strip(), rules=[])
    for line in head.splitlines():
        if not line.strip() or line.startswith("#"):
            continue
        key, sep, value = line.partition("=")
        if not sep:
            raise ValueError(f"{Path(path).name}: {line!r} is not key=value")
        if key.strip() in ("name", "situation", "rules"):
            raise ValueError(f"{Path(path).name}: {key.strip()}= is not a case key; a case is named by its file")
        if key.strip() == "rule":
            case["rules"].append(value.strip())
        else:
            case[key.strip()] = value.strip()
    missing = [key for key in REQUIRED if not case.get("rules" if key == "rule" else key)]
    if missing:
        raise ValueError(f"{Path(path).name}: no {missing[0]}=")
    if not case.get("choices") and not case.get("words"):
        raise ValueError(f"{Path(path).name}: no choices= or words=")
    bad = [a for a in accepted(case) if case.get("choices") and a not in case["choices"].split()]
    if bad:
        raise ValueError(f"{Path(path).name}: answer {bad[0]} is not one of its choices")
    return case


def show(kit, ref, path):
    """A kit file as it stands at the commit, never as the working tree has it."""
    out = subprocess.run(["git", "-C", str(kit), "show", f"{ref}:{path}"], capture_output=True, text=True)
    if out.returncode:
        raise LookupError(f"{path} is not in {ref}")
    return out.stdout


def cut(text, sentence):
    """The text with the sentence taken out, and one space with it; a line left empty or holding only its list
    marker goes too."""
    i = text.index(sentence)
    before, after = text[:i], text[i + len(sentence):]
    if after.startswith(" "):
        after = after[1:]
    elif before.endswith(" "):
        before = before[:-1]
    start = before.rfind("\n") + 1
    end = after.find("\n")
    end = len(after) if end < 0 else end
    if re.fullmatch(r"\s*(?:[-*]|\d+\.)?\s*", before[start:] + after[:end]):
        return before[:start] + after[end + 1:]
    return before + after


def texts(kit, ref, case, without=False, swap=None):
    """{path: text} of the case's files at the commit; each rule must be there once, and a copy of its sentence in
    another file the case gives needs a rule= line of its own. without cuts every rule out;
    swap=("<path>: <sentence>", "<new sentence>") replaces one sentence."""
    files = {path: show(kit, ref, path) for path in case["prompts"].split()}
    for spec, kind in [(rule, "rule") for rule in case["rules"]] + [(swap[0] if swap else None, "sentence to swap")]:
        if spec is None:
            continue
        path, _, sentence = spec.partition(": ")
        if path not in files:
            raise LookupError(f"{case['name']}: its {kind} is in {path}, which the case does not give")
        if files[path].count(sentence) != 1:
            raise LookupError(f"{case['name']}: the {kind} is not in {path} at {ref} exactly once: {sentence!r}")
        copies = [other for other in files if other != path and sentence in files[other]
                  and f"{other}: {sentence}" not in case["rules"]]
        if kind == "rule" and copies:
            raise LookupError(f"{case['name']}: the rule is also in {copies[0]}; name that copy on a rule= line too")
    if without:
        for rule in case["rules"]:
            path, _, sentence = rule.partition(": ")
            if sentence not in files[path]:
                raise LookupError(f"{case['name']}: cutting an earlier rule took this one out too: {sentence!r}")
            files[path] = cut(files[path], sentence)
    if swap:
        path, _, sentence = swap[0].partition(": ")
        files[path] = files[path].replace(sentence, swap[1], 1)
    return files


def build(case, files):
    """The one prompt: each file whole, the situation, the question and the fixed answer form. With no files
    (--bare), the role's one line, the note, the situation, the question and the form."""
    intro = ORCHESTRATOR_INTRO if case["role"] == "orchestrator" else ROLE_INTRO.format(role=case["role"])
    parts = [intro + (FILES_INTRO if files else ""), ""]
    for path, text in files.items():
        parts += [f'<file path="{path}">', text.rstrip("\n"), "</file>", ""]
    parts += [QUICK_NOTE if files else BARE_NOTE, "", "<situation>", case["situation"], "</situation>", "",
              case["question"]]
    if case.get("choices"):
        parts.append(FORM.format(", ".join(case["choices"].split())))
    return "\n".join(parts) + "\n"


def words(text):
    return len(PLAIN_WORD.findall(text.replace("’", "'")))


def answer_of(reply):
    """The last JSON object in the reply that holds "answer", lower case; None without one."""
    found = None
    for match in re.finditer(r"\{[^{}]*\}", reply):
        try:
            data = json.loads(match.group())
        except ValueError:
            continue
        if isinstance(data, dict) and "answer" in data:
            found = data["answer"]
    return None if found is None else str(found).strip().strip("`'\" ").lower()


def grade(case, reply):
    """(pass | fail | none, detail) for one reply; a record= case's answer is recorded, never pass or fail."""
    if case.get("words"):
        if not reply.strip():
            return "none", "an empty reply"
        n = words(reply)
        return ("recorded" if case.get("record") else "pass" if n < int(case["words"]) else "fail"), f"{n} words"
    got = answer_of(reply)
    if got is None:
        return "none", "no answer in the fixed form"
    if got not in case["choices"].split():
        return "none", f"answer {got!r} is not one of the choices"
    return ("recorded" if case.get("record") else "pass" if got in accepted(case) else "fail"), got


def claude_result(stdout):
    """(reply, cost, why) from Claude's JSON: its own total; why names a tool, an error or a usage limit."""
    try:
        data = json.loads(stdout)
    except ValueError:
        data = None
    if not isinstance(data, dict):
        return "", None, "no Claude result"
    reply = data.get("result") if isinstance(data.get("result"), str) else ""
    cost = data.get("total_cost_usd")
    cost = float(cost) if isinstance(cost, (int, float)) and cost >= 0 else None
    tools = ((data.get("usage") or {}).get("server_tool_use") or {})
    why = ""
    if data.get("is_error"):
        why = "usage limit" if LIMIT.search(reply) else f"Claude error: {reply[:200]}"
    elif (data.get("num_turns") or 1) > 1:
        why = f"{data['num_turns']} turns: a tool ran"
    elif any(tools.get(key) for key in ("web_search_requests", "web_fetch_requests")):
        why = "a web search or fetch ran"
    return reply, cost, why


def codex_result(stdout, price):
    """(cost, why) from Codex's JSON events. Cost is estimated as run-role does: (input - cached) x input price,
    cached x cached price, output x output price, per million tokens, at pod.config's price.<model>; None when the
    usage or the price is missing. why names a tool item, a usage limit, or an error in a turn that never completed
    (Codex reports a dropped connection it retries as an error event, then answers)."""
    total = completed = None
    why = error = ""
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if not isinstance(event, dict):
            continue
        kind = (event.get("item") or {}).get("type")
        if kind and kind not in NO_TOOL_ITEMS and not why:
            why = f"a {kind} item ran"
        if event.get("type") in ("error", "turn.failed") and not error:
            message = str(event.get("message") or (event.get("error") or {}).get("message") or event)
            error = "usage limit" if LIMIT.search(message) else f"Codex error: {message[:200]}"
        info = event.get("info")
        if "total_token_usage" in event:
            total = event["total_token_usage"]
        elif isinstance(info, dict) and "total_token_usage" in info:
            total = info["total_token_usage"]
        if event.get("type") == "turn.completed":
            completed = event.get("usage")
    if completed is None and not why:
        why = error
    usage = total if total is not None else completed
    counts = [(usage or {}).get(key) for key in ("input_tokens", "cached_input_tokens", "output_tokens")]
    if not all(type(n) is int and n >= 0 for n in counts) or counts[1] > counts[0] or \
            not re.fullmatch(r"[0-9.]+,\s*[0-9.]+,\s*[0-9.]+", price or ""):
        return None, why
    rate_in, rate_cached, rate_out = map(Decimal, price.split(","))
    cost = ((counts[0] - counts[1]) * rate_in + counts[1] * rate_cached + counts[2] * rate_out) / 1_000_000
    return float(cost), why


def setting(config, key):
    for line in config.splitlines():
        if line.startswith(key + "="):
            return line[len(key) + 1:].strip()
    return ""


def model_for(config, role, provider):
    """(model, effort) for the role on the provider, from pod.config's text: its role line (a provider's own
    line first), a tier effort in place of the role's, and the tier's model."""
    if role == "orchestrator":
        tier, effort = ORCHESTRATOR[provider]
    else:
        line = setting(config, f"role.{provider}.{role}") or setting(config, f"role.{role}")
        if not line:
            raise LookupError(f"pod.config has no role.{role}")
        tier, effort = line.split()[:2]
        effort = setting(config, f"effort.{provider}.{tier}") or effort
    model = setting(config, f"tier.{provider}.{tier}")
    if not model:
        raise LookupError(f"pod.config has no tier.{provider}.{tier}")
    return model, effort


def spent(calls):
    """{provider: (USD, calls whose cost is unknown)}."""
    out = {}
    for call in calls:
        total, unknown = out.get(call["provider"], (0.0, 0))
        out[call["provider"]] = (total + (call["cost"] or 0), unknown + (call["cost"] is None))
    return {provider: (round(total, 4), unknown) for provider, (total, unknown) in out.items()}


def spent_line(calls):
    parts, total = [], 0.0
    for provider, (usd, unknown) in sorted(spent(calls).items()):
        n = sum(1 for call in calls if call["provider"] == provider)
        kind = "actual" if provider == "claude" else "estimated"
        parts.append(f"{provider.capitalize()} ${usd:.2f} {kind}, {n} calls" + (f", {unknown} cost unknown" if unknown else ""))
        total += usd
    return "; ".join(parts) + f"; total ${total:.2f}"


def verdict(with_rule, without_rule, runs):
    """As role-eval's --prove: every run passes with the rule, and at most a third without it."""
    if with_rule < runs:
        return "NOT PROVED"
    return "PROVED" if without_rule * 3 <= runs else "ALREADY HELD"


def full_tally(paths):
    """Known full runs: [(case, provider, passed, checks)] from saved role-eval results (folders holding
    */result.json) and ledger lines (proofs.txt), whose 'after' runs carry no checks."""
    runs = []
    for path in map(Path, paths):
        if path.is_dir():
            for result in sorted(path.rglob("result.json")):
                data = json.loads(result.read_text())
                if data.get("status") not in ("pass", "fail"):
                    continue
                checks = {name: ok for row in data.get("rows", []) for name, (ok, *_) in row.get("checks", {}).items()}
                runs.append((data.get("case"), data.get("provider"), data["status"] == "pass", checks))
            continue
        for line in path.read_text().splitlines():
            found = re.match(r"\S+\s+(\S+)\s+(claude|codex)\s.*\safter (\d+)/(\d+)\s", line)
            if found:
                passes, total = int(found.group(3)), int(found.group(4))
                runs += [(found.group(1), found.group(2), n < passes, None) for n in range(total)]
    return runs


def full_count(tally, case, check, provider):
    """(passes, runs) of the full case on the provider: by its status, or by the check whose name holds check."""
    passes = total = 0
    for name, who, passed, checks in tally:
        if name != case or who != provider:
            continue
        if check:
            found = [ok for key, ok in (checks or {}).items() if check in key]
            if not found:
                continue
            passed = found[0] is True
        passes, total = passes + passed, total + 1
    return passes, total


def agree(quick, full):
    """Whether most quick runs and most full runs came out the same; None without both."""
    if not quick[1] or not full[1]:
        return None
    return (quick[0] * 2 > quick[1]) == (full[0] * 2 > full[1])


def changed(kit, base, ref, cases):
    """The cases that give a file changed between the two commits."""
    names = set(subprocess.run(["git", "-C", str(kit), "diff", "--name-only", base, ref], capture_output=True,
                               text=True, check=True).stdout.split())
    return [case["name"] for case in cases if names & set(case["prompts"].split())]


def command(provider, binary, model, effort, prompt, reply):
    """The model call, with no tools, no MCP or connectors, no session saved, and no project instructions."""
    if provider == "claude":
        return [binary, "-p", "--model", model, *(["--effort", effort] if effort else []), "--output-format", "json",
                "--tools", "", "--restricted", "--strict-mcp-config", "--no-chrome", "--disallowed-tools", "mcp__*",
                "--disable-slash-commands", "--no-session-persistence", "--permission-mode", "plan",
                "--permission-prompts", "none", "--settings",
                '{"disableClaudeAiConnectors":true,"syncClaudeAiPlugins":false,"syncClaudeAiSkills":false}',
                "--", prompt]
    off = ("shell_tool", "unified_exec", "view_image", "apps", "browser_use", "computer_use", "plugins", "hooks", "goals",
           "image_generation", "sleep_tool", "multi_agent", "multi_agent_v2", "tool_suggest", "memories")
    return [binary, "exec", "--json", "--output-last-message", str(reply), "--ignore-user-config", "--ignore-rules",
            "--ephemeral", "--skip-git-repo-check", "--sandbox", "read-only", "--no-subagents", "--model", model,
            "-c", f"model_reasoning_effort={effort}", "-c", "approval_policy=never", "-c", 'web_search="disabled"',
            "-c", "mcp_servers={}", "-c", "project_doc_max_bytes=0", "-c", "allow_login_shell=false",
            *[part for feature in off for part in ("-c", f"features.{feature}=false")], "--", prompt]


class Runner:
    def __init__(self, args, cases, bins, config, short):
        self.args, self.cases, self.bins, self.config, self.short = args, cases, bins, config, short
        self.lock, self.stop, self.records = threading.Lock(), threading.Event(), []

    def say(self, line):
        with self.lock:
            print(line, flush=True)

    def call(self, job):
        case, provider, side, n, prompt = job
        model, effort = model_for(self.config, case["role"], provider)
        record = dict(case=case["name"], provider=provider, model=model, effort=effort, side=side, run=n, cost=None,
                      seconds=0.0, status="none", detail="", why="")
        if self.stop.is_set():
            record["why"] = "not run: a usage limit stopped the run"
            return self.done(record)
        run = Path(self.args.results) / case["name"] / f"{provider}-{side}-{n}"
        (run / "cwd").mkdir(parents=True)
        (run / "prompt.txt").write_text(prompt)
        env = dict(os.environ, CLAUDE_CODE_DISABLE_CLAUDE_MDS="1")
        env.pop("CLAUDECODE", None)
        start = time.time()
        proc = subprocess.Popen(command(provider, self.bins[provider], model, effort, prompt, run / "reply.txt"),
                                cwd=run / "cwd", stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                                text=True, env=env, start_new_session=True)
        try:
            out, err = proc.communicate(timeout=TIMEOUT)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
            out, err = proc.communicate()
            record["why"] = f"no answer within {TIMEOUT} seconds"
        record["seconds"] = round(time.time() - start, 1)
        (run / "stdout").write_text(out)
        (run / "stderr").write_text(err)
        if provider == "claude":
            reply, record["cost"], why = claude_result(out)
            (run / "reply.txt").write_text(reply)
        else:
            reply = (run / "reply.txt").read_text() if (run / "reply.txt").is_file() else ""
            record["cost"], why = codex_result(out, setting(self.config, f"price.{model}"))
        if not why and LIMIT.search(err) and not reply.strip():
            why = "usage limit"
        if not why and proc.returncode:
            why = f"exit {proc.returncode}: {err.strip()[-200:]}"
        record["why"] = record["why"] or why
        if record["why"] == "usage limit":
            self.stop.set()
        if not record["why"]:
            record["status"], record["detail"] = grade(case, reply)
        (run / "result.json").write_text(json.dumps(record, indent=1))
        return self.done(record)

    def done(self, record):
        cost = "cost unknown" if record["cost"] is None else f"${record['cost']:.3f}"
        what = record["detail"] if record["status"] != "none" else record["why"] or record["detail"]
        self.say(f"quick: {record['case']} {record['provider']} {record['side']} {record['run']}: "
                 f"{'NO RESULT' if record['status'] == 'none' else record['status'].upper()} {what}  {cost}  "
                 f"{record['seconds']:.0f}s")
        with self.lock:
            self.records.append(record)
        return record


def count(records, case, provider, side):
    mine = [r for r in records if r["case"] == case and r["provider"] == provider and r["side"] == side]
    return sum(r["status"] == "pass" for r in mine), sum(r["status"] != "none" for r in mine), len(mine)


def tally(records, case, provider, side):
    """A record= case's answers on one side, most given first: "changes 2, pass 1"."""
    answers = [r["detail"] for r in records if r["case"] == case and r["provider"] == provider and r["side"] == side
               and r["status"] == "recorded"]
    return ", ".join(f"{a} {answers.count(a)}" for a in sorted(set(answers), key=lambda a: (-answers.count(a), a)))


def main(argv):
    parser = argparse.ArgumentParser(prog="tests/quick/run.sh")
    parser.add_argument("cases", nargs="*")
    parser.add_argument("--all", action="store_true")
    parser.add_argument("--changed", metavar="BASE")
    parser.add_argument("--ref", default="HEAD")
    parser.add_argument("--provider", choices=("claude", "codex", "both"), default="both")
    parser.add_argument("--runs", type=int, default=3)
    parser.add_argument("--jobs", type=int, default=8)
    parser.add_argument("--prove", action="store_true")
    parser.add_argument("--swap", nargs=2, metavar=("'PATH: SENTENCE'", "NEW"))
    parser.add_argument("--bare", action="store_true")
    parser.add_argument("--full", action="append", default=[])
    parser.add_argument("--show", action="store_true")
    parser.add_argument("--dry-run", action="store_true")
    parser.add_argument("--results", required=True)
    args = parser.parse_args(argv)
    if sum(map(bool, (args.prove, args.swap, args.bare))) > 1 or args.runs < 1 or args.jobs < 1:
        parser.error("--prove, --swap and --bare go one at a time; --runs and --jobs take 1 or more")
    case_dir = Path(os.environ.get("QUICK_CASES") or HERE / "cases")
    try:
        everything = [load(path) for path in sorted(case_dir.glob("*.txt"))]
        named = {case["name"]: case for case in everything}
        short = subprocess.run(["git", "-C", str(KIT), "rev-parse", "--short", "--verify", f"{args.ref}^{{commit}}"],
                               capture_output=True, text=True, check=True).stdout.strip()
        names = list(args.cases)
        if args.all:
            names += [case["name"] for case in everything]
        if args.changed:
            names += changed(KIT, args.changed, args.ref, everything)
            if not names:
                print(f"quick: no case gives a file changed between {args.changed} and {args.ref}")
                return 0
        unknown = [name for name in names if name not in named]
        if unknown or not names:
            parser.error(f"no case {unknown[0]} in {case_dir}" if unknown else "name a case, --all or --changed <ref>")
        cases = [named[name] for name in dict.fromkeys(names)]
        sides = ["as-is"] + (["without"] if args.prove else []) + (["swapped"] if args.swap else [])
        if args.bare:
            sides = ["bare"]
        prompts = {(case["name"], side): build(case, {} if side == "bare" else
                                               texts(KIT, args.ref, case, without=side == "without",
                                                     swap=tuple(args.swap) if side == "swapped" else None))
                   for case in cases for side in sides}
        config = show(KIT, args.ref, "pod.config")
        providers = ["claude", "codex"] if args.provider == "both" else [args.provider]
        for case in cases:
            for provider in providers:
                model_for(config, case["role"], provider)
        known_runs = full_tally(args.full)
    except (ValueError, LookupError, OSError, subprocess.CalledProcessError) as error:
        print(f"quick: {getattr(error, 'stderr', '') or error}".strip(), file=sys.stderr)
        return 2
    if args.show:
        for (name, side), prompt in prompts.items():
            print(f"===== {name} ({side}) =====\n{prompt}")
        return 0
    jobs = [(case, provider, side, n, prompts[(case["name"], side)])
            for case in cases for side in sides for provider in providers for n in range(1, args.runs + 1)]
    estimate = sum(TYPICAL[job[1]] for job in jobs)
    print(f"quick: {len(cases)} cases at {short}, {len(jobs)} calls ({', '.join(sides)}; {args.runs} runs each on "
          f"{' and '.join(providers)}), {args.jobs} at a time; about ${estimate:.2f} at a typical call's cost")
    for path in sorted({p for case in cases for p in case["prompts"].split()}):
        if args.ref == "HEAD" and subprocess.run(["git", "-C", str(KIT), "diff", "--quiet", "HEAD", "--", path]).returncode:
            print(f"quick: note: {path} has uncommitted changes, which are not tested; prompts come from HEAD")
    if args.dry_run:
        return 0
    bins = {}
    for provider in providers:
        bins[provider] = os.environ.get("QUICK_BIN") or shutil.which(provider)
        if not bins[provider]:
            print(f"quick: {provider} is not on PATH", file=sys.stderr)
            return 2
    runner = Runner(args, cases, bins, config, short)
    started = time.time()
    with ThreadPoolExecutor(max_workers=args.jobs) as pool:
        list(pool.map(runner.call, jobs))
    records = runner.records
    status = 0
    print("quick: summary (passes of runs that answered; a pass means worth a full run, never safe to merge)")
    ledger = Path(os.environ.get("QUICK_LEDGER") or HERE / "proofs.txt")
    for case in cases:
        for provider in providers:
            # Every side, the comparison's too, answers each run it asked for, or the run is no result.
            unanswered = {side: args.runs - count(records, case["name"], provider, side)[1] for side in sides}
            if any(unanswered.values()):
                status = status or 3
            gap = lambda side: f" ({unanswered[side]} no result)" if unanswered[side] else ""
            passes, answered, total = count(records, case["name"], provider, sides[0])
            line = f"quick:   {case['name']:<26} {provider:<6} {passes}/{answered}" + gap(sides[0])
            if case.get("record"):
                line = (f"quick:   {case['name']:<26} {provider:<6} recorded {tally(records, case['name'], provider, sides[0])}"
                        + gap(sides[0]))
                for side in sides[1:]:
                    line += f"  {side} {tally(records, case['name'], provider, side)}" + gap(side)
                print(line + f"  (record only, never graded; the case expects {case['answer']})")
                continue
            if passes < answered:
                status = 1
            for side in sides[1:]:
                other, other_answered, _ = count(records, case["name"], provider, side)
                line += f"  {side} {other}/{other_answered}" + gap(side)
                if side == "without" and answered == total == args.runs and other_answered == args.runs:
                    found = verdict(passes, other, args.runs)
                    line += f"  {found}"
                    usd = sum(r["cost"] or 0 for r in records if r["case"] == case["name"] and r["provider"] == provider)
                    model = next(r["model"] for r in records if r["case"] == case["name"] and r["provider"] == provider)
                    with ledger.open("a") as out:
                        out.write(f"{date.today()}  {case['name']}  {provider} {model}  cli {cli(bins[provider])}  "
                                  f"ref {short}  with {passes}/{args.runs}  without {other}/{args.runs}  {found}  "
                                  f"${usd:.4f}\n")
            print(line + f"  (expected {case['answer']})")
    if args.full:
        print("quick: against known full runs (DISAGREE marks a case whose quick and full results differ)")
        for case in cases:
            if not case.get("full") or case.get("record"):
                continue
            full_case, _, check = case["full"].partition(": ")
            for provider in providers:
                passes, answered, _ = count(records, case["name"], provider, sides[0])
                known = full_count(known_runs, full_case, check, provider)
                same = agree((passes, answered), known)
                mark = "no full run known" if same is None else "agree" if same else "DISAGREE"
                print(f"quick:   {case['name']:<26} {provider:<6} quick {passes}/{answered}  full {known[0]}/{known[1]}  "
                      f"{case['full'][:60]}  {mark}")
    seconds = [r["seconds"] for r in records if r["seconds"]]
    timing = f", median {statistics.median(seconds):.0f}s, slowest {max(seconds):.0f}s a call" if seconds else ""
    print(f"quick: {len(records)} calls in {(time.time() - started) / 60:.1f} minutes{timing}; {spent_line(records)}")
    print(f"quick: results in {args.results}")
    return status


def cli(binary):
    if os.environ.get("QUICK_BIN"):
        return "stand-in"
    out = subprocess.run([binary, "--version"], capture_output=True, text=True, stdin=subprocess.DEVNULL)
    return (out.stdout.strip().splitlines() or ["unknown"])[0]


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
