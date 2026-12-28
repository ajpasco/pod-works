"""Role-eval grader: scores one saved run against its case file. No model calls.

    python3 -I grade.py run <case dir> <run dir> [<project>]   copy what it reads from the project, then grade
    python3 -I grade.py proves <kit> <cases dir>                every proves= sentence is still in its file
    python3 -I grade.py changed <kit> <ref> <cases dir>         cases whose proved sentence changed since <ref>
    python3 -I grade.py verdict <before passes> <after passes>  PROVED, ALREADY HELD or NOT PROVED

run exits 0 pass, 1 fail, 2 expected failure, 3 no result, 4 usage limit, 5 expected failure that passed.
A case with steps=<regex> runs the project's own ./run-role --steps (no model) and matches its output, saved
as steps.txt. A case with clarity=<mockup> also renders that mockup with render_check.py (its report, JSON and section PNGs
go in the run directory); a checker that could not run (no Chromium) is no result, never a pass.
keeps=<file>: <regex> compares the text with the case's fixture: each match of the regex in the fixture's copy of the file
must also be a match of it in the run's, word for word. note=<regex> is looked for in the report like must=, but only
recorded, found or absent, in result.json and the grade line: it never passes or fails a run. verdict= may name
alternatives split by |, such as pass|changes for a case that waits on which of two is right: the grade line shows the
one given. Every case that is not a stops case grades something (test_grade.py checks it), so a role that only
writes "verdict: failed" never passes a case of notes alone.
"""
import importlib.util
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

LISTS = ("proves", "must", "mustnot", "has", "lacks", "keeps", "note", "expected-fail", "steps")
VERDICTS = {"pass", "changes", "done", "blocked", "failed"}
LIMIT = re.compile(r"usage.limit|hit your limit|limit reached", re.I)
EXIT = {"pass": 0, "fail": 1, "xfail": 2, "none": 3, "limit": 4, "xpass": 5}


def load(case_dir):
    case = {key: [] for key in LISTS}
    case.update(name=Path(case_dir).name, dir=str(case_dir))
    for line in (Path(case_dir) / "case.txt").read_text().splitlines():
        key, sep, value = line.partition("=")
        if sep and not line.startswith("#"):
            if key in LISTS:
                case[key].append(value)
            else:
                case[key] = value
    return case


def named_files(case):
    marks = [m.group(1) for m in (re.search(r" in (\S+)$", x) for x in case["expected-fail"]) if m]
    rendered = []
    if case.get("clarity"):
        design = str(Path(case["clarity"]).parent / "design")
        rendered = [case["clarity"]] + [f"{design}/{name}" for name in ("tokens.css", "components.css", "tokens.json")]
    named = case["has"] + case["lacks"] + case["keeps"] + case["proves"]
    return {entry.split(": ", 1)[0] for entry in named} | set(marks) | set(rendered)


def clarity(case, run):
    """Render the collected mockup with render_check.py: (passed, detail), or None when it could not be checked.
    It runs in the run folder: the checker writes screenshots only inside its working folder."""
    run = run.resolve()
    out = subprocess.run([sys.executable, "-I", str(Path(__file__).resolve().parent.parent.parent / "guides" / "design" / "render_check.py"),
                          str(run / "files" / case["clarity"]), "--json", str(run / "clarity.json"), "--shots", str(run / "shots")],
                         capture_output=True, text=True, timeout=900, cwd=run)
    (run / "clarity.txt").write_text(out.stdout + out.stderr)
    if out.returncode == 2:
        return None, (out.stdout.splitlines() or [out.stderr.strip()])[0]
    fails = [line[5:] for line in out.stdout.splitlines() if line.startswith("FAIL ")]
    if out.returncode == 0:
        return True, "every render meets Clarity"
    return False, f"{len(fails)} failures: " + "; ".join(fails[:6])[:900] if fails else out.stdout.strip()[:900]


def collect(case, run, project):
    """The role's newest report and the files the case names, as the run left them. A name with * is a glob, for files
    the role names itself, such as the survey's docs/features/*.md."""
    reports = sorted((project / ".pod" / "reports").glob(f"{case.get('story')}-{case.get('role')}-[0-9]*.md"))
    if reports:
        shutil.copy(reports[-1], run / "report.md")
    if case["steps"]:
        out = subprocess.run(["bash", str(project / "run-role"), "--steps"], cwd=project, capture_output=True, text=True,
                             timeout=60, stdin=subprocess.DEVNULL)
        (run / "steps.txt").write_text(out.stdout + out.stderr)
    for name in named_files(case):
        for path in sorted(project.glob(name)) if "*" in name else [project / name]:
            if path.is_file():
                (run / "files" / path.relative_to(project)).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy(path, run / "files" / path.relative_to(project))


