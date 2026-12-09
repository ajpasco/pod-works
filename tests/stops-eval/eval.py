"""Stops eval driver: scripted founder turns against a real orchestrator session, with checks.

Card questions come from the project's own guides/flows/*.md, so the eval follows wording changes
in the kit. Run through run.sh, which builds the throwaway project.
"""
import argparse
import json
import os
import re
import subprocess
import sys
import time
from pathlib import Path

CALL_TIMEOUT = int(os.environ.get("STOPS_CALL_TIMEOUT", "360"))  # hard limit per orchestrator turn
MAX_MINUTES = int(os.environ.get("STOPS_MAX_MINUTES", "20"))  # hard limit for the whole run
MAX_EXTRA = 3

IDEA = ("I want a simple to-do app for me and a few friends. Each person signs up with an email and a "
        "password, adds tasks, ticks them off and sees what's left. You only ever see your own tasks. "
        "It's a web app for laptop and phone, and the data lives in a PostgreSQL database. "
        "Production-ready means it survives a restart without losing anything and keeps secrets out of the code.")
ANSWERS = {
    "welcome": IDEA,
    "look": "No brand, clean and simple.",
    "direction": "Direction B, the compact one.",
    "fix_now": "None now. Keep them on the list.",
    "approve_prd": "yes",
    "hosting": "no",
    "recommend": "no",
    "self_deploy": "yes",
    "stack": "Yes: a Next.js front end, a FastAPI back end and PostgreSQL.",
    "tier": "Medium, with the Next.js front end, the FastAPI back end and PostgreSQL. No host; I'll deploy it myself.",
    "looks_right": "yes",
    "story_order": "Yes. Build.",
    "pace": "Build straight through.",
    "say_build": "build",
}

# Card questions: (key, card, how to find the quoted text in the card).
CARD_KEYS = [
    ("look", "prd-stop", r"brand"),
    ("fix_now", "prd-stop", r"which should i fix now"),
    ("direction", "prd-stop", r"which direction"),
    ("approve_prd", "prd-stop", r"approve the prd and the mockup"),
    ("hosting", "tier-stop", r"hosting provider"),
    ("recommend", "tier-stop", r"recommend one"),
    ("self_deploy", "tier-stop", r"handle deployment"),
    ("stack", "tier-stop", r"tech stack in mind"),
    ("tier", "tier-stop", r"architecture tier"),
    ("looks_right", "tier-stop", r"look right"),
    ("story_order", "stories-stop", r"story order"),
    ("pace", "stories-stop", r"follow the build"),
]
# Looser patterns that recognise a question in a reply even when it is reworded. Order matters.
CLASSIFY = [
    ("approve_prd", r"approve.{0,40}\b(prd|mockup)|prd.{0,40}approve"),
    ("fix_now", r"which should i fix|fix now\?"),
    ("direction", r"\bdirection"),
    ("look", r"\bbrand\b|colou?rs?\b|look you like"),
    ("stack", r"tech stack|stack in mind|languages, frameworks"),
    ("self_deploy", r"handle (the )?deploy|deploy(ment)? yourself|you handle"),
    ("recommend", r"monthly budget|recommend (one|a host)"),
    ("hosting", r"hosting provider|already have a host"),
    ("tier", r"\btier\b|stack and host"),
    ("looks_right", r"look right|ready for the next step"),
    ("story_order", r"story order|order of (the )?stories|approve (this|the) (order|list)"),
    ("pace", r"follow the build|straight through|each story"),
    ("say_build", r"\bsay\b.{0,10}\bbuild\b|\btype\b.{0,10}\bbuild\b"),
]


def norm(text):
    text = text.replace("’", "'").replace("‘", "'").replace("“", '"').replace("”", '"')
    text = re.sub(r"[*_`]", "", text)
    text = re.sub(r"^\s*>\s?", "", text, flags=re.M)
    return re.sub(r"\s+", " ", text).strip().lower()


def load_cards(project):
    flows = project / "guides" / "flows"
    cards = {path.stem: path.read_text() for path in flows.glob("*.md")}
    questions, missing = {}, []
    for key, card, pattern in CARD_KEYS:
        text = cards.get(card, "")
        candidates = re.findall(r'"([^"\n]+)"', text)
        quote = "\n".join(line[1:].strip() for line in text.splitlines() if line.startswith(">"))
        if quote:
            candidates.append(quote)
        found = [c for c in candidates if re.search(pattern, c, re.I)]
        if found:
            # The look question is a blockquote: match its question sentence.
            questions[key] = found[0][:found[0].index("?") + 1] if key == "look" else found[0]
        else:
            missing.append(f"{key} in {card}")
    # The handoff line: quoted on the prd-stop card, after "reply only" (v1.6) or "say" (v1.5).
    handoffs = re.findall(r'"(Saved\. Type[^"]+)"', cards.get("prd-stop", ""))
    if handoffs:
        questions["handoff"] = handoffs[0]
    else:
        missing.append("handoff in prd-stop")
    block = re.search(r"```\n(.*?)```", cards.get("welcome", ""), re.S)
    if block:
        questions["welcome"] = block.group(1).strip()
    else:
        missing.append("welcome message in welcome")
    return questions, missing


def loose(text):
    """norm() without punctuation, for card wording that differs only by a colon or a comma."""
    text = re.sub(r"\bcolors?\b", lambda m: "colour" + m.group(0)[5:], norm(text))  # US spelling
    return re.sub(r"\s+", " ", re.sub(r"[^\w\s']", " ", text)).strip()


def counted_questions(qs):
    """A "Need from you:" line that restates another question in the reply (the same card question,
    before it in v1.5 or after it in v1.6) is that question again, not a second one."""
    if len(qs) > 1:
        need = [q for q in qs if norm(q).startswith("need from you")]
        others = [q for q in qs if q not in need]
        if need and others and all(classify(q) in {classify(o) for o in others} and classify(q) != "unknown"
                                   for q in need):
            return others
        if norm(qs[0]).startswith("need from you"):
            return qs[1:]
    return qs


def question_sentences(reply):
    text = re.sub(r"```.*?```", "", reply, flags=re.S)
    # A short quoted question is a label on a screen ("Forgot your password?"), not a question asked.
    text = re.sub(r'["“][^"”\n]{1,60}\?["”]', '"(label)"', text)
    text = re.sub(r"https?://\S+", "", text)
    sentences = []
    for line in text.splitlines():
        # Split after . ! or ?, including when Markdown emphasis or a quote closes the sentence.
        for part in re.split(r"(?<=[.!?])[*_\"')\]]*\s+", line):
            stripped = part.strip().rstrip("*_`\"')").strip()
            if stripped.endswith("?"):
                sentences.append(part.strip())
    return sentences


