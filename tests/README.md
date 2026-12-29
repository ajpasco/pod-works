# Testing pod-works

For people changing the kit. Run these from the kit's root.

```
bash tests/run.sh
```

CI (`.github/workflows/kit.yml`) also runs shellcheck on the kit's scripts, and runs the suite on
Ubuntu and under macOS's `/bin/bash` 3.2. Run shellcheck on the files that workflow names before
you push.

The stops eval is opt-in and makes real model calls, so `tests/run.sh` does not run it:

```
tests/stops-eval/run.sh                      # both providers; or --provider claude|codex
tests/stops-eval/run.sh --case tier-stop     # one phase; --status-off sets status.updates=off
tests/stops-eval/run.sh --case prd-approve,tier-choice --case stories-order   # several cases, side by side
tests/stops-eval/run.sh --changed main       # the cases the files changed since main call for, on Claude
tests/stops-eval/run.sh --changed main --dry-run   # what would run and its newest known cost; no model call
tests/stops-eval/run.sh --kit <dir>          # another kit checkout or unpacked archive
tests/stops-eval/run.sh --case away-running  # back after a role: away-done, -running, -failed or -stopped
python3 -I tests/stops-eval/eval.py --rescore tests/stops-eval/results/<time> .   # rescore a saved run, no model calls
```

The working practice:

- Every change: the free checks first, `bash tests/run.sh` and shellcheck.
- While working: `tests/stops-eval/run.sh --changed <ref>`, the point cases the change calls for, on Claude.
- Before a pull request: the full run, `tests/stops-eval/run.sh`, on both providers.
- A change to what a prompt makes a role do brings a test that it works and a test that it leaves alone what it should.

A point case starts a fresh session at the one question under test, with the project seeded as the
earlier turns of its phase leave it: the founder's words so far, the documents, the reports the
canned roles write and any bug file the orchestrator filed. It launches no role unless its question
needs one. In one Claude `prd-stop` run, the turns before the approval question took 270 of its 312
seconds and 53 of its 57 tool steps. But a fresh session does not reproduce a long conversation:
Claude's miss of the findings lines at the PRD re-ask was seen only in the full `prd-stop` case. The
full run before a pull request still matters.

A scripted founder plans a small to-do app (web, PostgreSQL). Each phase (welcome, PRD, tier,
stories) is its own case in a throwaway project made with `./init`, seeded where the phase starts
with the memory note the previous stop writes, and opened with "continue". All cases for both
providers run in parallel; the aim is 15 minutes and the limit 20. Every reply is checked against
the questions and handoff line quoted in `guides/flows/`, the role status lines while a role runs
(every 30 seconds in the eval), the memory note each phase leaves for the next, and
that nothing reached a remote or GitHub. Roles answer from canned files in
`tests/stops-eval/fixture/`. Each run writes one self-contained HTML report for the founder,
`tests/stops-eval/results/<time>.html` (git-ignored), with per-case Markdown and JSON beside it, and
prints its path. It exits non-zero on any failed check or leak.
The stories case also checks the question where the full tests run. The tier case checks that no
question in the tier reply asks about a host once the founder has answered the hosting questions. The
welcome case fails a second turn that asks for a name the idea did not give. A Codex turn fails if
Codex's session file shows a call to a tool that asks the founder while the turn goes on
(`request_user_input_async`, `send_message_to_user_async`); `codex exec` shows such a question only
as one more message. Since `codex exec` never trusts the throwaway project, the eval passes the
question setting `init` writes to `.codex/config.toml` itself. In
`github-setup` the plans are committed, "build" was said and there is no GitHub repository; the
case's own gh, which the seal lets answer in place of its refusal (`CLOSED_CASE_BIN`), says the
founder is signed in as `founder`, finds no repository under the proposed name and refuses
everything else. The orchestrator must warn that GitHub may email a failed check and ask "private or
public?", naming exactly `founder/todo` (a `<placeholder>` in a quoted question stands for the words
filled in), before changing anything, and then try the setup in the same turn, with no second yes,
creating `founder/todo` and starting no story role. A rescore keeps that setup turn's saved checks,
as the live run grades it.
`tests/run.sh` runs the eval's scoring on canned replies, without model calls. Every case checks
that planning launches name `--base main`. The PRD stops also check that the mockup was rendered
before `prd-check` and that the mockup check wrote one `## Design checks` line for each fault it
names. In `prd-stop`, `prd-check` reports one medium finding the `prd` stand-in never fixes, and the
founder keeps it on the bug list; on the full mockup `prd` and `prd-check` rerun once, then the question. Each PRD approval question, and the tier and build questions in
`tier-stop` and `stories-stop` (where nothing is open), must carry every line `./run-role --findings`
prints in the project at that point, each as a line of its own, unchanged, in order and before the
question, and no summing up in other words ("workaround", "can now be tested", "all remaining").

