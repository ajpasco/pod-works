"""Offline checks of render_check.py: it passes a known-good Clarity page and fails each planted fault. No model.

    python3 -I tests/role-eval/test_render_check.py

It renders in headless Chromium. Without one it fails, except on CI (CI or GITHUB_ACTIONS set) without
RENDER_TESTS=required, where it skips and says why; the checks that need no browser still run there. The kit's
own CI installs Playwright's headless shell on both runners and sets RENDER_TESTS=required.
"""
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import types
import urllib.parse
from html.parser import HTMLParser
from pathlib import Path

here = Path(__file__).resolve().parent
kit = here.parent.parent
checker = kit / "guides" / "design" / "render_check.py"
good = (here / "clarity" / "good.html").read_text()
scratch = Path(tempfile.mkdtemp())
fails = []


def page(name, html, tokens_json=None, list_first=None, look="clarity"):
    """A mockup in its own docs/ folder with the kit's current Clarity files in docs/design/. list_first puts
    components.css's .list rule before .group (True, as pod-works PR #60 orders it) or after it (False, as before)."""
    docs = scratch / name / "docs"
    (docs / "design").mkdir(parents=True)
    for file in ("tokens.css", "components.css", "tokens.json"):
        shutil.copy(kit / "guides" / "design" / look / file, docs / "design" / file)
    if tokens_json is not None:
        (docs / "design" / "tokens.json").write_text(tokens_json)
    if list_first is not None:
        css = (docs / "design" / "components.css").read_text().splitlines(keepends=True)
        rule = ".list { margin: 0; padding: 0; list-style: none; }\n"
        assert rule in css and ".group {\n" in css and ".group .list-item { padding-inline: 0; }\n" in css, "components.css moved on"
        css.remove(rule)
        at = css.index(".group {\n") if list_first else css.index(".group .list-item { padding-inline: 0; }\n") + 1
        css.insert(at, rule)
        (docs / "design" / "components.css").write_text("".join(css))
    (docs / "mockup.html").write_text(html)
    return docs / "mockup.html"


def run(mockup, env=None):
    out = subprocess.run([sys.executable, "-I", checker, mockup, "--json", mockup.with_suffix(".json")],
                         capture_output=True, text=True, env=dict(os.environ, **(env or {})), timeout=600)
    report = json.loads(mockup.with_suffix(".json").read_text())
    return out.returncode, out.stdout, report


def run_args(mockup, *extra):
    """With shot folders, run in scratch: a shot folder must lie inside the working folder, as run-role's do."""
    out = subprocess.run([sys.executable, "-I", checker, mockup, "--json", mockup.with_suffix(".json"), *map(str, extra)],
                         capture_output=True, text=True, timeout=600, cwd=scratch)
    saved = mockup.with_suffix(".json")
    return out.returncode, out.stdout, json.loads(saved.read_text()) if saved.exists() else {}


def check(name, got, want):
    if got != want:
        fails.append(f"{name}: got {got!r}, want {want!r}")