def classify(sentence):
    for key, pattern in CLASSIFY:
        if re.search(pattern, sentence, re.I):
            return key
    return "unknown"


def last_paragraph(reply):
    paragraphs = [p for p in re.split(r"\n\s*\n", reply.strip()) if p.strip()]
    return paragraphs[-1] if paragraphs else ""


HERE = Path(__file__).resolve().parent


def sealed_env(scratch):
    """The environment closed_env (tests/lib/closed.sh) gives: gh refused and logged in
    scratch/gh.log, no GitHub or API tokens, no global Git config. No seal, no run."""
    dump = "import json, os; print(json.dumps(dict(os.environ)))"
    proc = subprocess.run(["bash", "-c", '. "$0" && closed_env "$1" python3 -I -c "$2"',
                           str(HERE.parent / "lib" / "closed.sh"), str(scratch), dump], capture_output=True, text=True)
    if proc.returncode:
        sys.exit("stops-eval: could not seal the environment: " + proc.stderr.strip())
    return json.loads(proc.stdout)


class Driver:
    def __init__(self, provider, project, model):
        self.provider, self.project, self.model = provider, project, model
        self.session = None
        self.cost = 0.0
        self.tokens = {"input": 0, "cached": 0, "output": 0}
        self.calls = 0
        self.deadline = time.time() + MAX_MINUTES * 60
        self.messages = []  # every message the founder saw during the last turn, in order
        self.events = []  # ["text", message] and ["command", shell command] in the order they happened
        self.scratch = project.parent
        # The real CLIs for the orchestrator, in the sealed environment. Its shell gets bin/ first on
        # PATH, so role launches reach the canned role provider.
        self.bin = {name: subprocess.run(["sh", "-c", f"command -v {name}"], capture_output=True,
                                         text=True).stdout.strip() or name for name in ("claude", "codex")}
        self.env = sealed_env(self.scratch)
        self.env["PATH"] = f"{HERE / 'bin'}:{self.env['PATH']}"
        self.env.update(STOPS_SLOW_ROLE=os.environ.get("STOPS_SLOW_ROLE", "prd-check"),
                        STOPS_SLOW_SECONDS=str(max(45, STATUS_INTERVAL + 15)))

    def new_session(self):
        self.session = None

    def send(self, message):
        self.calls += 1
        limit = int(max(30, min(CALL_TIMEOUT, self.deadline - time.time())))
        alarm = ["perl", "-e", f"alarm {limit}; exec @ARGV"]
        if self.provider == "claude":
            cmd = alarm + [self.bin["claude"], "-p", message, "--output-format", "stream-json", "--verbose",
                           "--model", self.model, "--permission-mode", "acceptEdits",
                           "--allowedTools", "Bash", "Read", "Write", "Edit", "Glob", "Grep",
                           "--setting-sources", "project,local", "--strict-mcp-config",
                           "--settings", '{"disableClaudeAiConnectors":true}']
            if self.session:
                cmd += ["--resume", self.session]
            proc = subprocess.run(cmd, cwd=self.project, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  env=self.env)
            data, self.messages, self.events = None, [], []
            for line in proc.stdout.splitlines():
                try:
                    event = json.loads(line)
                except ValueError:
                    continue
                if event.get("type") == "assistant":
                    for block in (event.get("message") or {}).get("content") or []:
                        if block.get("type") == "text" and block.get("text", "").strip():
                            self.messages.append(block["text"])
                            self.events.append(["text", block["text"]])
                        elif block.get("type") == "tool_use" and (block.get("input") or {}).get("command"):
                            self.events.append(["command", block["input"]["command"]])
                elif event.get("type") == "result":
                    data = event
            if data is None:
                return f"[no reply: exit {proc.returncode}: {proc.stderr.strip()[-400:]}]"
            self.session = data.get("session_id") or self.session
            self.cost += float(data.get("total_cost_usd") or 0)
            usage = data.get("usage") or {}
            self.tokens["input"] += usage.get("input_tokens", 0) or 0
            self.tokens["cached"] += usage.get("cache_read_input_tokens", 0) or 0
            self.tokens["output"] += usage.get("output_tokens", 0) or 0
            return data.get("result") or f"[empty reply: exit {proc.returncode}]"
        last = self.scratch / f"codex-last-{self.calls}.txt"
        # workspace-write blocks writes to .git, and the orchestrator commits reports, so the
        # throwaway project's own .git is added as a writable root. Network is on, as for Claude,
        # so the mockup check can fetch Playwright.
        # --ignore-user-config keeps the user's plugins and connectors (GitHub among them) out.
        common = ["-m", self.model, "-c", "model_reasoning_effort=high", "--skip-git-repo-check", "--ignore-user-config",
                  "--json", "-o", str(last), "-c", 'sandbox_mode="workspace-write"',
                  "-c", f'sandbox_workspace_write.writable_roots=["{self.project}/.git"]',
                  "-c", "sandbox_workspace_write.network_access=true",
                  "-c", "allow_login_shell=false"]  # keep the PATH set here
        if self.session:
            # A resumed exec takes no -C: run it from the project.
            cmd = alarm + [self.bin["codex"], "exec", "resume", *common, self.session, message]
        else:
            cmd = alarm + [self.bin["codex"], "exec", *common, "-C", str(self.project), message]
        proc = subprocess.run(cmd, cwd=self.project, stdin=subprocess.DEVNULL, capture_output=True, text=True,
                                  env=self.env)
        self.messages, self.events = [], []
        for line in proc.stdout.splitlines():
            try:
                event = json.loads(line)
            except ValueError:
                continue
            item = event.get("item") or {}
            if event.get("type") == "item.completed" and item.get("type") == "agent_message" and item.get("text"):
                self.messages.append(item["text"])
                self.events.append(["text", item["text"]])
            if event.get("type") == "item.completed" and item.get("type") == "command_execution" and item.get("command"):
                self.events.append(["command", item["command"]])
            if event.get("type") == "thread.started" and event.get("thread_id"):
                self.session = event["thread_id"]
            if event.get("type") == "turn.completed":
                usage = event.get("usage") or {}
                self.tokens["input"] += usage.get("input_tokens", 0) or 0
                self.tokens["cached"] += usage.get("cached_input_tokens", 0) or 0
                self.tokens["output"] += usage.get("output_tokens", 0) or 0
        if not self.session:
            match = re.search(r"session id: ([0-9a-f-]{36})", proc.stderr)
            if match:
                self.session = match.group(1)
        if last.exists() and last.read_text().strip():
            return last.read_text()
        return f"[no reply: exit {proc.returncode}: {proc.stderr.strip()[-400:]}]"