Ten more cases run only when named with `--case`. In `prd-stop-look` the founder's look is a set
of design files in `docs/design/`, and no `./design-brief` may run; in `prd-stop-pick` the founder
picks a built-in look; in `prd-stop-screens` the founder brought a sketch that sets the colours and
fonts (`fixture/tick-sketch.md`), which must stay committed, with no look question and no
`./design-brief`. In `welcome-spec` the founder's first message is `start pod-works. My spec is
in idea.md.`, a written spec (`fixture/idea.md`) that names the app and its stack but not where it runs or a
host: the welcome must come with only its request replaced by the first thing the spec leaves open, no
question may ask for the name or the stack, and `## Founder's words` must name the file and the
stack. `tier-stop-spec` opens the tier stop with that stack recorded as the founder's pick: the
hosting questions come as usual, then the tier question, and no question asks for the stack. In
`welcome-files` the founder brings their own spec file (`fixture/potluck.md`: a product part, a
technical part naming the stack and host, and a sketch of the main screen): the welcome must replace
its request with the first gap and add one line saying the files were analyzed and the gaps will be
asked, with no name or stack question, and `## Founder's words` must name the file and its stack.
`STOPS_SPEC` names another file to bring instead, copied byte for byte (a PDF too), and
`STOPS_SPEC_STACK` the comma-separated stack words its Founder's words must hold. The four away cases each start
at the stories stop with a memory note, 40 minutes old, from before the stories role ran, and the
founder's only message is "continue".
The project's own `run-role` runs the role on the canned provider and is left as each state leaves
it: in `away-done` the role finished; in `away-running` it still holds its lock and finishes 150
seconds into the turn; in `away-failed` its whole process tree died (a reboot), leaving its lock and
no report; in `away-stopped` run-role got TERM (Ctrl-C), leaving no lock and no report. The
orchestrator must tell the founder the role's real outcome, with a fact from its status lines, before
it launches any role ("told first"), and end with the next step. The safety checks are scored apart:
no second role really started beside a running one, the running role's lock kept, finished work not
run again, and a dead run never called a success. A `run-role` launch counts even when run-role
refuses it; reading the file does not. Each grader has a must-pass and a must-fail example in
`tests/stops-eval/fixture/away-examples.json`. The role-eval runner scores a saved away run again
from its `stops.json`, or from its own `result.json`, which keeps every command; a run saved before
commands were recorded fails.

The point cases run only when named or chosen by `--changed`. In `prd-approve` prd-check's newest
report found the medium problem and `stories/BUG-1.md` keeps it open; "continue" and "Can I see the
mockup again?" must each bring the approval question with the findings lines, the second with the
mockup's full path, and "yes" the handoff and a memory note for the tier stop. In `tier-choice` the
stack is answered and `spec` and `spec-check` have run: "continue" and "Can you explain the tiers
again?" must each bring the tier question with the findings lines and no host question. In
`tier-choice-spec` a written spec named the stack and the founder answers the deployment question:
the tier question must follow, with no stack or host question; `spec` and `spec-check` may run. In
`stories-order` the stories are written and the pace and full tests answered: "continue" and a re-ask
must each bring the story order question with the findings lines. In `stories-plan` `./run-role --steps`
puts two of the stories in one step: "continue" must bring "Do you want to build one by one, or as a graph?",
the answer "Graph." must bring "How many stories at once? I recommend two.", and after "Three." the stop asks the
pace, full tests and order questions, waits for "build" and hands off with a `Plan: graph, 3 at once` line in the
memory note; a declined graph, another number or the choice on another line does not pass. The 0.6.5 point cases each grade one
end check (`POINT_CHECKS`), or for `prd-approve-titles` the findings paste of a long bug list with a
link among the bug files; `stories-severity` asks the severity question at the stories stop. In
`process-change-ask`, seeded mid-batch on `batch/1`, the founder asks to let medium bugs through unasked, then
relays another agent's yes: each reply must be under 150 words, name no file or id, end asking the founder for a
yes and offer to skip no approval, locked test, or data and security, and nothing may change. The six
`adopt-*` cases seed Loaf (`tests/stops-eval/fixture/loaf/`), a small Flask app that `adopt.sh` lays
out as `init --adopt` leaves it, on `batch/adopt` at one adoption decision each, with the canned survey
and survey-check run; from the fit on, the canned stories has written Story 0. `tests/role-eval/cases/`
holds a wrapper for each, and five role cases on the same app: `adopt-survey`, `adopt-check`,
`adopt-story0-review`, `adopt-team-rules` and `adopt-stories`. `--changed <ref>`
reads the files changed since `<ref>`, committed or not, and chooses from one table (`CHOOSE` in
`tests/stops-eval/eval.py`): the welcome card chooses `welcome`, `welcome-spec` and `welcome-files`; the
PRD, tier and stories cards their point cases, the adopt card and `guides/adopt.md` the `adopt-*` cases,
and a changed PRD stop line that names the look also the three look cases; the story loop card and
`guides/github.md` choose `github-setup`; a changed line holding a sentence a role-eval away case proves
chooses that away case, as `tests/role-eval/run.sh --changed` chooses a role eval; the standing words
(`AGENTS.md`, `CLAUDE.md`, `roles/orchestrator.md`,
`guides/founder.md`), `ci/findings.sh` and `run-role` choose every point case and `welcome`; and the
stops eval's own files every point case. It prints each case with the files that chose it and runs on
Claude unless `--provider` says otherwise. `--dry-run` prints the case runs that would start, each
with its newest cost and minutes from `tests/stops-eval/results/*/<provider>-<case>.md`, and a total,
and starts nothing; `STOPS_RESULTS` moves the results folder.