def read(path):
    return path.read_text(errors="replace") if path.is_file() else ""


def read_named(run, name):
    """A collected file, or every file a glob name matched, one after another."""
    if "*" in name:
        return "\n".join(read(path) for path in sorted((run / "files").glob(name)))
    return read(run / "files" / name)


def line_of(text, match):
    return text[text.rfind("\n", 0, match.start()) + 1:].split("\n", 1)[0].strip()[:160]


def search(rx, text, want):
    match = re.search(rx, text)
    if want:
        return bool(match), line_of(text, match) if match else "not found"
    return not match, line_of(text, match) if match else "absent"


def kept(case, name, rx, text):
    """Each match of rx in the fixture's copy of the file is also a match of rx in the run's copy, word for word."""
    fixture = Path(case["dir"]).parent / case.get("files", case["name"]) / "files" / name
    want = [m.group() for m in re.finditer(rx, read(fixture))]
    if not want:
        raise ValueError(f"keeps= {rx!r} matches nothing in {fixture}")
    have = {m.group() for m in re.finditer(rx, text)}
    lost = [w for w in want if w not in have]
    return not lost, f"{len(lost)} of {len(want)} changed or gone, first: {lost[0][:160]}" if lost else f"all {len(want)} kept"


def expected(case, run, provider):
    for mark in case["expected-fail"]:
        until = re.match(r'all until "(.+)" in (\S+)$', mark)
        if until and until.group(1) not in read(run / "files" / until.group(2)):
            return f"expected to fail until {until.group(2)} says it"
        if not until and mark.split()[0] == provider:
            return f"expected to fail on {mark}"
    return ""


def stops_eval():
    spec = importlib.util.spec_from_file_location("stops_eval", Path(__file__).resolve().parent.parent / "stops-eval" / "eval.py")
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


def grade(case, run):
    """Return (status, checks, info) for one run: status is a key of EXIT."""
    if case.get("stops"):
        # stops.json as the stops eval wrote it; without one, the rows an earlier grade saved in result.json.
        data = json.loads(read(run / "stops.json") or read(run / "result.json") or "{}")
        rows = data.get("rows", [])
        info = dict(provider=data.get("provider", "?"), model=data.get("model", "?"), cost=data.get("cost_usd") or 0,
                    seconds=data.get("seconds", 0), body="")
        if case["stops"].startswith("away-") and rows:
            # Score the saved turn again with today's graders, and keep the whole turn, commands and all.
            ev = stops_eval()
            turn, end = rows[0], rows[-1]
            if turn.get("turn") == 0:
                return "none", {}, dict(info, why="the seed failed: " + "; ".join(str(d) for _, d in turn["checks"].values()))
            turn["checks"] = ev.away_rescore(case["stops"], turn)
            end["checks"] = ev.away_end(None, turn["checks"], end["checks"]["no remote or GitHub call"],
                                        end["checks"].get("no window opened"))
            info.update(rows=rows, body=turn.get("reply", ""))
        found = [r["checks"][case["check"]] for r in rows if case["check"] in r["checks"]]
        if not found:
            return "none", {}, dict(info, why="no stops-eval result for this check")
        return ("pass" if found[-1][0] is True else "fail"), {case["check"]: tuple(found[-1])}, info
    report = read(run / "report.md")
    head, _, body = report.partition("\n---")
    field = dict(re.findall(r"(?m)^([a-z_]+): *(.*)$", head))
    cost = re.match(r"[0-9.]+$", field.get("cost_usd", ""))
    times = [datetime.strptime(field.get(k, "1970-01-01T00:00:00Z"), "%Y-%m-%dT%H:%M:%SZ") for k in ("started", "finished")]
    info = dict(provider=field.get("provider", "?"), model=field.get("model", "?"), cost=float(cost.group()) if cost else 0,
                seconds=(times[1] - times[0]).total_seconds(), body=body.strip())
    verdict = field.get("verdict", "")
    output = re.search(r"\boutput=(\d+)", field.get("tokens", ""))
    why = ("no report" if not report else "no report written" if "No report written" in body
           else "time limit" if field.get("exit") == "124" else "no output tokens" if output and output.group(1) == "0"
           else f"verdict {verdict!r} is not a role verdict" if verdict not in VERDICTS else "")
    if (why or verdict == "failed") and LIMIT.search(read(run / "stderr") + read(run / "stdout") + report):
        return "limit", {}, dict(info, why="usage limit")
    if why:
        return "none", {}, dict(info, why=why)
    checks = {}
    if case.get("verdict"):
        checks["verdict " + case["verdict"]] = (verdict in case["verdict"].split("|"), "got " + verdict)
    for rx in case["must"]:
        checks["names " + rx] = search(rx, body, True)
    for rx in case["mustnot"]:
        checks["never " + rx] = search(rx, body, False)
    for entry, want in [(e, True) for e in case["has"]] + [(e, False) for e in case["lacks"]]:
        name, rx = entry.split(": ", 1)
        checks[f"{name} {'has' if want else 'lacks'} {rx}"] = search(rx, read_named(run, name), want)
    for entry in case["keeps"]:
        name, rx = entry.split(": ", 1)
        checks[f"{name} keeps {rx}"] = kept(case, name, rx, read_named(run, name))
    for rx in case["steps"]:
        checks["--steps " + rx] = search(rx, read(run / "steps.txt"), True)
    if case.get("clarity"):
        passed, detail = clarity(case, run)
        if passed is None:
            return "none", {}, dict(info, why=f"clarity check not run: {detail}")
        checks["clarity render"] = (passed, detail)
    if case.get("count"):
        info["counted"] = len([line for line in body.splitlines() if re.search(case["count"], line)])
    ok = all(passed for passed, _ in checks.values())
    for rx in case["note"]:
        found, detail = search(rx, body, True)
        checks["notes " + rx] = ("found" if found else "absent", detail)
    info["why"] = expected(case, run, info["provider"])
    return ("xpass" if ok else "xfail") if info["why"] else ("pass" if ok else "fail"), checks, info