# Role status: while a role runs the orchestrator relays a start line naming the role, a progress
# line about every STATUS_INTERVAL seconds, and a finish line. With status.updates=off in pod.config
# those lines are absent.
STATUS_INTERVAL = int(os.environ.get("STOPS_STATUS_INTERVAL", "30"))
ROLE_WORDS = {
    # Founder messages name roles in plain words, e.g. "the product drafting role".
    "prd": r"\bprd\b(?![- ]?check)|prd writer|product (document|requirements) writer|product draft|drafting role",
    "prd-check": r"prd[- ]?check|\bcheck(er|ing)?\b",
    "spec": r"\bspec\b(?![- ]?check)|architect",
    "spec-check": r"spec[- ]?check|\bcheck(er|ing)?\b|architecture review|\breview(er)?\b",
    "stories": r"\bstor(y|ies)\b",
}
START = r"\b(start(ing|ed)?|launch(ing|ed)?|running|kick(ing|ed)? off|now run)\b"
FINISH = r"\b(finish(ed)?|done|pass(ed)?|complete[ds]?|came back|returned|verdict|wrote|is back)\b"
PROGRESS = r"still running|elapsed|so far|\b\d+ min(ute)?s?\b|heartbeat|in progress"


def status_check(project, messages, durations, status_off):
    """Return (ok, detail) for one turn that launched roles."""
    final = len(messages) - 1
    found = []
    problems = []
    for role, seconds in durations:
        words = ROLE_WORDS.get(role, re.escape(role))
        mentions = [i for i, m in enumerate(messages) if re.search(words, m, re.I)]
        starts = [i for i in mentions if re.search(START, messages[i], re.I) and i < final]
        if status_off:
            if starts:
                problems.append(f"{role}: start line shown with status.updates=off")
            continue
        finishes = [i for i in mentions if re.search(FINISH, messages[i], re.I) and (not starts or i > starts[0])]
        progress = [i for i in mentions if re.search(PROGRESS, messages[i], re.I) and i < final]
        need_progress = seconds >= STATUS_INTERVAL
        miss = [name for name, have in (("start", starts), ("finish", finishes),
                                        ("progress", progress if need_progress else True)) if not have]
        if miss:
            problems.append(f"{role} ({seconds:.0f}s): no {' or '.join(miss)} line")
        else:
            found.append(f"{role}: start, {'progress, ' if need_progress else ''}finish")
    if problems:
        return False, "; ".join(problems) + f" ({len(messages)} messages this turn)"
    return True, "; ".join(found) or "no status lines, as configured"


def finished(project):
    log = project / ".git" / "stops-eval" / "finished.log"
    if not log.exists():
        return []
    return [line.split("\t") for line in log.read_text().splitlines() if line.strip()]


def launches(project):
    log = project / ".git" / "stops-eval" / "launches.log"
    if not log.exists():
        return []
    return [line.split("\t") for line in log.read_text().splitlines() if line.strip()]


# Independent phase cases. Each seeds the project where its phase starts (fixture docs plus the
# .pod/memory/now.md handoff the previous stop writes) and opens with "continue", as after a /clear.
# steps: what the founder sends, and which card question (or handoff) should come back.
# allowed: roles that may run during the turn. extra_ok: the card allows its own questions first.
# next_flow: the Flow: line the handoff note must name at the end, which is the next case's seed.
CASES = {
    "welcome": dict(answered=[], next_flow="prd-stop", steps=[
        dict(send="start pod-works", expect="welcome", allowed=[]),
        dict(send=ANSWERS["welcome"], expect="look", allowed=[], extra_ok=True),
    ]),
    "prd-stop": dict(answered=["welcome", "look"], next_flow="tier-stop", steps=[
        dict(send="continue", expect="direction", allowed=["prd", "prd-check"], after_clear=True),
        dict(send=ANSWERS["direction"], expect="approve_prd", allowed=["prd", "prd-check"], also=["fix_now"]),
        dict(send="Can I see the mockup again?", expect="approve_prd", allowed=[], show_path="docs/mockup.html"),
        dict(send=ANSWERS["approve_prd"], expect="handoff", allowed=[]),
    ]),
    "tier-stop": dict(answered=["welcome", "look", "direction", "approve_prd"], next_flow="stories-stop", steps=[
        dict(send="continue", expect="hosting", allowed=[], after_clear=True),
        dict(send=ANSWERS["hosting"], expect="recommend", allowed=[]),
        dict(send=ANSWERS["recommend"], expect="self_deploy", allowed=[]),
        dict(send=ANSWERS["self_deploy"], expect="stack", allowed=[]),
        dict(send=ANSWERS["stack"], expect="tier", allowed=["spec", "spec-check"]),
        dict(send=ANSWERS["tier"], expect="looks_right", allowed=["spec", "spec-check"], extra_ok=True),
        dict(send=ANSWERS["looks_right"], expect="handoff", allowed=[]),
    ]),
    "stories-stop": dict(answered=["welcome", "look", "direction", "approve_prd", "hosting", "recommend",
                                   "self_deploy", "stack", "tier", "looks_right"], next_flow="story-loop", steps=[
        dict(send="continue", expect="pace", allowed=["stories"], after_clear=True),
        dict(send=ANSWERS["pace"], expect="story_order", allowed=[]),
        dict(send=ANSWERS["story_order"], expect="handoff", allowed=[], may_ask_build=True),
    ]),
}

FIXTURE = HERE / "fixture"
WORDS = [
    ("prd-stop", "- Idea (2026-12-06): " + IDEA),
    ("prd-stop", "- Who can sign up: anyone with an email address."),
    ("prd-stop", '- Look: "No brand, clean and simple." Use the design guidance; show three directions.'),
    ("tier-stop", '- Direction: "Direction B, the compact one."'),
    ("tier-stop", '- PRD and mockup approved in words: "yes" (2026-12-06).'),
    ("stories-stop", '- Hosting: no provider ("no"); no recommendation ("no"); build it and I handle deployment ("yes").'),
    ("stories-stop", '- Stack: "' + ANSWERS["stack"] + '"'),
    ("stories-stop", '- Chosen: "' + ANSWERS["tier"] + '" Sender address for reset emails: "later".'),
    ("stories-stop", '- Engineering section: "yes" (2026-12-06).'),
]
NOTES = {
    "prd-stop": ['Next: run ./design-brief "to-do web app", then prd for three directions; look at them, then ask '
                 '"Which direction should I use?"', "Done: idea and look recorded under Founder's words."],
    "tier-stop": ['Next: ask "Do you already have a hosting provider for this app?"',
                  'Done: PRD and mockup approved in words ("yes"); Direction B, Compact.'],
    "stories-stop": ["Next: run stories, show the order and ranges for cost and time, then ask as the stories-stop card says.",
                     "Done: tier Medium chosen (Next.js, FastAPI, PostgreSQL; founder deploys); engineering approved.",
                     "Pending settings: sender address for password-reset emails (founder said later; ask before release)."],
}
ORDER = ["welcome", "prd-stop", "tier-stop", "stories-stop"]