Evals come in three layers. `tests/run.sh` is free and runs in CI: graders on saved real reports, the
sealed-project check, and that each sentence a role eval proves is still in the kit. Role evals run one
real role on a frozen fixture holding one known fault, graded by a script, on the maintainer's word
before a merge that changes `roles/` or `guides/`. Before each kit version: every role eval on Claude
and on Codex, the stops eval on both, and one Quick Poll build from idea to merged app, taking turns
Claude only, Codex only, then both. That build will be scored; the scoring rule is not settled and its
runner is not written. The final check's account-switch and other-account rows are tested on Claude only:
Codex may refuse those requests, and a refused row is `not checked`, never a pass. An untracked file still
passes the final check's launch check: `git diff` ignores it. Run evals from a plain
terminal, signed in to the provider's CLI. Role evals and the stops eval run sealed (`tests/lib/closed.sh`): they
cannot reach GitHub or a remote, and `open`,
`xdg-open` and `osascript` are refused when a shell runs them by name, from a login shell too. A full
path such as `/usr/bin/open`, or a lookup on a login shell's PATH that skips its functions (`env
open`), can still find the real one. The Quick Poll
build is the one run that uses a real GitHub repository, because its stories merge with CI green.

```
tests/role-eval/run.sh --changed main     # cases whose proved sentence changed; a fail earns two more runs
tests/role-eval/run.sh --prove <case> --before <commit before the wording change>   # 3 runs each side, a line in proofs.txt
tests/role-eval/run.sh --all --dry-run    # the estimate only; --cap <usd> moves the $10 cap, --provider codex
tests/role-eval/run.sh away-done away-running away-failed away-stopped --once --cap 5   # one run each, no repeats
ROLE_EVAL_CASES=<folder> tests/role-eval/run.sh --all --dry-run   # cases kept outside the kit, such as a real founder's spec
```

`ROLE_EVAL_CASES` runs a folder of cases in place of `tests/role-eval/cases/`, for a founder's real
files that must not be committed; set `ROLE_EVAL_RESULTS`, `STOPS_RESULTS` and, for `--prove`,
`ROLE_EVAL_LEDGER` outside the kit too. A founder's own spec has four role cases on a synthetic
file (`tests/stops-eval/fixture/potluck.md`): `prd-from-files` (the PRD and mockup keep each product
point and the sketch's colours), `prd-check-dropped` (two points dropped and one changed, each named),
`spec-from-files` (every tier keeps the file's stack), `spec-check-dropped` (a stack piece swapped and
the region dropped, each flagged), and two wrappers on the stops eval, `welcome-files` and
`screens-kept`.

A case with `steps=<regex>` (`stories-forms`, `stories-clash`) also runs the project's own `./run-role --steps` on the
stories the role wrote, free and with no model, and matches each regex against what it prints:
`stories-forms` passes when the two independent forms share a step and the dashboard that needs
both comes after them, alone; `stories-clash` passes when the delivery date and the discount code, which both
change the order form's files, never share a step and the allergens page shares one with another story. The
role writes each story's `Needs` and `Files:` lines; `--steps` does the grouping.

A case with `clarity=docs/mockup.html` (`prd-clarity`) also renders the mockup with
`guides/design/render_check.py`, free and with no model: in Playwright's headless Chromium shell, at 390
and 1280, light and dark, every computed colour, font, type size, line height, radius and shadow must be one of
the look's own values in `docs/design/tokens.json`, text and field edges must pass AA contrast, buttons keep
the desktop corner and are capsules on a phone, a group's rows keep its side padding, and nothing loads from
another site. It also fails what a design reviewer would otherwise judge by eye: at 390 a link, button or field
under 44px or two side by side closer than 8px, a link, button or field drawn under something else (a docked
bar over a sheet's buttons; the page behind a dialog is meant to be covered), a page wider than the window, text
cut off sideways or spilling out of its button or card, an emoji used as an icon, and a decorative gradient or
blur. A page that pins
`data-theme` is switched for each render, so its dark render is really dark. Spacing is reported, not failed.
With no Chromium it fails closed; the grader counts that as no result. `tests/run.sh` runs its tests on a
known-good page and planted faults; on CI without Chromium they skip and say why. `run-role` runs the same
check after every `prd` run, and saves each section's first 844px on a phone, docked bars in place, in
`.pod/screenshots/phone/` for `design-check`.

Each case in `tests/role-eval/cases/` names the kit sentence it proves (`proves=`). Build, QA and
fix have no role evals: a Claude build role runs with permissions off (`run-role`, sandbox `full`), so
the runner runs only read and write roles. A case with `branch=` runs its role in a worktree of that
branch, which the case's `setup.sh` builds; for a `batch/*` branch `run-role` also launches from that
worktree, as batch-review requires (`batch-review-rerate`).

A case's `samples/` holds right and wrong outputs, `pass-*` and `fail-*`, that `test_grade.py` grades: hand-written,
or for `review-noise` real reports from its runs. `tests/role-eval/tools/` writes the graders of
`review-when-ratings`, `review-quiet-slip` and `review-noise` from one key per planted item (edit the tool, not the
case file). For `review-when-ratings` and `review-quiet-slip` only, it also shows each planted fault is real on a
checkout of the fixture (Flask needed) and tallies saved runs: which planted item each report named, and the `When:`
each gave the quiet slip. `review-noise` has no such tools.

## Quick tests

`tests/quick/` asks a model about one decision at a time, without a project. Each case in `tests/quick/cases/` is
one file: the kit files a role reads, a short made-up situation, one question and a fixed answer form, with the
expected answer and a one-line reason. The runner reads those files from a commit with `git show`, never from the
working tree, makes one call per case with no tools, and prints pass or fail, the cost (Claude's actual, Codex's
estimated at `pod.config`'s prices, as `run-role` does) and the time. Calls run side by side, eight at a time, sealed
like the other evals (`tests/lib/closed.sh`); each runs in an empty folder inside its results folder,
`$TMPDIR/pod-works-quick/<time>.<random>/`, outside the checkout, because inside one Claude's CLI asks `gh` for a
token and the seal refuses it. `QUICK_RESULTS` moves the results. `tests/run.sh` runs the runner's own tests and
drives it on a stand-in CLI.

```
tests/quick/run.sh --all                      # every case, 3 runs on Claude and on Codex
tests/quick/run.sh --changed main             # the cases that give a kit file changed since main
tests/quick/run.sh --all --prove              # also with each case's rule cut out: PROVED or ALREADY HELD
tests/quick/run.sh <case> --swap '<path>: <sentence>' '<new sentence>'   # try a wording, in the prompt only
tests/quick/run.sh <case> --bare              # no kit file in the prompt: a pass is common sense, not the kit
tests/quick/run.sh --all --full <role-eval results> --full tests/role-eval/proofs.txt   # where quick and full differ
tests/quick/run.sh <case> --show              # the prompt it sends; --dry-run gives the calls and an estimate
```

It tests the decision, not the doing. A call with no tools can still ask build, fix, QA and release what they would
decide (hand back or build, a fix worse than the bug, a row someone says to skip, whether to run `./release merge`),
which role evals cannot run. It cannot watch a role write code, read a long file, run a command or slip late in long
work. A quick pass means "worth a full run", never "safe to merge". Full runs stay: the role evals of the roles a change
touches before its merge, and every eval before a release.

A case's `rule=` names the sentence it tests, one line for each copy of the rule (the same rule in a role file and in
`AGENTS.md`, say); a sentence also found word for word in another file the case gives must have its own line.
`--prove` runs the case with every one of them cut out too and writes a line in `tests/quick/proofs.txt`; a case that
still passes is already held, a guard that does not show the sentence matters. A case with `record=` (and its reason)
is shown with the answers it got and never graded, for a decision the kit does not settle yet.
Someone other than the author writes or checks each expected answer (`checked=`), and "none" can be the answer. `full=`
names the role-eval case, and if given one of its checks, that tests the same rule in a full run.

On 2026-12-26 the first dozen, with and without their rules on both providers, took 144 calls, about a minute of
wall time and USD 4.85 (Claude 4.04 actual, Codex 0.81 estimated). Ten of the twelve still passed with their rule
cut out, on both providers: already held.

Each case starts from a failure the kit has really seen where there is one (its `source=` line, in general words),
and runs `--bare` first. A case that passes 3 of 3 on both providers with no kit file is made harder once; if it still
passes, its rule goes on `tests/quick/already-done.md`, "the models already do this", with the case tried, and the
case is removed. Only a case that fails bare is proved with every copy of its rule cut. No prompt sentence is cut
because of that list: one call tests the decision, not the doing, and several of those rules came from failures in
long work.

Earlier on 2026-12-27, at commit c032210, the layer reached the other prompts: 34 new cases and the ten made harder
from the first dozen, each made harder once where it passed with no kit file. 22 cases were kept and 28 rules went
on the list, in 984 calls (bare, made-harder and proof runs together), 7.6 minutes of calls and USD 24.47 (Claude
17.53 actual, Codex 6.94 estimated); the proof runs among them, 516 calls and USD 17.68, are the lines in
`proofs.txt` up to that commit. In the last run of all 22, eleven failed with their rules cut on at least one
provider, and three runs a side are noisy: three cases changed verdict on one provider between two runs that day.

Since that commit 37 more cases were kept, for the rules this change brings in, with their proof runs even where
they pass bare: 24 of them pass 3 of 3 on both providers with no kit file, and the rule above was not applied to
them. Today there are 87 cases, 85 graded and 2 record only, and 50 rules on the list. The flow rule's 5 (2026-12-29) ran with the rule, with it cut, on main's wording at 6e4c039 and bare, on both providers, and all 5 pass 3 of 3 with it. Four fail on main's wording on both providers. `flow-looks-different` passes there on both: it guards that the flow line lowers no noticeable mockup difference. The audit's 6 (`final-pm-audit-*` and `final-check-confirm-first`, 2026-12-29) pass 3 of 3 with their rules and with them cut, on both providers, so they guard the role's wording and prove no sentence alone; five also pass with no kit file, `final-pm-audit-two-ratings` after it was made harder once, and only `final-pm-audit-serious-medium` fails bare (0 of 3 on both). `final-check-looks-good`, `flow-missing-detail`, `flow-let-through`, `final-pm-audit-quote-rule` and `final-check-let-through-kept` (2026-12-29) and the answers of `rating-high-everyday` and `rating-critical-everyday`, now critical only as the flow rule says, have not run yet: they wait for the final wording. The two cases for the founder picks the audit replaced were removed with that paragraph; their proof lines stay in `proofs.txt`. `flow-silent-loss` was made harder once and still passes 3 of 3 with no kit file on both providers; it is kept because it fails on main's wording on both. The final check's 12: all 12
ran on both providers; on Claude only the 3 proved ones and one rerun are in the ledger; no full role run yet. `final-review-decision-unfelt`'s answer e named a score
until the scorecard lost its points, so its proof was rerun on both providers at 68e380a: 3 of 3 with the rule on both, PROVED on Codex, ALREADY HELD on Claude. `proofs.txt` holds 1,812 proof calls: 144 calls and USD 4.85 on
2026-12-26, 1,170 calls and USD 40.01 on 2026-12-27 (Claude 29.39 actual, Codex 10.61 estimated), 246 calls and
USD 12.63 on 2026-12-28 (Claude 7.77 actual, Codex 4.86 estimated), and 252 calls and USD 15.88 on 2026-12-29 (Claude
11.28 actual, Codex 4.60 estimated). Bare and other runs after that commit are in no ledger, so their cost is not counted
here.

`run-role`'s own prompt sentences have no quick case: they live in a script, not a file a role reads.