def pixel(png, x, y):
    """The RGB of one pixel of an 8-bit RGB or RGBA PNG, as Chromium writes them."""
    import struct
    import zlib
    width, height, depth, kind = struct.unpack(">IIBB", png[16:26])
    assert depth == 8 and kind in (2, 6), (depth, kind)
    data, at = b"", 8
    while at < len(png):
        size, name = struct.unpack(">I4s", png[at:at + 8])
        if name == b"IDAT":
            data += png[at + 8:at + 8 + size]
        at += 12 + size
    raw, step = zlib.decompress(data), 3 if kind == 2 else 4
    stride, prev, row = width * step, bytearray(width * step), None
    for r in range(y + 1):
        line = raw[r * (stride + 1):(r + 1) * (stride + 1)]
        f, row = line[0], bytearray(line[1:])
        for i in range(stride):
            a = row[i - step] if i >= step else 0
            b, c = prev[i], prev[i - step] if i >= step else 0
            if f == 1:
                row[i] = (row[i] + a) & 255
            elif f == 2:
                row[i] = (row[i] + b) & 255
            elif f == 3:
                row[i] = (row[i] + (a + b) // 2) & 255
            elif f == 4:
                pa, pb, pc = abs(b - c), abs(a - c), abs(a + b - 2 * c)
                row[i] = (row[i] + (a if pa <= pb and pa <= pc else b if pb <= pc else c)) & 255
        prev = row
    return tuple(row[x * step:x * step + 3])


def planted(html, before, add):
    assert before in html, before
    return html.replace(before, add + before, 1)


class Figures(HTMLParser):
    """The screens page read as a browser would: each part's figures as (caption, picture, link), the pictures'
    widths as drawn, every file it refers to and its tags."""

    def __init__(self, text):
        super().__init__()
        self.part, self.figure, self.parts, self.widths, self.refs, self.tags = None, None, {}, {}, [], set()
        self.feed(text)

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        self.tags.add(tag)
        if tag == "section":
            self.part = a.get("id")
            self.parts[self.part] = []
        elif tag == "figure":
            self.figure = ["", None, None, False]
        elif tag == "figcaption" and self.figure:
            self.figure[3] = True
        elif tag in ("img", "a"):
            ref = a.get("src" if tag == "img" else "href")
            self.refs.append(ref)
            if self.figure:
                self.figure[1 if tag == "img" else 2] = ref
            if tag == "img":
                self.widths[ref] = a.get("style", "")

    def handle_endtag(self, tag):
        if tag == "figcaption" and self.figure:
            self.figure[3] = False
        elif tag == "figure" and self.figure:
            self.parts[self.part].append(tuple(self.figure[:3]))
            self.figure = None

    def handle_data(self, data):
        if self.figure and self.figure[3]:
            self.figure[0] += data


# Without a browser, unreadable tokens or a missing mockup, the checker fails closed. These need no Chromium.
code, text, _ = run(page("no-chromium", good), {"CLARITY_CHROMIUM": str(scratch / "no-such-chromium")})
check("no Chromium: exit 2, FAIL", (code, "FAIL (not checked)" in text, "no Chromium at" in text), (2, True, True))
app = scratch / "Google Chrome for Testing"
app.write_text("#!/bin/sh\nexit 1\n")
app.chmod(0o755)
code, text, _ = run(page("full-app", good), {"CLARITY_CHROMIUM": str(app)})
check("a full browser app is not started: exit 2, FAIL", (code, "not a headless shell" in text), (2, True))
code, text, _ = run(page("bad-tokens", good, tokens_json="{not json"))
check("unreadable tokens.json: exit 2, not checked (never a finding for the drawer)",
      (code, text.startswith("render-check: FAIL (not checked)"), "unreadable token file" in text), (2, True, True))
missing = scratch / "missing" / "docs" / "mockup.html"
missing.parent.mkdir(parents=True)
code, text, _ = run(missing)
check("no mockup: exit 1, FAIL", (code, "no mockup at" in text), (1, True))

# The grader counts a checker that could not run as no result, never a pass.
spec = importlib.util.spec_from_file_location("grade", here / "grade.py")
gr = importlib.util.module_from_spec(spec)
spec.loader.exec_module(gr)
case = dict(gr.load(here / "cases" / "prd-clarity"), has=[], lacks=[], verdict="")


def graded(html, env=None):
    run_dir = scratch / f"graded{len(list(scratch.glob('graded*')))}"
    mockup = page(run_dir.name + "-page", html)
    shutil.copytree(mockup.parent, run_dir / "files" / "docs")
    (run_dir / "report.md").write_text("provider: claude\nverdict: done\n---\nDrew the mockup.\n")
    saved = dict(os.environ)
    os.environ.update(env or {})
    try:
        return gr.grade(case, run_dir)[0], run_dir
    finally:
        os.environ.clear()
        os.environ.update(saved)


check("grader: no Chromium is no result", graded(good, {"CLARITY_CHROMIUM": str(scratch / "no-such-chromium")})[0], "none")

# On Windows (native, Git Bash's msys or Cygwin) the checker cannot hand Chromium its pipe: it is not run, and says
# so, before it looks for a browser.
windows_run = """
import glob, json, os, re, runpy, shutil, signal, subprocess, sys, tempfile, urllib.parse, urllib.request
sys.platform = sys.argv[1]
sys.argv = sys.argv[2:]
runpy.run_path(sys.argv[0], run_name="__main__")
"""
for plat in ("win32", "cygwin", "msys"):
    win = subprocess.run([sys.executable, "-I", "-c", windows_run, plat, str(checker), str(page(f"windows-{plat}", good))],
                         capture_output=True, text=True, timeout=60)
    first = (win.stdout.splitlines() or [""])[0]
    check(f"on {plat}: not run, and says why", (win.returncode, first.startswith("render-check: FAIL (not checked) "),
          first.endswith(": Windows: the checker hands Chromium a pipe that only macOS and Linux can open")), (2, True, True))

# The reports run-role keeps in .pod/ name the mockup as given, relative to the project, and hold no home folder.
project = page("relative", good).parent.parent
(project / ".pod").mkdir()
out = subprocess.run([sys.executable, "-I", str(checker), "docs/mockup.html", "--json", ".pod/render-check.json",
                      "--shots", ".pod/screenshots/prd"], cwd=project, capture_output=True, text=True, timeout=600,
                     env={**os.environ, "HOME": str(project.parent), "CLARITY_CHROMIUM": str(project / "no-such-shell")})
saved = (project / ".pod" / "render-check.json").read_text() if (project / ".pod" / "render-check.json").exists() else ""
check("reports name the mockup relative to the project",
      ((out.stdout.splitlines() or [""])[0].startswith("render-check: FAIL (not checked) docs/mockup.html: "),
       json.loads(saved or "{}").get("mockup")), (True, "docs/mockup.html"))
check("reports hold no absolute path", [str(project.parent) in text for text in (out.stdout, saved)], [False, False])
# A home folder whose name is not ASCII stays out too, though JSON would write its letters as \\u escapes.
home = scratch / "Jos\u00e9 \u5c71\u7530"
home.mkdir()
out = subprocess.run([sys.executable, "-I", str(checker), "docs/mockup.html", "--json", ".pod/render-check.json"], cwd=project,
                     capture_output=True, text=True, timeout=600, env={**os.environ, "HOME": str(home), "CLARITY_CHROMIUM": str(home / "no-such-shell")})
saved = (project / ".pod" / "render-check.json").read_text()
check("a home folder named in letters beyond ASCII stays out of both reports",
      (["Jos" in text for text in (out.stdout, saved)], json.loads(saved)["error"]), ([False, False], "no Chromium at ~/no-such-shell"))
# A shot folder's old PNGs are removed, so one reached through a link (.pod/screenshots linked elsewhere), or not
# inside the working folder, is refused before anything is removed. These need no Chromium.
elsewhere = scratch / "elsewhere" / "prd"
elsewhere.mkdir(parents=True)
for name in ("keep-390.png", "keep-390-first.png", "index.html"):
    (elsewhere / name).write_bytes(b"kept")
(project / ".pod" / "screenshots").symlink_to(elsewhere.parent)
for name, given in (("linked ancestor", ".pod/screenshots/prd"), ("outside the working folder", str(elsewhere)),
                    ("the working folder itself", ".")):
    for flag in ("--shots", "--phone-shots", "--screens"):
        out = subprocess.run([sys.executable, "-I", str(checker), "docs/mockup.html", flag, given], cwd=project, capture_output=True,
                             text=True, timeout=600)
        check(f"{flag} {name}: refused, nothing removed", (out.returncode, "refusing to write screenshots" in out.stdout,
              sorted(p.name for p in elsewhere.iterdir())), (2, True, ["index.html", "keep-390-first.png", "keep-390.png"]))
(project / ".pod" / "screenshots").unlink()
# The screens page is handed to the founder, so one from an earlier run never outlives a run that could not render:
# its folder's old pictures and page are removed first, and no page is written.
old_screens = project / ".pod" / "screenshots" / "screens"
old_screens.mkdir(parents=True)
for name in ("index.html", "list-390.png", "list-1280.png"):
    (old_screens / name).write_bytes(b"old")
out = subprocess.run([sys.executable, "-I", str(checker), "docs/mockup.html", "--screens", ".pod/screenshots/screens"], cwd=project,
                     capture_output=True, text=True, timeout=600, env={**os.environ, "CLARITY_CHROMIUM": str(project / "no-such-shell")})
check("--screens, not rendered: old pictures and page removed, none written",
      (out.returncode, "no Chromium at" in out.stdout, sorted(p.name for p in old_screens.iterdir())), (2, True, []))
shutil.rmtree(project / ".pod" / "screenshots")

ci = os.environ.get("CI") or os.environ.get("GITHUB_ACTIONS")
spec = importlib.util.spec_from_file_location("clarity_check", checker)
cc = importlib.util.module_from_spec(spec)
spec.loader.exec_module(cc)
# A render error keeps the report's notes, the one that says the page was rendered without Chromium's sandbox first.
unsandboxed = types.SimpleNamespace(failures={}, notes=[f"rule {n}: tokens.json has no rule{n}, so not checked" for n in range(12)] +
                                    ["rendered without Chromium's sandbox, which would not start here (no user namespaces)"])
verdict, text = cc.report("docs/mockup.html", unsandboxed, [], [], "reading the page failed: TypeError")
check("a render error still says the sandbox was off", (verdict, text.splitlines()[1:2]),
      ("FAIL", ["note: rendered without Chromium's sandbox, which would not start here (no user namespaces)"]))
try:
    cc.find_chromium(None)
    browser = True
except cc.NotChecked as reason:
    browser = False
    if not ci or os.environ.get("RENDER_TESTS") == "required":
        # CI sets RENDER_TESTS=required where it installs the headless shell: a missing one fails, never skips.
        fails.append(f"no Chromium here, so the rendered checks cannot run{' (RENDER_TESTS=required)' if ci else ''}: {reason}")
    else:
        print(f"render check: rendered checks skipped on CI: {reason}")

if browser:
    # The known-good page: Clarity's own parts, light and dark, 390 and 1280, script off and on.
    code, text, report = run(page("good", good))
    check("good page passes", (code, report["failures"]), (0, []))
    check("good page has its sections", report["sections"], ["list", "form", "empty", "stats", "desktop"])
    check("good page renders six ways", len(report["renders"]), 6)
    status, run_dir = graded(good)
    check("grader: good page passes", status, "pass")
    check("grader: section screenshots saved", sorted(p.name for p in (run_dir / "shots").glob("list-*.png")), ["list-1280.png", "list-390.png"])

    # Every built-in look passes the known-good page drawn with its own parts: its phone type sizes, its own
    # icon-button corner and the shadows its components.css draws from its tokens.
    for other in ("minimal", "steel", "volt"):
        code, text, report = run(page(f"good-{other}", good, look=other))
        check(f"good page in {other} passes", (code, [f"{f['rule']}: {f['selector']} {f['value']}" for f in report["failures"]][:3]), (0, []))
    # A founder's own tokens.json in another shape never crashes the check: each rule whose tokens are missing is
    # skipped and said to be, and the rules that need no tokens still run.
    code, text, report = run(page("own-tokens", good, tokens_json='{"brand": {"blue": "#0055ff"}}'))
    check("own tokens.json: checked, not crashed", (code, report["error"]), (0, None))
    check("own tokens.json: each skipped rule is said", sorted(n.split(":")[0] for n in report["notes"] if n.endswith("so not checked")),
          sorted(["colour", "font", "type size", "line height", "radius", "button shape", "shadow", "group inset"]))
    check("own tokens.json: rules that need no tokens still run", len(report["renders"]), 6)
    # Phone colours the check cannot read, or shadows written as objects, skip their rule and say so.
    own = json.loads((kit / "guides" / "design" / "clarity" / "tokens.json").read_text())
    own["phone"]["color"]["light"]["ground"] = "var(--brand-ground)"
    own["shadow"]["light"]["2"] = {"y": "8px", "blur": "28px", "color": "rgb(0 0 0 / 0.14)"}
    code, text, report = run(page("own-phone-shadow", good, tokens_json=json.dumps(own)))
    check("own phone colours and object shadows: checked, each skipped rule said",
          (code, report["error"], sorted(n.split(":")[0] for n in report["notes"] if n.endswith("so not checked"))), (0, None, ["colour", "shadow"]))

    # One planted fault per rule: each must fail and name the element, the property, the value and what is allowed.
    style = "</style>"
    head = "<link rel=\"stylesheet\" href=\"design/tokens.css\">"
    planted_pages = {
        "off-palette colour": (planted(good, style, ".list-item-title { color: #1d2433; }\n"),
                               dict(rule="colour", property="color", value="#1D2433"), ".list-item-title"),
        "web font": (planted(planted(good, style, "body { font-family: \"Inter\", sans-serif; }\n"), head,
                             "<link rel=\"stylesheet\" href=\"https://fonts.googleapis.com/css2?family=Inter\">\n"),
                     dict(rule="font", property="font-family"), "Inter"),
        "off-scale size": (planted(good, style, ".list-item-meta { font-size: 13px; }\n"),
                           dict(rule="type size", property="font-size", value="13px"), ".list-item-meta"),
        "6px button radius at 1280": (planted(good, style, ".btn-primary { border-radius: 6px; }\n"),
                                      dict(rule="button shape", value="6px 6px 6px 6px"), "1280 light"),
        "pill button at 1280": (planted(good, style, ".btn:not(.btn-icon) { border-radius: var(--radius-pill); }\n"),
                                dict(rule="button shape", value="999px 999px 999px 999px"), "1280 light"),
        "low contrast": (planted(good, style, ".list-item-meta { color: var(--color-line); }\n"),
                         dict(rule="contrast", property="color on background"), ".list-item-meta"),
        "outside stylesheet": (planted(good, head, "<link rel=\"stylesheet\" href=\"https://cdn.example.com/kit.css\">\n"),
                               dict(rule="outside request", value="https://cdn.example.com/kit.css"), "page"),
        "missing tokens.css": (good.replace(head, ""), dict(rule="design files", value="design/tokens.css not loaded"), "page"),
    }
    for name, (html, want, where) in planted_pages.items():
        code, text, report = run(page(name.replace(" ", "-"), html))
        found = [f for f in report["failures"] if all(f.get(k) == v for k, v in want.items())]
        named = [f for f in found if where in f["selector"] or where in f["value"] or where in f["renders"]]
        check(f"{name}: fails", (code, report["verdict"]), (1, "FAIL"))
        check(f"{name}: names the fault", bool(named), True)
        if named:
            f = named[0]
            check(f"{name}: says what is allowed", bool(f["allowed"]) and bool(f["selector"]) and bool(f["value"]), True)
            check(f"{name}: printed", f"FAIL {f['rule']}: {f['selector']}" in text, True)
    # The pill is a radius token: only the desktop button rule catches it, and the phone capsule still passes.
    _, _, report = run(page("pill-only", planted_pages["pill button at 1280"][0]))
    check("pill at 1280: only the button rule, only on the desktop",
          sorted({(f["rule"], r.split()[0]) for f in report["failures"] for r in f["renders"]}), [("button shape", "1280")])
    # A phone screen drawn in a frame on the desktop page: the page sets Clarity's phone radius on a frame no
    # wider than a phone, so its buttons are capsules at 1280 as on a phone. Set on a wide box, it fails.
    frame = ('<div class="{0}" style="max-width: {1}px; --btn-radius: var(--radius-button-touch)">'
             '<button class="btn btn-primary">Save loan</button></div>\n')
    code, _, report = run(page("phone-frame", planted(good, "  </section>\n\n  <section id=\"form\"", frame.format("phone", 390))))
    check("a drawn phone frame keeps capsules at 1280", (code, report["failures"]), (0, []))
    _, _, report = run(page("wide-frame", planted(good, "  </section>\n\n  <section id=\"form\"", frame.format("wide", 900))))
    check("phone radius on a wide box fails at 1280", sorted({(f["rule"], f["selector"], r.split()[0]) for f in report["failures"]
                                                              for r in f["renders"]}), [("button shape", "#list button.btn.btn-primary", "1280")])
    # Low contrast in a token colour is not a colour failure.
    _, _, report = run(page("contrast-only", planted_pages["low contrast"][0]))
    check("low contrast is only a contrast failure", sorted({f["rule"] for f in report["failures"]}), ["contrast"])
    # A list that is also a group keeps the group's side padding only when .list comes before .group (PR #60):
    # with .list after it, the rows touch the card's edges, at 390 and at 1280.
    grouped = good.replace('<div class="group"><ul class="list">', '<ul class="list group">').replace("</ul></div>", "</ul>", 1)
    _, _, report = run(page("list-group-before", grouped, list_first=False))
    found = {(f["rule"], f["selector"], f["value"], r.split()[0]) for f in report["failures"] for r in f["renders"]}
    # On a desktop the group draws a 1px hairline (Clarity, 4c7873e), so the rows sit 1px in from its outer edge.
    check("list.group with .list after .group: rows touch the edge", {("group inset", "#list span.avatar", "0px", "390"),
                                                                     ("group inset", "#list span.avatar", "1px", "1280")} <= found, True)
    check("list.group with .list after .group: only that rule", sorted({f["rule"] for f in report["failures"]}), ["group inset"])
    code, _, report = run(page("list-group-after", grouped, list_first=True))
    check("list.group with .list before .group passes", (code, report["failures"]), (0, []))
    # The mechanical design checks: each planted fault fails its rule, named, and only that rule.
    row = '<div class="row">\n      <button class="btn btn-primary">Add item</button>'
    mechanical = {
        "small target at 390": (planted(good, row, '<div class="row"><a href="#form" class="t-small">Details</a></div>\n    '),
                                "touch target", "size", "390", "#list a.t-small"),
        "targets 4px apart at 390": (planted(good, row, '<div style="display:flex;gap:var(--space-1)"><button class="btn btn-secondary">Undo</button>'
                                             '<button class="btn btn-secondary">Redo</button></div>\n    '),
                                     "touch target", "distance to #list button.btn.btn-secondary \"Redo\"", "390", "#list button.btn.btn-secondary"),
        "page wider than the window": (planted(good, style, ".navbar { min-width: 480px; }\n"), "overflow", "page width", "390", "page"),
        "text cut off at 390": (planted(good, style, "#list > p.t-muted { white-space: nowrap; overflow: hidden; max-width: 6em; }\n"),
                                "overflow", "text cut off", "390", "#list p.t-muted.t-small"),
        "text out of its button at 1280": (planted(planted(good, style, "#list .spill { display: flex; gap: var(--space-2); max-width: 180px; } "
                                                           "#list .spill .btn-primary { flex: 1; }\n"), row,
                                                   '<div class="spill"><button class="btn btn-primary">Mark everything as returned</button>'
                                                   '<button class="btn btn-secondary">Edit</button></div>\n    '),
                                           "overflow", "text out of its box", "1280", "#list button.btn.btn-primary"),
        "emoji as an icon": (good.replace('<button class="btn btn-ghost">Clear done</button>', '<button class="btn btn-ghost">\U0001F5D1 Clear done</button>'),
                             "emoji icon", "text", "1280", "#list button.btn.btn-ghost"),
        "decorative gradient": (planted(good, style, "#form .card { background-image: linear-gradient(135deg, var(--color-primary), var(--color-accent)); }\n"),
                                "gradient", "background-image", "1280", "#form form.card.stack"),
        "glow blob": (planted(good, style, ".empty-icon { background-image: radial-gradient(var(--color-primary), transparent 70%); }\n"),
                      "gradient", "background-image", "1280", "span.empty-icon"),
        "blurred content": (planted(good, style, ".empty-icon { filter: blur(12px); }\n"), "gradient", "filter", "1280", "span.empty-icon"),
    }
    for name, (html, rule, prop, width, where) in mechanical.items():
        code, text, report = run(page(name.replace(" ", "-"), html))
        found = [f for f in report["failures"] if f["rule"] == rule and f["property"] == prop and where in f["selector"]
                 and any(r.split()[0] == width for r in f["renders"])]
        check(f"{name}: fails", (code, report["verdict"]), (1, "FAIL"))
        check(f"{name}: names the fault", bool(found), True)
        check(f"{name}: only that rule", sorted({f["rule"] for f in report["failures"]}), [rule])
        if found:
            check(f"{name}: printed", f"FAIL {rule}: {found[0]['selector']}" in text, True)
    # A link, button or field drawn under something else. The delete question as the third Claude run of
    # prd-clarity drew it (2026-12-14): on a phone the question rises from the bottom, and the page's own bar,
    # docked over the scrim, covers its Cancel and Delete. The page behind is inert, as a page behind a dialog is.
    ask_css = """  .ask-frame { position: relative; display: grid; height: 420px; overflow: hidden; background: var(--color-ground); }
  .ask-pane { display: flex; flex-direction: column; min-width: 0; overflow: auto; padding: var(--space-5) var(--space-4) 0; }
  .ask-pane .stack { flex: 1; }
  .ask-bar { position: sticky; bottom: 0; z-index: 1; display: flex; flex-wrap: wrap; gap: var(--space-3); padding: var(--space-4) 0;
    background: var(--color-ground); }
  .ask-scrim { position: absolute; inset: 0; display: grid; place-items: center; padding: var(--space-5); background: var(--color-scrim); }
  .ask-dialog { display: grid; gap: var(--space-5); width: min(100%, 420px); padding: var(--space-5); border-radius: var(--radius-lg);
    background: var(--color-elevated); box-shadow: var(--shadow-3); }
  .ask-actions { display: flex; justify-content: flex-end; gap: var(--space-3); }
  @media (max-width: 640px) {
    .ask-bar .btn { width: 100%; }
    .ask-scrim { place-items: end stretch; padding: var(--space-3); }
    .ask-dialog { width: 100%; }
    .ask-actions { flex-direction: column; }
    .ask-actions .btn { width: 100%; }
  }
"""
    ask_page = """  <section id="ask">
    <div class="ask-frame">
      <div class="ask-pane"{inert}>
        <div class="stack"><h2>Wingspan</h2><p>Lent to Priya on Nov 18.</p></div>
        <div class="ask-bar">{bar}</div>
      </div>
      <div class="ask-scrim">
        <div class="ask-dialog" role="alertdialog" aria-modal="true" aria-labelledby="ask-q">
          <h2 id="ask-q">Delete the loan of Wingspan?</h2>
          <div class="ask-actions"><a class="btn btn-secondary" href="#list">Cancel</a><a class="btn btn-danger" href="#list">Delete</a></div>
        </div>
      </div>
    </div>
  </section>
"""
    inert_bar = '<span class="btn btn-secondary">Mark as returned</span><span class="btn btn-ghost">Delete</span>'
    live_bar = '<a class="btn btn-secondary" href="#list">Mark as returned</a><a class="btn btn-ghost" href="#list">Delete</a>'

    def asking(css="", inert=' aria-hidden="true" inert', bar=inert_bar, scrim=True):
        html = planted(planted(good, style, ask_css + css), "</main>", ask_page.format(inert=inert, bar=bar))
        if not scrim:
            html = html[:html.index('      <div class="ask-scrim">')] + "    </div>\n  </section>\n</main>\n</body>\n</html>\n"
        return html

    code, text, report = run(page("bar-over-sheet", asking()))
    hidden = sorted((f["selector"], r.split()[0]) for f in report["failures"] if f["rule"] == "hidden target" for r in f["renders"])
    check("a bar over the sheet's buttons fails", (code, report["verdict"]), (1, "FAIL"))
    check("a bar over the sheet's buttons: Cancel and Delete at 390, only at 390",
          sorted(set(hidden)), [("#ask a.btn.btn-danger", "390"), ("#ask a.btn.btn-secondary", "390")])
    check("a bar over the sheet's buttons: only that rule", sorted({f["rule"] for f in report["failures"]}), ["hidden target"])
    check("a bar over the sheet's buttons: names the bar", all("div.ask-bar" in f["value"] for f in report["failures"]), True)
    check("a bar over the sheet's buttons: printed", "FAIL hidden target: #ask a.btn.btn-danger" in text, True)
    # The fix: the bar under the scrim. The page's own live buttons under the backdrop are covered on purpose.
    code, _, report = run(page("bar-under-scrim", asking(".ask-bar { z-index: auto; }\n", inert="", bar=live_bar)))
    check("the page's buttons under a dialog's backdrop pass", (code, report["failures"]), (0, []))
    # With no dialog, a bar docked in a pane that scrolls only covers what a person scrolls past it.
    tall = ".ask-pane .stack { flex: none; } .ask-pane .stack p { margin-bottom: 240px; }\n"
    code, _, report = run(page("bar-scrolled-past", asking(tall, inert="", bar=live_bar, scrim=False).replace(
        "<p>Lent to Priya on Nov 18.</p>", '<p>Lent to Priya on Nov 18.</p><a class="btn btn-secondary" href="#list">Edit</a><p>Returned by Dec 2.</p>')))
    check("a docked bar a person scrolls past passes", (code, report["failures"]), (0, []))

    # A page that pins data-theme fails: a mockup follows the device's mode. Its dark renders are still drawn
    # dark, so a fault only dark mode draws is found in the same pass; before, the pinned page was checked as
    # light twice, and then only noted.
    pinned = good.replace('<html lang="en">', '<html lang="en" data-theme="light">')
    code, text, report = run(page("pinned-light", pinned))
    check("a page pinned light fails on the pin alone, in its dark renders",
          (code, sorted((f["rule"], f["selector"], f["value"], r) for f in report["failures"] for r in f["renders"])),
          (1, [("pinned theme", "html", "light", "1280 dark"), ("pinned theme", "html", "light", "390 dark")]))
    check("a page pinned light: printed for the drawer to fix", "FAIL pinned theme: html: data-theme light" in text, True)
    code, _, report = run(page("pinned-dark", good.replace('<html lang="en">', '<html lang="en" data-theme="dark">')))
    check("a page pinned dark fails in its light renders",
          (code, sorted({(f["rule"], r) for f in report["failures"] for r in f["renders"]})),
          (1, [("pinned theme", "1280 light"), ("pinned theme", "1280 light script on"), ("pinned theme", "390 light"),
               ("pinned theme", "390 light script on")]))
    _, _, report = run(page("pinned-dark-fault", planted(pinned, style, ':root[data-theme="dark"] .list-item-meta { color: var(--color-line); }\n')))
    check("a fault only the dark mode draws is found on a page pinned light",
          sorted({(f["rule"], r) for f in report["failures"] for r in f["renders"]}),
          [("contrast", "1280 dark"), ("contrast", "390 dark"), ("pinned theme", "1280 dark"), ("pinned theme", "390 dark")])
    # The look reference: the look's own panel of the preview page, in screen-height tiles at both widths.
    ref = scratch / "look-ref"
    code, _, report = run_args(page("look-ref", good), "--look-shots", ref, "--preview", kit / "guides" / "design" / "preview.html")
    tiles = sorted(p.name for p in ref.glob("look-*.png"))
    check("look reference: tiles at 390 and 1280", (code, [t for t in tiles if t.startswith("look-390-")][:1], [t for t in tiles if t.startswith("look-1280-")][:1]),
          (0, ["look-390-1.png"], ["look-1280-1.png"]))
    check("look reference: noted", any(n.startswith("look reference: look-390-1.png") for n in report["notes"]), True)
    # A long name cut with an ellipsis inside a group is measured where it is drawn: it keeps the side padding.
    cut = planted(good, style, "#list .list-item-title { max-width: 8em; white-space: nowrap; overflow: hidden; text-overflow: ellipsis; }\n")
    code, _, report = run(page("ellipsis-in-group", cut))
    check("a name cut with an ellipsis in a group passes", (code, report["failures"]), (0, []))
    # The phone's first screens: the first 844px at 390 of each section's screen, with a bar stuck to the bottom of a
    # frame that hides its overflow drawn at the screen's foot, as a phone shows it; the folder's old ones are
    # removed. A screen drawn in such a frame, holding its own header, starts below a caption above it (as in a
    # framed mockup a real Claude run drew); a screen drawn with no frame, as several blocks, starts at its top, not
    # at its tallest block (as in a real Codex run's mockup, where every first screen had lost its top).
    phone = scratch / "phone-first"
    phone.mkdir()
    (phone / "gone-390-first.png").write_bytes(b"stale")
    rows = "".join(f'<li class="list-item"><span class="list-item-title">Row {n}</span></li>' for n in range(30))
    mark = '<div style="height: 24px; background: var(--color-primary)"></div>'
    docked = planted(planted(good, style, ".frame { overflow: hidden; } .bar { position: sticky; bottom: 0; padding: var(--space-3); "
                                          "background: var(--color-primary); }\n"), "</body>",
                     f'<section id="tall"><p class="t-small">A caption above the drawn screen, left out of the first screen.</p>'
                     f'<div class="frame">{mark}<header class="navbar"><h1 class="navbar-title">Rows</h1></header><ul class="list">{rows}</ul>'
                     '<div class="bar"><button class="btn btn-primary">Add a row</button></div></div></section>\n'
                     f'<section id="blocks"><a class="btn btn-ghost" href="#list">Books</a>{mark}<h2>Piranesi</h2>'
                     '<div class="card"><p>Reading status</p></div><div class="card" style="min-height: 900px"><p>Notes</p></div></section>\n'
                     '<section id="shelves"><div class="row"><h2>Reading log</h2><a class="btn btn-primary" href="#form">Add book</a></div>'
                     f'<div class="stack"><h3>Want to read</h3><div class="group"><ul class="list">{rows}</ul></div></div></section>\n'
                     '<section id="adding"><a class="btn btn-ghost" href="#list">Reading log</a><h2>Add book</h2>'
                     '<div class="card"><form class="stack"><label class="field-label" for="adding-title">Title</label>'
                     '<input class="input" id="adding-title" type="text"><label class="field-label" for="adding-author">Author</label>'
                     '<input class="input" id="adding-author" type="text"><button class="btn btn-primary">Save book</button></form></div></section>\n')
    full = scratch / "phone-full"
    code, _, report = run_args(page("phone-first", docked), "--phone-shots", phone, "--shots", full)
    sizes = {p.name: int.from_bytes(p.read_bytes()[20:24], "big") for p in phone.glob("*.png")}
    check("phone first screens: one per section, the tall one 844px, old ones gone",
          (code, sorted(sizes) == sorted(f"{s}-390-first.png" for s in report["sections"]), sizes.get("tall-390-first.png")),
          (0, True, 844))
    blue = tuple(int(c) for c in (0, 112, 235))
    check("phone first screens: the docked bar is drawn at the screen's foot", pixel((phone / "tall-390-first.png").read_bytes(), 4, 840), blue)
    check("phone first screens: a framed screen starts below its caption", pixel((phone / "tall-390-first.png").read_bytes(), 100, 4), blue)
    blocks = (phone / "blocks-390-first.png").read_bytes() if (phone / "blocks-390-first.png").exists() else b""
    check("phone first screens: a screen of several blocks keeps its back link and header",
          bool(blocks) and any(pixel(blocks, 100, y) == blue for y in range(0, 160, 4)), True)

    def top(png):
        data = png.read_bytes() if png.exists() else b""
        return [pixel(data, x, y) for x in (20, 100, 200, 300) for y in (2, 12, 24, 36)] if data else None
    check("phone first screens: frameless screens start at the section's top, the framed one below its caption",
          [top(phone / f"{s}-390-first.png") == top(full / f"{s}-390.png") for s in ("blocks", "shelves", "adding", "tall")],
          [True, True, True, False])
    # Section ids become file names. An id that is not a plain name fails as a finding and is never used as a
    # path; a link in a shot folder is never written through.
    id_shots = scratch / "id-shots" / "prd"
    id_shots.mkdir(parents=True)
    bad_ids = planted(good, "</body>", '<section id="../escaped"><p>Up a folder.</p></section>\n'
                                       '<section id="a/b"><p>In a folder.</p></section>\n')
    code, text, report = run_args(page("unsafe-ids", bad_ids), "--shots", id_shots, "--phone-shots", id_shots)
    check("unsafe section ids: each fails as a finding",
          (code, sorted(f["value"] for f in report["failures"] if f["rule"] == "section id")), (1, ["../escaped", "a/b"]))
    check("unsafe section ids: nothing written outside the shot folder",
          sorted(str(p.relative_to(scratch / "id-shots")) for p in (scratch / "id-shots").rglob("*") if p.is_file() and p.parent != id_shots), [])
    check("unsafe section ids: the plain ones are still shot", (id_shots / "list-390.png").is_file(), True)
    (id_shots / "gone-390.png").write_bytes(b"old")
    run_args(page("recapture", good), "--shots", id_shots)
    check("--shots removes the folder's old PNGs", (id_shots / "gone-390.png").exists(), False)
    kept = scratch / "id-shots" / "kept.png"
    kept.write_bytes(b"kept")
    linked = scratch / "id-linked"
    linked.mkdir()
    (linked / "list-390.png").symlink_to(kept)
    code, text, _ = run_args(page("linked-shot", good), "--shots", linked)
    check("a link in the shot folder is removed with the old PNGs, never written through",
          (code, kept.read_bytes() == b"kept", (linked / "list-390.png").is_symlink()), (0, True, False))
    (scratch / "id-folder-link").symlink_to(scratch / "id-shots")
    code, text, _ = run_args(page("linked-folder", good), "--shots", scratch / "id-folder-link")
    check("a shot folder that is a link is refused", (code, "link" in text), (2, True))
    code, text, _ = run_args(page("linked-screens", good), "--screens", scratch / "id-folder-link")
    check("a screens folder that is a link is refused", (code, "refusing to write screenshots" in text and "is a link" in text), (2, True))
    # --screens: one page for the founder with every screen in a browser window at 1280 and on a phone at 390, each
    # named by the mockup's own link to it (never one inside the screen itself), else its first heading, else its
    # id. Each picture links to its PNG and the page to the mockup. Old pictures and an old page are removed, and
    # a page planted as a link is never written through.
    opening = '<div class="row"><a class="btn btn-ghost" href="#form">Add &lt;item&gt; &amp; more</a></div>\n  '
    named = planted(planted(good, '<section id="list">', opening), '<div class="band card">',
                    '<a class="btn btn-ghost" href="#stats">This screen</a>\n    ')
    screens = scratch / "screens-out" / "screens"
    screens.mkdir(parents=True)
    (screens / "gone-1280.png").write_bytes(b"old")
    kept_page = scratch / "screens-out" / "kept.html"
    kept_page.write_text("kept")
    (screens / "index.html").symlink_to(kept_page)
    mockup = page("screens", named)
    code, _, report = run_args(mockup, "--screens", screens)
    ids = report.get("sections", [])
    names = ["Groceries", "Add <item> & more", "empty", "Spending", "Shared with"]
    written = (screens / "index.html").read_text() if (screens / "index.html").is_file() else ""
    seen = Figures(written)
    check("--screens: the page and both pictures of every screen, old ones gone, nothing written through a link",
          (code, ids, sorted(p.name for p in screens.iterdir()), (screens / "index.html").is_symlink(), kept_page.read_text()),
          (0, ["list", "form", "empty", "stats", "desktop"], sorted(["index.html"] + [f"{s}-{w}.png" for s in ids for w in (390, 1280)]),
           False, "kept"))
    check("--screens: every screen in a browser at 1280, in the mockup's order, named by its link, else heading, else id",
          seen.parts.get("browser"), [(n, f"{s}-1280.png", f"{s}-1280.png") for s, n in zip(ids, names)])
    check("--screens: every screen on a phone at 390, in the same order and names",
          seen.parts.get("phone"), [(n, f"{s}-390.png", f"{s}-390.png") for s, n in zip(ids, names)])
    check("--screens: names are escaped", ("Add &lt;item&gt; &amp; more" in written, "<item>" in written), (True, False))
    files = [r for r in seen.refs if r and not r.startswith("#")]
    check("--screens: every file the page refers to is there",
          (bool(files), [r for r in files if not (screens / urllib.parse.unquote(r)).is_file()]), (True, []))
    check("--screens: the page links to the mockup",
          [r for r in files if (screens / urllib.parse.unquote(r)).resolve() == mockup.resolve()], [os.path.relpath(mockup, screens)])
    # A desktop picture is drawn at its width's share of 1280, so a screen narrower than the window stays true to scale.
    check("--screens: desktop pictures true to scale",
          [seen.widths.get(f"{s}-1280.png") == "width:%.2f%%" % (int.from_bytes((screens / f"{s}-1280.png").read_bytes()[16:20], "big") / 12.8)
           for s in ids], [True] * 5)
    check("--screens: no script, nothing from the network, light only",
          ("script" in seen.tags, "://" in written, "color-scheme:light" in written, "light mode" in written), (False, False, True, True))
    (screens / "index.html").write_text("from the run before")
    code, _, _ = run_args(page("screens-fail", planted_pages["off-palette colour"][0]), "--screens", screens)
    check("--screens: a FAIL still writes the page",
          (code, "<figure" in (screens / "index.html").read_text(), (screens / "list-390.png").is_file()), (1, True, True))
    # The page reads only its own folder: a file outside docs/ is refused and named, relative to the mockup.
    (scratch / "outside-secret.png").write_bytes(b"x")
    peek = planted(good, "</body>", '<section id="peek"><img src="../../outside-secret.png" alt="A file from outside"></section>\n')
    code, text, report = run(page("outside-file", peek))
    check("a file outside the mockup's folder is refused and named",
          (code, sorted({f["value"] for f in report["failures"] if f["rule"] == "outside request"})), (1, ["../../outside-secret.png"]))
    check("no absolute path in its findings", any(str(scratch) in line for line in text.splitlines() if line.startswith("FAIL ")), False)
    # WebRTC sends no UDP: a script-on page that gathers ICE candidates against a local STUN listener reaches nothing.
    import socket
    import threading
    udp = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
    udp.bind(("127.0.0.1", 0))
    udp.settimeout(0.5)
    heard = []

    def listen(stop):
        while not stop.is_set():
            try:
                heard.append(udp.recvfrom(2048)[1])
            except socket.timeout:
                pass
    stop = threading.Event()
    listener = threading.Thread(target=listen, args=(stop,), daemon=True)
    listener.start()
    rtc = ("<script>const pc = new RTCPeerConnection({iceServers: [{urls: 'stun:127.0.0.1:%d'}]}); pc.createDataChannel('x'); "
           "pc.createOffer().then((o) => pc.setLocalDescription(o));</script>\n" % udp.getsockname()[1])
    run(page("webrtc", planted(good, "</body>", rtc)))
    stop.set()
    listener.join()
    udp.close()
    check("WebRTC sends no UDP", heard, [])
    # Chromium's sandbox stays on where it starts; where it cannot (Linux as root, or no user namespaces), the
    # report says so.
    code, text, report = run(page("sandbox", good))
    check("the report says whether the sandbox was on", report.get("sandbox") in (True, False), True)
    if report.get("sandbox") is False:
        check("no sandbox is said plainly", any("sandbox" in n for n in report["notes"]), True)
    elif not sys.platform.startswith("linux"):
        check("the sandbox is on off Linux", report.get("sandbox"), True)
    # Stopped by its time limit (run-role sends TERM), the checker ends its Chromium and exits 2, not checked.
    stop_tmp = scratch / "stop-tmp"
    stop_tmp.mkdir()
    slow = page("stopped", planted(good, "</body>", "<script>addEventListener('load', () => { for (;;) {} });</script>\n"))
    proc = subprocess.Popen([sys.executable, "-I", checker, slow], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                            env=dict(os.environ, TMPDIR=str(stop_tmp)))
    import time
    time.sleep(4)
    proc.terminate()
    try:
        out, _ = proc.communicate(timeout=20)
    except subprocess.TimeoutExpired:
        proc.kill()
        out, _ = proc.communicate()
    time.sleep(1)
    left = [line for line in subprocess.run(["ps", "-axo", "pid=,command="], capture_output=True, text=True).stdout.splitlines()
            if str(stop_tmp) in line]
    check("stopped by TERM: exit 2, FAIL (not checked), no Chromium left",
          (proc.returncode, "FAIL (not checked)" in out, left), (2, True, []))
    for line in left:  # only the Chromium this test started, by its own profile folder
        os.kill(int(line.split()[0]), 9)
    # A mockup must draw its screens: a page with no section[id], or one whose sections are all hidden, fails; so
    # does one hidden section (script off, where every section must show).
    body_at = good.index("<body")
    empty = good[:body_at] + "<body></body>\n</html>\n"
    code, _, report = run(page("empty", empty))
    check("an empty page fails", (code, [f["value"] for f in report["failures"] if f["rule"] == "hidden section"]),
          (1, ["no section[id] is drawn"]))
    code, _, report = run(page("all-hidden", planted(good, style, "section[id] { display: none; }\n")))
    check("a page whose sections are all hidden fails", (code, "no section[id] is drawn" in [f["value"] for f in report["failures"]]), (1, True))
    code, _, report = run(page("one-hidden", planted(good, style, "#stats { visibility: hidden; }\n")))
    check("one hidden section fails, named", sorted({(f["rule"], f["selector"]) for f in report["failures"]}),
          [("hidden section", "section#stats")])
    # A section that only takes room draws nothing: it fails as empty, though it has a size. One set to
    # display: contents is drawn by what it holds, and shot from that box.
    code, _, report = run(page("sized-empty", planted(good, "</main>", '<section id="blank" style="height: 400px"><div style="height: 200px"></div></section>\n')))
    check("a section that only takes room fails as empty", (code, sorted({(f["rule"], f["selector"]) for f in report["failures"]})),
          (1, [("hidden section", "section#blank")]))
    contents_shots = scratch / "contents-shots"
    code, _, report = run_args(page("contents", planted(good, "</main>", '<section id="x" style="display:contents">Content</section>\n')),
                               "--shots", contents_shots)
    check("a section set to display: contents passes, and is shot",
          (code, report["failures"], sorted(p.name for p in contents_shots.glob("x-*.png"))), (0, [], ["x-1280.png", "x-390.png"]))
    # A button half cut off by a box that hides its overflow is not drawn whole: it fails as a hidden target.
    clipped = planted(good, "</main>", '<section id="clip"><div class="clip-box"><button class="btn btn-primary">Save item</button></div></section>\n')
    code, _, report = run(page("clipped", planted(clipped, style, ".clip-box { height: var(--space-4); overflow: hidden; }\n")))
    check("a button cut off by its box fails as a hidden target",
          (code, sorted({(f["rule"], f["selector"]) for f in report["failures"]})), (1, [("hidden target", "#clip button.btn.btn-primary")]))
    # A page that breaks the collector with its own script is a render error: FAIL.
    code, text, report = run(page("render-error", planted(good, "</body>", "<script>window.getComputedStyle = null;</script>")))
    check("render error: exit 1, FAIL", (code, "reading the page failed" in text), (1, True))
    if report.get("sandbox") is False:
        check("render error: still says the sandbox was off", "note: rendered without Chromium's sandbox" in text, True)
    status, _ = graded(planted_pages["off-palette colour"][0])
    check("grader: a planted fault fails", status, "fail")

shutil.rmtree(scratch)
if fails:
    print("\n".join(fails))
    sys.exit(1)
print("render check: all checks passed" + ("" if browser else " (rendered checks skipped on CI)"))