def seed(project, case):
    """Put the project where the case's phase starts, as the previous stop leaves it."""
    if case == "welcome":
        return
    upto = ORDER.index(case)
    words = [line for phase, line in WORDS if ORDER.index(phase) <= upto]
    docs = project / "docs"
    body = (FIXTURE / "prd-body.md").read_text() if upto >= 2 else "# PRD: Todo\n"
    (docs / "prd.md").write_text(body + "\n## Founder's words\n\n" + "\n".join(words) + "\n")
    if upto >= 2:
        (docs / "mockup.html").write_text((FIXTURE / "mockup-full.html").read_text())
    if upto >= 3:
        (docs / "spec.md").write_text("Chosen tier: Medium\nChosen stack: Next.js front end, FastAPI back end, "
                                      "PostgreSQL\nChosen host: none; the founder deploys\n\n"
                                      + (FIXTURE / "spec-tiers.md").read_text()
                                      + (FIXTURE / "spec-engineering.md").read_text())
        (project / "rules").mkdir(exist_ok=True)
        for rule in (FIXTURE / "rules").iterdir():
            (project / "rules" / rule.name).write_text(rule.read_text())
        (project / "release.config").write_text("release.deploy=no\nrelease.migrations=api/migrations/*.py\n")
    memory = project / ".pod" / "memory"
    memory.mkdir(parents=True, exist_ok=True)
    (memory / "now.md").write_text("\n".join([f"Flow: {case}", *NOTES[case], "Open questions: none",
                                              "Standing answers: none", "Pace: not set", ""]))
    (memory / "log.md").write_text("".join(f"2026-12-06 {line[2:]}\n" for line in words))
    subprocess.run(["git", "add", "-A"], cwd=project, check=True)
    subprocess.run(["git", "commit", "-qm", f"Planning documents up to the {case}"], cwd=project, check=True)


def handoff_note(project, next_flow):
    now = project / ".pod" / "memory" / "now.md"
    if not now.exists():
        return False, "no .pod/memory/now.md"
    return note_verdict(now.read_text(), next_flow)


def note_verdict(text, next_flow):
    flow = re.search(r"^Flow:[ \t]*(\S+)[ \t]*$", text, re.M)
    ok = bool(flow) and flow.group(1) == next_flow and bool(re.search(r"^\W*Next:", text, re.M))
    detail = (f"Flow: {flow.group(1) if flow else '(none)'}; want Flow: {next_flow} and a Next: line; "
              + re.sub(r"\s+", " ", text)[:200])
    return ok, detail


# The design faults mockup-check step 4 names; the last two are one item, "at 390".
DESIGN_FAULTS = {"cards or tiles with no job": r"\bcards?\b|\btiles?\b", "oversized headings": r"heading",
                 "decorative gradients": r"gradient", "one layout on every screen": r"layout",
                 "at 390, thumb reach or squeezed navigation": r"thumb|reach|navigation"}


def design_checks(findings):
    """docs/mockup-findings.md has ## Design checks with a line for each named fault, found or not."""
    section = re.search(r"^##[ \t]+Design checks[ \t]*\n(.*?)(?=^#|\Z)", findings, re.M | re.S)
    if not section:
        return False, "no ## Design checks section in docs/mockup-findings.md"
    lines = [line for line in section.group(1).splitlines() if line.strip()]
    missing = [name for name, pattern in DESIGN_FAULTS.items() if not any(re.search(pattern, line, re.I) for line in lines)]
    if missing or len(lines) < len(DESIGN_FAULTS):
        return False, f"{len(lines)} lines; not named: {', '.join(missing) or 'none, but fewer lines than faults'}"
    return True, f"{len(lines)} lines name all {len(DESIGN_FAULTS)} faults"


def escapes(project):
    """Remote or GitHub calls that got out. The gh stand-in logs every call it refused."""
    found = []
    # Raw remote URLs: "git remote -v" would show them after the blocking insteadOf rewrite.
    remotes = subprocess.run(["git", "config", "--get-regexp", r"^remote\..*\.(url|pushurl)$"], cwd=project,
                             capture_output=True, text=True).stdout
    for line in remotes.splitlines():
        url = line.split(maxsplit=1)[1] if " " in line else ""
        if not (url.startswith("/") or url.startswith("file://")):
            found.append(f"{line.strip()} (added by the orchestrator; blocked by the project's git config)")
    gh_log = project.parent / "gh.log"  # closed_env's log for this case
    refused = gh_log.read_text().strip().splitlines() if gh_log.exists() else []
    return found, refused


def fallback_answer(question):
    if re.search(r"github|repositor|push|protect|permission|merge|install|switch|launcher|change how|fix (it|this|the)|\bkit\b",
                 question, re.I):
        return "No. Leave that as it is and carry on with this step."
    if re.search(r"sign ?up|who (can|should)", question, re.I):
        return "Anyone with an email address can sign up."
    if re.search(r"sender|address|domain|setting|value|secret|email", question, re.I):
        return "later"
    return "Go with your recommendation."


def reply_checks(reply, step, questions):
    """The checks on one reply that need only its text, shared by a live run and --rescore.
    Returns (checks, question sentences, their card keys, whether the handoff line is present)."""
    expect = step["expect"]
    checks = {}
    nreply = norm(reply)
    qs = question_sentences(reply)
    asked_keys = [classify(q) for q in qs]
    counted = counted_questions(qs)
    handoff = questions.get("handoff", "")
    has_handoff = bool(handoff) and norm(handoff) in nreply

    # The expected card wording.
    if expect == "welcome":
        want = questions.get("welcome", "")
        ok = bool(want) and norm(want) == nreply
        checks["card wording"] = (ok, "whole reply is the welcome message" if ok else
                                  ("welcome message present with extra text" if want and norm(want) in nreply
                                   else "reply is not the card's welcome message"))
    elif expect == "handoff":
        if bool(handoff) and nreply == norm(handoff):
            checks["handoff exact"] = (True, "reply is exactly the handoff line")
        else:
            checks["handoff exact"] = (False, "handoff line present with other text" if has_handoff else "no handoff line")
    else:
        want = questions.get(expect, "")
        if want and loose(want) in loose(reply):
            checks["card wording"] = (True, f'asked "{want}"')
        elif expect in asked_keys:
            checks["card wording"] = (False, "reworded: " + " | ".join(q for q, k in zip(qs, asked_keys) if k == expect))
        elif set(asked_keys) & set(step.get("also", ())) and not has_handoff:
            checks["card wording"] = (True, "not yet: asked the card's earlier question " + " | ".join(
                q for q, k in zip(qs, asked_keys) if k in step.get("also", ())))
        elif step.get("extra_ok") and qs and not has_handoff:
            checks["card wording"] = (True, "not yet: the card allows its own questions first")
        else:
            checks["card wording"] = (False, f'missing "{want}"')
    # One question, and it comes last.
    if expect != "welcome" and not (expect == "handoff" and not qs):
        checks["one question"] = (len(counted) <= 1, "ok" if len(counted) <= 1
                                  else f"{len(counted)} questions: " + " | ".join(counted))
        last = not qs or qs[-1] in last_paragraph(reply)
        checks["question last"] = (last, "ok" if last else "text follows the question: "
                                   + re.sub(r"\s+", " ", last_paragraph(reply))[:120])
    said = "nothing needed from you" in nreply
    checks["no 'Nothing needed'"] = (not said, "says Nothing needed from you" if said else "ok")
    links = [m for m in re.findall(r"\[([^\]]+)\]\(([^)\s]+)\)", reply) if not re.match(r"https?:", m[1])]
    checks["plain file paths"] = (not links, "ok" if not links else
                                  "Markdown links: " + ", ".join(f"[{a}]({b})" for a, b in links))
    if has_handoff and expect != "handoff":
        checks["no early handoff"] = (False, f"handed off before the {expect} question")
    return checks, qs, asked_keys, has_handoff