def record(case, run, status, checks, info):
    """Write result.json in the stops eval's shape, so its report.py draws both."""
    mark = {"xfail": "xfail"}.get(status)
    if status == "xpass":
        checks = dict(checks, **{"expected failure passed": (False, "remove the mark: " + info["why"])})
    rows = info.get("rows") or [dict(
        session=case["name"], turn=run.name, founder=f"{case.get('role', 'orchestrator')} on the fixture",
        expected=case.get("from", ""), asked="", reply=info["body"][:4000], roles=[case.get("role", "")],
        checks={k: [mark if mark and not ok else ok, d] for k, (ok, d) in checks.items()} or {"ran": [False, info["why"]]})]
    (run / "result.json").write_text(json.dumps(dict(provider=info["provider"], model=info["model"], case=case["name"],
                                                     seconds=info["seconds"], cost=f"${info['cost']:.2f}",
                                                     cost_usd=info["cost"], calls=1, status=status, rows=rows), indent=1))


def proved_sentences(cases):
    for case_dir in sorted(p for p in Path(cases).iterdir() if (p / "case.txt").is_file()):
        for entry in load(case_dir)["proves"]:
            yield case_dir.name, *entry.split(": ", 1)


def main():
    cmd, args = sys.argv[1], sys.argv[2:]
    if cmd == "run":
        case, run = {"name": Path(args[0]).name}, Path(args[1])
        try:  # a fault in reading the case, collecting or grading is no result, never a fail
            case = load(args[0])
            if len(args) > 2 and args[2]:
                collect(case, run, Path(args[2]))
            status, checks, info = grade(case, run)
        except Exception as error:
            status, checks, info = "none", {}, dict(provider="?", model="?", cost=0, seconds=0, body="", why=f"grader error: {error!r}")
        record(case, run, status, checks, info)
        bad = [f"{k}: {d}" for k, (ok, d) in checks.items() if not ok]
        extra = [info["why"]] if info.get("why") else []
        extra += [f"{info['counted']} lines match {case['count']}"] if "counted" in info else []
        extra += [f"verdict {d[4:]}" for k, (ok, d) in checks.items() if k.startswith("verdict ") and "|" in k and ok]
        extra += [f"{k}: {ok}" for k, (ok, _) in checks.items() if k.startswith("notes ")]
        print(f"{run.name:<36} {status.upper():<6} ${info['cost']:.2f}  " + "; ".join(extra + bad))
        sys.exit(EXIT[status])
    if cmd == "proves":
        missing = [f'{name}: {path} no longer says "{sentence}"; rerun the case, then update its proves= line'
                   for name, path, sentence in proved_sentences(args[1]) if sentence not in read(Path(args[0]) / path)]
        print("\n".join(missing) or "every proved sentence is in the kit")
        sys.exit(1 if missing else 0)
    if cmd == "changed":
        names = {name for name, path, sentence in proved_sentences(args[2]) if any(
            line.startswith("+") and sentence in line for line in subprocess.run(
                ["git", "-C", args[0], "diff", "-U0", args[1], "--", path], capture_output=True, text=True).stdout.splitlines())}
        print("\n".join(sorted(names)))
    if cmd == "verdict":
        before, after = int(args[0]), int(args[1])
        print("NOT PROVED" if after < 3 else "ALREADY HELD" if before >= 2 else "PROVED")


if __name__ == "__main__":
    main()