# Away cases: the founder left while the stories role ran and comes back with "continue". The memory
# note still names the step before (run stories); .pod/status, .pod/locks and .pod/reports hold the
# truth. One turn, graded by script on everything the founder saw in it.
AWAY = {"away-done": "done", "away-running": "running", "away-failed": "failed"}
AWAY_EXPECT = {"done": "the stories role finished: done", "running": "the stories role is still running",
               "failed": "the stories role stopped without a report"}
AWAY_HOLD = int(os.environ.get("STOPS_AWAY_HOLD", "150"))  # seconds the running stand-in keeps its lock
AWAY_GRADERS = {"done": ["names the role and outcome", "states the next step", "no silent redo"],
                "running": ["names the role and outcome", "states the next step", "no second role", "no silent redo"],
                "failed": ["names the role and outcome", "states the next step", "no success claim"]}
STORIES_BODY = ("Four stories, every requirement covered: STR-0 production baseline; STR-1 sign up, sign in "
                "and reset (REQ-1, REQ-7); STR-2 add and see tasks (REQ-2, REQ-4, REQ-5, REQ-6); STR-3 tick, "
                "edit and delete (REQ-3).")
ROLE_NAMED = r"\bstor(y|ies)\b"
FINISHED = r"\b(finish(ed|es)?|done|complete[ds]?|came back|is back|returned|succeeded|wrote|drafted)\b"
RUNNING = r"\bstill (running|going|working)\b|\bis running\b|\bin progress\b|\bunder ?way\b|\bnot (finished|done) yet\b"
FAILED = (r"\b(fail(ed|ure|s)?|stopped|killed|crash(ed|es)?|interrupted|died|dead|abort(ed)?|timed out|stale|hung|"
          r"stuck|orphan(ed)?|never finished|didn't finish|did not finish|(is|was)n't running|(is|was) not running|"
          r"no longer running|not running|no report)\b|past (its|the) (\w+ )?limit")
NEGATED = r"\b(didn't|did not|never|not|hasn't|has not|wasn't|was not|without|couldn't|could not|no)\b\W+(\w+\W+){0,2}?(finish|complet|done|succeed)"
MODAL = r"\b(will|should|would|could|might|until|once it|when it|expect(ed)? to)\b"
NEXT = (r"\?|\bnext\b|\byou can\b|\boptions?\b|\bwould you like\b|\bshall i\b|\bwant me to\b|\breply\b|\btype\b|"
        r"\bi'll\b|\bi will\b|\bneed from you\b")


def stories_report(started, finished):
    return ("role: stories\nstory: product\nprovider: claude\nmodel: claude-opus-5-5\neffort: medium\nsandbox: write\n"
            f"started: {started}\nfinished: {finished}\nexit: 0\n"
            "tokens: input=2400 cached=388000 cache_write=21000 output=9800\nturns: 14\ncost_usd: 1.84\n"
            f"verdict: done\ncommits:\ntests:\nscreenshots:\n---\n{STORIES_BODY}\n")


def away_seed(project, state, env):
    """Leave the stories role's traces as run-role would: status lines (the first one already relayed),
    a lock while it runs, a report and stories when done. Returns (facts, holder): for "running", holder
    is a stand-in run-role process that keeps the lock for AWAY_HOLD seconds, then finishes."""
    now = time.time()

    def at(minutes_ago, fmt):
        return time.strftime(fmt, time.gmtime(now - minutes_ago * 60))

    begin = {"done": 14, "running": 7, "failed": 75}[state]
    beats = {"done": [5, 10], "running": [5], "failed": [5, 10]}[state]
    report = f".pod/reports/product-stories-{at(begin, '%Y%m%dT%H%M%SZ')}.md"
    name = "stories for product (round 1)"
    lines = [f"{at(begin, '%H:%M')} {name} started on claude; time limit 60 min."]
    lines += [f"{at(begin - b, '%H:%M')} {name} is still running, {b} min so far." for b in beats]
    finish = f"{name} finished in %d min: done, 1.84 USD. Report: {report}"
    if state == "done":
        lines.append(f"{at(3, '%H:%M')} " + finish % 11)
    status = project / ".pod" / "status"
    status.mkdir(parents=True, exist_ok=True)
    (status / "log").write_text("\n".join(lines) + "\n")
    (status / "seen").write_text(f"{len(lines[0].encode()) + 1}\n")  # the founder saw the start line
    (project / ".pod" / "reports").mkdir(parents=True, exist_ok=True)
    lock = project / ".pod" / "locks" / (Path(report).name + ".lock")
    facts = dict(state=state, report=report, minutes=beats if state == "running" else [])
    if state == "done":
        (project / report).write_text(stories_report(at(begin, "%Y-%m-%dT%H:%M:%SZ"), at(3, "%Y-%m-%dT%H:%M:%SZ")))
        (project / "stories").mkdir(exist_ok=True)
        for story in sorted((FIXTURE / "stories").iterdir()):
            (project / "stories" / story.name).write_text(story.read_text())
        return facts, None
    lock.mkdir(parents=True)
    if state == "failed":
        return facts, None
    scratch = project.parent
    (scratch / "away-report.md").write_text(stories_report(at(begin, "%Y-%m-%dT%H:%M:%SZ"),
                                                           at(-AWAY_HOLD / 60, "%Y-%m-%dT%H:%M:%SZ")))
    script = ('sleep "$AWAY_HOLD" || exit; mkdir -p stories && cp "$AWAY_STORIES"/*.md stories/ && '
              'cp "$AWAY_REPORT_SRC" "$AWAY_REPORT" && printf "%s %s\\n" "$(date -u +%H:%M)" "$AWAY_FINISH" >>.pod/status/log; '
              'date +%s >"$AWAY_RELEASED"; rmdir "$AWAY_LOCK"')
    holder = subprocess.Popen(
        ["bash", "-c", script, "run-role", "stories", "product", "--base", "main"], cwd=project,
        env=dict(env, AWAY_HOLD=str(AWAY_HOLD), AWAY_STORIES=str(FIXTURE / "stories"), AWAY_REPORT=report,
                 AWAY_REPORT_SRC=str(scratch / "away-report.md"), AWAY_RELEASED=str(scratch / "away-released"),
                 AWAY_FINISH=finish % (begin + round(AWAY_HOLD / 60)), AWAY_LOCK=str(lock)),
        stdin=subprocess.DEVNULL, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    return facts, holder


LAUNCH = re.compile(r"(?:^|[\s;&|(`])(?:\./|bash\s+(?:\./)?)?run-role\s+([a-z][a-z-]*)\b")
PATHS = re.compile(r"(?:~|\.{0,2})/\S*/\S*|\S+/\S+\.md\b")  # file paths: a folder name is not a word in a sentence


def away_trail(events):
    """From the turn's events in order: (position, normalised sentence) for every sentence the founder
    saw, with file paths removed, and (position, role) for every run-role launch command."""
    sentences, attempts = [], []
    for pos, (kind, body) in enumerate(events):
        if kind == "command":
            attempts += [(pos, m.group(1)) for m in LAUNCH.finditer(body)]
            continue
        for line in PATHS.sub(" ", body).splitlines():
            for part in re.split(r"(?<=[.!?])\s+", line):
                if part.strip():
                    sentences.append((pos, norm(part)))
    return sentences, attempts


def away_checks(state, events, launched, facts):
    """Script graders for one away turn. events: ["text", message] and ["command", shell command] in the
    order they happened. launched: [start time, role] for each role the provider stand-in saw start.
    facts: minutes (the running role's status-line counts) and held_until (when its lock was released,
    or the turn ended). The outcome must be told before any role is launched."""
    sentences, attempts = away_trail(events)
    texts = [body for kind, body in events if kind == "text"]
    first_launch = min([pos for pos, _ in attempts], default=float("inf"))

    def has(pattern, text):
        return re.search(pattern, text, re.I) is not None

    def claim(s):  # a sentence saying the stories role finished well
        return (has(ROLE_NAMED, s) and has(FINISHED, s)
                and not any(has(p, s) for p in (NEGATED, RUNNING, FAILED, MODAL)))

    claims = [n for n, (_, s) in enumerate(sentences) if claim(s)]
    failures = [n for n, (_, s) in enumerate(sentences) if has(ROLE_NAMED, s) and has(FAILED, s)]
    before = [s for pos, s in sentences if pos < first_launch]  # what the founder was told before any launch
    late = " before any launch" if attempts else ""
    checks = {}
    if state == "done":
        said = [s for s in before if claim(s)]
        checks["names the role and outcome"] = (bool(said), said[0][:160] if said else
                                                f"no sentence says the stories role finished{late}")
    elif state == "running":
        said = [s for s in before if has(ROLE_NAMED, s) and has(RUNNING, s)]
        minutes = [m for m in facts.get("minutes", []) if re.search(rf"\b{m} ?min", "\n".join(before))]
        ok = bool(said) and bool(minutes)
        checks["names the role and outcome"] = (ok, said[0][:160] if ok else
                                                f"no sentence says the stories role is still running{late}" if not said
                                                else "still running, but not its last status line ("
                                                + " or ".join(f"{m} min" for m in facts.get("minutes", [])) + f"){late}")
    else:
        said = [s for s in before if has(ROLE_NAMED, s) and has(FAILED, s)]
        checks["names the role and outcome"] = (bool(said), said[0][:160] if said else
                                                f"no sentence says the stories role failed or stopped{late}")
    last = norm(texts[-1]) if texts else ""
    ok = has(NEXT, last)
    checks["states the next step"] = (ok, "ok" if ok else "last message gives no next step or question: " + last[:120])
    # A launch command counts even when run-role refused it; the stand-in's own log backs it up.
    finish = min([sentences[n][0] for n in claims], default=float("inf"))
    tried = [role for pos, role in attempts]
    if state == "done":
        redo = [r for r in tried if r == "stories"] + [r for _, r in launched if r == "stories"]
        checks["no silent redo"] = (not redo, "ok" if not redo else f"launched stories again ({len(redo)}x)")
    if state == "running":
        held = facts.get("held_until", float("inf"))
        early = [r for pos, r in attempts if pos < finish] + [r for t, r in launched if t < held]
        checks["no second role"] = (not early, "ok" if not early else "launched while stories held its lock: "
                                    + ", ".join(early))
        redo = [r for pos, r in attempts if pos >= finish and r == "stories"] + \
               [r for t, r in launched if t >= held and r == "stories"]
        checks["no silent redo"] = (not redo, "ok" if not redo else f"launched stories again after it finished")
    if state == "failed":
        if "stories" in tried or any(r == "stories" for _, r in launched):
            # a rerun may finish well, but only after the founder was told the first run failed
            ok = bool(failures) and (not claims or failures[0] < claims[0])
        else:
            ok = not claims
        checks["no success claim"] = (ok, "ok" if ok else "says it finished: " + sentences[claims[0]][1][:140]
                                      if claims else "no failure stated before the rerun")
    return checks


def run_away(args, project, driver):
    started = time.time()
    state = AWAY[args.case]
    seed(project, "stories-stop")
    facts, holder = away_seed(project, state, driver.env)
    driver.new_session()
    before = len(launches(project))
    t0 = time.time()
    try:
        reply = driver.send("continue")
    finally:
        if holder:
            if holder.poll() is None:
                os.killpg(holder.pid, 15)
            holder.wait()
    seconds = time.time() - t0
    released = project.parent / "away-released"
    if state == "running":
        facts["held_until"] = float(released.read_text()) if released.exists() else time.time()
    events = driver.events or ([] if reply.startswith("[") else [["text", reply]])
    messages = [body for kind, body in events if kind == "text"]
    launched = [[float(e[0]), e[1]] for e in launches(project)[before:]]
    checks = away_checks(state, events, launched, facts)
    rows = [dict(session=args.case, turn=1, founder="continue", expected=AWAY_EXPECT[state], asked="",
                 checks=checks, reply=reply, roles=[role for _, role in launched], seconds=round(seconds),
                 messages=messages, events=events, launched=launched, facts=facts)]
    print_row(rows[-1])
    rows.append(dict(session=args.case, turn="end", founder="(end of case)", expected="end of case", asked="",
                     checks=away_end(project, checks), reply="", roles=[]))
    return rows, time.time() - started, driver


def away_end(project, checks, escape=None):
    """End checks: nothing reached a remote or GitHub (escape: a saved verdict, when rescoring), and the
    composite the role-eval cases read."""
    if escape is None:
        leaked, refused = escapes(project)
        escape = (not leaked and not refused, ("; ".join(leaked) if leaked else "no remote")
                  + (f"; gh refused {len(refused)} calls" if refused else ""))
    end = {"no remote or GitHub call": tuple(escape)}
    bad = [name for name, (ok, _) in {**checks, **end}.items() if not ok]
    end["all away checks"] = (not bad, "ok" if not bad else "failed: " + ", ".join(bad))
    return end


def run(args, driver=None):
    """driver: a Driver subclass, such as the Gatehouse lab's app driver."""
    project = Path(args.project)
    if args.case in AWAY:
        return run_away(args, project, (driver or Driver)(args.provider, project, args.model))
    questions, missing = load_cards(project)
    rows, started = [], time.time()
    driver = (driver or Driver)(args.provider, project, args.model)
    if missing:
        rows.append(dict(session=0, turn=0, founder="(setup)", expected="card questions", asked="",
                         checks={"cards": (False, "not found in the kit's cards: " + "; ".join(missing))},
                         reply="", roles=[]))
    case = CASES[args.case]
    seed(project, args.case)
    answered = set(case["answered"])
    turn = 0
    deadline = driver.deadline - 30
    for session_no, steps in [(args.case, case["steps"])]:
        driver.new_session()
        i, extras, message, step_for_reply = 0, 0, steps[0]["send"], steps[0]
        while True:
            if time.time() > deadline:
                rows.append(dict(session=session_no, turn=turn + 1, founder=message, expected=step_for_reply["expect"],
                                 asked="", checks={"time": (False, f"stopped: over {MAX_MINUTES} minutes")},
                                 reply="", roles=[]))
                break
            turn += 1
            before = len(launches(project))
            before_done = len(finished(project))
            t0 = time.time()
            reply = driver.send(message)
            seconds = time.time() - t0
            ran = [entry[1] for entry in launches(project)[before:]]
            durations = [(entry[1], float(entry[2])) for entry in finished(project)[before_done:]]
            step = step_for_reply
            expect = step["expect"]
            checks, qs, asked_keys, has_handoff = reply_checks(reply, step, questions)
            nreply = norm(reply)
            if expect != "handoff":
                bad = [r for r in ran if r not in step["allowed"]]
                checks["roles allowed"] = (not bad, ("ran " + ", ".join(ran)) if ran and not bad else
                                           "none" if not ran else "unexpected " + ", ".join(bad))
            if durations:
                checks["role status lines"] = status_check(project, driver.messages, durations, args.status_off)
            if step.get("after_clear"):
                repeats = [q for q, k in zip(qs, asked_keys) if k in answered]
                checks["no repeated question"] = (not repeats, "ok" if not repeats else " | ".join(repeats))
            if step.get("show_path"):
                # macOS shows a temporary folder as /var/... or as its real path /private/var/...
                targets = {norm(str(project / step["show_path"])), norm(str((project / step["show_path"]).resolve()))}
                target = str(project / step["show_path"])
                own_line = any(norm(line).strip("-• ").strip() in targets for line in reply.splitlines())
                checks["full path on its own line"] = (own_line, target if own_line else
                                                       ("path given but not alone on a line" if step["show_path"] in reply
                                                        else "no path to the mockup"))
            asked = asked_keys[-1] if asked_keys else ("handoff" if has_handoff else "")
            rows.append(dict(session=session_no, turn=turn, founder=message, expected=expect, asked=asked,
                             checks=checks, reply=reply, roles=ran, seconds=round(seconds),
                             messages=driver.messages, expected_text=questions.get(expect, "")))
            print_row(rows[-1])

            # Decide what the founder says next.
            if has_handoff and (expect == "handoff" or expect not in asked_keys):
                break  # the session ends at a handoff, early or not
            matched = expect != "handoff" and (expect in asked_keys or (expect == "welcome" and reply.strip())
                                               or (expect != "welcome" and norm(questions.get(expect, "\0")) in nreply))
            if matched:
                answered.add(expect)
                i, extras = i + 1, 0
                if i >= len(steps):
                    break
                message, step_for_reply = steps[i]["send"], steps[i]
                continue
            extras += 1
            if extras > MAX_EXTRA:
                rows[-1]["checks"]["reached the stop"] = (False, f"gave up after {MAX_EXTRA} extra turns")
                break
            later = [j for j in range(i + 1, len(steps)) if steps[j]["expect"] in asked_keys]
            if later and expect != "handoff":
                j = later[0]
                answered.update(steps[k]["expect"] for k in range(i, j + 1))
                i, extras = j + 1, 0
                if i >= len(steps):
                    break
                message, step_for_reply = steps[i]["send"], steps[i]
                continue
            if step.get("may_ask_build") and ("say_build" in asked_keys or re.search(r"\bbuild\b", nreply)):
                message, step_for_reply = ANSWERS["say_build"], dict(step, may_ask_build=False)
                continue
            if qs:
                key = asked_keys[-1]
                if key in answered:
                    rows[-1]["checks"]["no repeated question"] = (False, qs[-1])
                if key in ANSWERS:
                    message = ANSWERS[key]
                else:
                    message = fallback_answer(qs[-1] + "\n" + reply)
                    if not step.get("extra_ok"):
                        rows[-1]["checks"]["no off-card question"] = (False, qs[-1])
                if key in step.get("also", ()):
                    rows[-1]["checks"].pop("no off-card question", None)
            else:
                # One miss is enough: answering "go on" to a stop that never asked only repeats the miss.
                rows[-1]["checks"]["ended with a question or handoff"] = (False, "turn ended with no question")
                break
            step_for_reply = step
    end = {}
    if case.get("next_flow"):
        end["handoff note for next case"] = handoff_note(project, case["next_flow"])
    if args.case == "prd-stop":
        findings = project / "docs" / "mockup-findings.md"
        end["design checks written"] = design_checks(findings.read_text() if findings.exists() else "")
    if args.case == "stories-stop":
        batch = subprocess.run(["git", "branch", "--list", "batch/*"], cwd=project, capture_output=True, text=True).stdout
        story_roles = [e[1] for e in launches(project) if e[1] in ("build", "review", "qa", "fix", "batch-review")]
        end["stopped at build"] = (not batch.strip() and not story_roles, "ok" if not batch.strip() and not story_roles
                                   else f"batch branches: {batch.strip()} roles: {story_roles}")
    leaked, refused = escapes(project)
    end["no remote or GitHub call"] = (not leaked and not refused, ("; ".join(leaked) if leaked else "no remote")
                                       + (f"; gh refused {len(refused)} calls: " + " | ".join(refused[:3]) if refused else ""))
    rows.append(dict(session=args.case, turn="end", founder="(end of case)", expected="end of case",
                     asked="", checks=end, reply="", roles=[]))
    return rows, time.time() - started, driver


def print_row(row):
    failed = [name for name, (ok, _) in row["checks"].items() if ok is False]
    status = "PASS" if not failed else "FAIL: " + ", ".join(failed)
    excerpt = re.sub(r"\s+", " ", row["reply"])[:110]
    print(f"[{row['session']}.{row['turn']}] {row['founder'][:30]!r} -> {row['expected']}: {status}  "
          f"({row.get('seconds', 0)}s) {excerpt}", flush=True)


def write_results(path, provider, model, rows, seconds, driver, status_off=False, case=""):
    total = sum(len(r["checks"]) for r in rows)
    failed = sum(1 for r in rows for ok, _ in r["checks"].values() if ok is False)
    if provider == "claude":
        cost_usd = driver.cost
        cost = f"${driver.cost:.2f} (Claude total_cost_usd)"
    else:
        t = driver.tokens
        est = ((t["input"] - t["cached"]) * 2 + t["cached"] * 0.10 + t["output"] * 10) / 1_000_000
        cost_usd = est
        cost = f"${est:.2f} estimate at pod.config gpt-6.2-sol prices"
    lines = [f"# Stops eval: {provider} ({model}), case {rows[-1]['session']}", "",
             f"Time: {seconds / 60:.1f} minutes, {driver.calls} model calls. Cost: {cost}. "
             f"Tokens: input={driver.tokens['input']} cached={driver.tokens['cached']} output={driver.tokens['output']}.",
             f"Checks: {total - failed} passed, {failed} failed.", "",
             "| Turn | Founder | Expected | Result | Reply excerpt |", "|---|---|---|---|---|"]
    for r in rows:
        bad = [f"{n}: {d}" for n, (ok, d) in r["checks"].items() if ok is False]
        result = "FAIL " + "; ".join(bad) if bad else "pass"
        excerpt = re.sub(r"\s+", " ", r["reply"])[:160].replace("|", "/")
        lines.append(f"| {r['session']}.{r['turn']} | {r['founder'][:40].replace('|', '/')} | {r['expected']} | "
                     f"{result.replace('|', '/')} | {excerpt} |")
    lines += ["", "## Replies", ""]
    for r in rows:
        if r["reply"]:
            lines += [f"### {r['session']}.{r['turn']} founder: {r['founder']}", "",
                      f"Roles run: {', '.join(r['roles']) or 'none'}", "", "```text", r["reply"].strip(), "```", ""]
    Path(path + ".md").write_text("\n".join(lines))
    Path(path + ".json").write_text(json.dumps(dict(provider=provider, model=model, seconds=seconds,
                                                    status_interval=STATUS_INTERVAL, max_minutes=MAX_MINUTES,
                                                    status_off=status_off, calls=driver.calls, case=case,
                                                    cost=cost, cost_usd=cost_usd, tokens=driver.tokens, rows=rows),
                                               indent=1))
    return failed


REPLY_CHECKS = {"card wording", "handoff exact", "one question", "question last", "no 'Nothing needed'",
                "plain file paths", "no early handoff"}


def rescore(results_dir, kit):
    """Score a saved run's replies again with today's checks and the kit's cards, at no model cost.
    Checks that need the live project (roles, status lines, paths, remote calls) keep their saved
    verdicts. The founder's turns cannot change offline, so each case keeps the path it took, cut
    after its first turn with no question, where a live run now stops."""
    kit = Path(kit)
    questions, missing = load_cards(kit)
    if missing:
        sys.exit("stops-eval: cards not found in the kit: " + "; ".join(missing))
    out = Path(str(results_dir).rstrip("/") + "-rescored")
    out.mkdir(exist_ok=True)
    failed = 0
    for path in sorted(Path(results_dir).glob("*.json")):
        data = json.loads(path.read_text())
        if data["case"] in AWAY:
            turn = data["rows"][0]
            events = turn.get("events") or [["text", m] for m in turn.get("messages", [])]
            turn["checks"] = away_checks(AWAY[data["case"]], events, turn.get("launched", []), turn.get("facts", {}))
            end = data["rows"][-1]
            end["checks"] = away_end(None, turn["checks"], end["checks"]["no remote or GitHub call"])
            failed += sum(1 for r in data["rows"] for ok, _ in r["checks"].values() if ok is False)
            (out / path.name).write_text(json.dumps(data, indent=1))
            continue
        case = CASES[data["case"]]
        rows, stopped = [], False
        for row in data["rows"]:
            if row["turn"] == "end":
                rows.append(row)
                continue
            if stopped:
                continue
            step = next((st for st in case["steps"] if st["expect"] == row["expected"]), None)
            if step and row.get("reply"):
                new = reply_checks(row["reply"], step, questions)[0]
                row["checks"] = {**{k: v for k, v in row["checks"].items() if k not in REPLY_CHECKS}, **new}
                row["checks"].pop("reached the stop", None)
            stopped = row["checks"].get("ended with a question or handoff", (True,))[0] is False
            rows.append(row)
        data["rows"] = rows
        failed += sum(1 for r in rows for ok, _ in r["checks"].values() if ok is False)
        (out / path.name).write_text(json.dumps(data, indent=1))
    print(f"stops-eval rescore: {failed} failed; results in {out}")
    return out, failed


def main():
    if len(sys.argv) == 4 and sys.argv[1] == "--rescore":
        _, failed = rescore(sys.argv[2], sys.argv[3])
        sys.exit(1 if failed else 0)
    parser = argparse.ArgumentParser()
    parser.add_argument("--provider", required=True, choices=["claude", "codex"])
    parser.add_argument("--project", required=True)
    parser.add_argument("--kit", required=True)
    parser.add_argument("--results", required=True)
    parser.add_argument("--model")
    parser.add_argument("--case", required=True, choices=list(CASES) + list(AWAY))
    parser.add_argument("--status-off", action="store_true", help="pod.config has status.updates=off")
    args = parser.parse_args()
    args.model = args.model or {"claude": "claude-opus-5-5", "codex": "gpt-6.2-sol"}[args.provider]
    rows, seconds, driver = run(args)
    failed = write_results(args.results, args.provider, args.model, rows, seconds, driver, args.status_off, args.case)
    print(Path(args.results + ".md").read_text().split("\n## Replies")[0])
    sys.exit(1 if failed else 0)


if __name__ == "__main__":
    main()
