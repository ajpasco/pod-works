# pod-works

A lean kit that takes an idea to a production-ready application with any AI model (Claude or
Codex) doing the work, and a founder who makes only the decisions that matter.

**New to pod-works? Start with [the guide](GUIDE.md)**: what you need, how to start, and what happens at each step, in plain English.

The founder makes the decisions. They approve the PRD and mockup (if any), pick an architecture
tier, approve the story order and say build, and merge each batch pull request. The fifth decision, saying release, happens
only if the founder chooses phase 2.
Agents do everything else.
Production quality is enforced by CI, branch protection and plain git hooks, not by long
instructions.

## Why it's lean

**Firm at the stops, free in between.**

pod-works doesn't script your conversation with the agents. It gives each stop a short prompt and a few rules: what to show you, what to ask, and what to record. Between stops you talk to the orchestrator as you would to a colleague. Ask questions, change your mind, ask it to step back or to slow down. The rules hold the decisions and the quality checks steady; everything else stays flexible.

## Start a project

Python 3 is optional for running roles. It enables usage recording and the `./cost` summary.

```
git init -b main my-app && cd my-app
/path/to/pod-works/init .
# Using Codex? Set provider.default=codex and the Codex models in pod.config here.
git add -A && git commit -m "Add the pod-works kit"
```

On Windows, install Git for Windows and run the same steps from Command Prompt or PowerShell,
calling `\path\to\pod-works\init.cmd .` in place of `init`. Each kit command has a `.cmd` wrapper
that finds Git for Windows' bash and runs the script with it. `init` copies the wrappers and adds
`.gitattributes` rules that keep the scripts in LF line endings, so new worktrees keep working.
[The guide](GUIDE.md) has the step-by-step version. For a project installed before the wrappers,
first merge a kit-only pull request that updates `ci/test-lock.sh` to list them, then add the
wrappers in a second kit-only pull request, as with `design-brief` below.

Open Claude Code or Codex in the project and type `start pod-works`. A sandboxed Codex session
cannot start roles.

The orchestrator keeps `.pod/memory/now.md` and `.pod/memory/log.md` in the checkout you open.
They stay local. When you give the answer that closes a stop, the orchestrator saves it and its
whole reply asks you to type `/clear`, then `continue`. A fresh session reads the note and its named flow card.

`init` registers `hooks/session-start` as a SessionStart hook for both agents, in the untracked
`.claude/settings.local.json` and `.codex/hooks.json`, when each file is new. If a file already
exists, `init` keeps it and prints the hook JSON to add. Claude Code's folder-trust prompt names
this file and offers **Yes, I trust this folder**. Claude Code can load the main checkout's
settings in a Git worktree. The hook looks in the current worktree and stays silent there
when the memory note is absent.

Codex asks twice on the first start. Its folder prompt, **Trust this folder?**, offers **Trust and
continue**. Then **Hooks need review** offers **Trust all and continue** or **Continue without
trusting (hooks won't run)**; trust it to get the hook. Codex asks the hook question again at every
start until you trust it. Once trusted, Codex does not review later edits to `hooks/session-start`,
so whoever can change that script changes what runs at each session start. Start Codex from the
project root. Without the hook, the orchestrator still re-reads the note and its card at each story
and stop, and after a summary.

## What is in the kit

| Path | What it is |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | The process rules every agent reads |
| `roles/*.md` | One short prompt per role |
| `guides/prd.md` | The basics every PRD covers without the founder asking |
| `guides/spec.md` | How the tech spec writes three tiers and the stack rules |
| `guides/architecture.md` | The engineering for the chosen tier: diagram, code structure, production practices |
| `guides/defects.md` | How to rate defects and write bug stories |
| `guides/founder.md`, `guides/flows/` | Shared rules for founder messages and one card for each flow |
| `run-role`, `pod.config` | Runs Claude or Codex with prompts and settings from the trusted batch or an explicit `--base` |
| `design-brief` | Generates optional design guidance before the first PRD mockup |
| `cost` | Sums recorded API-equivalent costs and token counts by role and story |
| `ci/test-lock.sh` | Enforces the tests-first lock and restricts kit changes to the pull request paths described in `AGENTS.md` |
| `ci/severity-check.sh` | Checks bug stories before batch review |
| `templates/pod-lock.yml` | Runs the lock from the base branch on every pull request (`pull_request_target`), so a pull request cannot change the lock that judges it |
| `hooks/` | Plain Git hooks: no secrets or env files, no direct push to `main` or `release`. Also includes the session-start memory hook for Claude Code and Codex. |
| `templates/pod.yml` | Fixed CI workflow that runs the project check scripts |
| `checks/test`, `checks/lint`, `checks/types` | Project-owned scripts filled in by Story 0 |
| `release` | Release pull request, backup before a migration, deploy wait, live check, tag |
| `init` | Copies the kit into a project |
| `*.cmd` | Windows wrappers: run each script from Command Prompt or PowerShell through Git for Windows |

## Web access for spec roles

`spec` and `spec-check` have the `web` flag by default in `pod.config`. They use built-in web tools
to check current stack conventions and published costs and to verify the sources in the spec.
Append `web` after the time limit on a `role.<name>` line to enable these tools for that role.
The launcher disables the built-in web tools for entries without the flag. Each role keeps its
configured sandbox.

## Optional mockup design guidance

`./design-brief` uses UI UX Pro Max (MIT), pinned to
`eceaaca451febd5d6928f7edde90809ad20d7831` in `pod.config`. Give it a quoted, two- to
five-word query naming the product type and platform from the PRD. For example, run
`./design-brief "volunteer shift scheduling web app"`. The skill runs locally and the
kit records the query and recommendations in `docs/design-brief.md`. The founder can
override its recommendations. [UI UX Pro Max source](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)

The first run fetches that commit into `~/.pod-works/ui-ux-pro-max/<commit>`. Later runs reuse
the cached checkout offline. Leave `design.skill_dir` empty for that default or set it to an
external directory for the pinned checkout. Update by deliberately changing `design.skill_commit`
to a reviewed full commit SHA and using a checkout for that pin. The PRD workflow can proceed
when the founder skips guidance or Python 3 or the download is unavailable. When the founder
gives no look, the first mockup shows three directions for the core screen.

For an installed project using the kit lock from before this feature, first merge a kit-only
pull request that updates `ci/test-lock.sh` to recognize `design-brief`. Then install the
script and other kit updates in a second kit-only pull request.

## Tests

```
bash tests/run.sh
```

The stops eval is opt-in and makes real model calls, so `tests/run.sh` does not run it:

```
tests/stops-eval/run.sh                      # both providers; or --provider claude|codex
tests/stops-eval/run.sh --case tier-stop     # one phase; --status-off sets status.updates=off
tests/stops-eval/run.sh --kit <dir>          # another kit checkout or unpacked archive
tests/stops-eval/run.sh --case away-running  # back after a role: away-done, -running, -failed or -stopped
python3 -I tests/stops-eval/eval.py --rescore tests/stops-eval/results/<time> .   # rescore a saved run, no model calls
```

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
`tests/run.sh` runs the eval's scoring on canned replies, without model calls. The PRD stop also
checks that the mockup check wrote one `## Design checks` line for each fault it names.

Four more cases run only when named with `--case`. Each starts at the stories stop with a memory
note, 40 minutes old, from before the stories role ran, and the founder's only message is "continue".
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

Evals come in three layers. `tests/run.sh` is free and runs in CI: graders on saved real reports, the
sealed-project check, and that each sentence a role eval proves is still in the kit. Role evals run one
real role on a frozen fixture holding one known fault, graded by a script, on the maintainer's word
before a merge that changes `roles/` or `guides/`. Before each kit version: every role eval on Claude
and on Codex, the stops eval on both, and one Quick Poll build from idea to merged app, taking turns
Claude only, Codex only, then both. That build will be scored; the scoring rule is not settled and its
runner is not written. Run evals from a plain terminal, signed in to the provider's CLI. Role evals and
the stops eval run sealed (`tests/lib/closed.sh`): they cannot reach GitHub or a remote. The Quick Poll
build is the one run that uses a real GitHub repository, because its stories merge with CI green.

```
tests/role-eval/run.sh --changed main     # cases whose proved sentence changed; a fail earns two more runs
tests/role-eval/run.sh --prove <case> --before <commit before the wording change>   # 3 runs each side, a line in proofs.txt
tests/role-eval/run.sh --all --dry-run    # the estimate only; --cap <usd> moves the $10 cap, --provider codex
tests/role-eval/run.sh away-done away-running away-failed away-stopped --once --cap 5   # one run each, no repeats
```

Each case in `tests/role-eval/cases/` names the kit sentence it proves (`proves=`). Build, QA and
fix have no role evals: a Claude build role runs with permissions off (`run-role`, sandbox `full`), so
the runner runs only read and write roles.

The earlier, larger kit is kept as `pod-works-complex`.

## Run costs

Each role report shows `cost_usd` as an API-price equivalent. Subscription billing is separate.
Claude supplies its total. Codex estimates its total using standard input, cached input and output
rates in `pod.config`. The output rate covers reasoning tokens. The estimate excludes cache-write
surcharges. Missing usage or an unavailable price produces an `unknown` cost with a reason.

Run `./cost` from the project or batch root. Pass the paths of any story worktrees with additional
reports. The summary adds the amounts as rounded to cents in each report and counts absent fields
in older reports as `not recorded`. Claude's input count excludes cache reads and writes. Codex's
input count includes cached input. Set `budget.<role>` in `pod.config` to receive a warning when
a run's reported cost exceeds the threshold.

## Upgrading the kit

Each project carries its own copy of the kit. Upgrade between batches, on a kit-upgrade branch
from an up-to-date `main`. First read the notes below for each version you pass. On Windows, run
these steps in Git Bash.

```
git -C /path/to/pod-works pull
git switch main && git pull && git switch -c kit-upgrade
/path/to/pod-works/init . --force
git diff pod.config
git add -- $(./ci/test-lock.sh --kit-paths)
git commit -m "Upgrade the pod-works kit" -m "Kit-change: upgrade"
```

`init . --force` replaces the kit files and keeps your `pod.config` settings. Your values stay, a
key you commented out stays commented, and new keys arrive with the kit's defaults; `init` names
them. Keys the kit's `pod.config` does not set move to a marked block at the end. Your own comment
lines are dropped, because the kit's comments describe its keys. A default the kit has changed
since does not reach you, so read `init`'s `kept yours:` lines: each shows your value and the kit's
current one. Then check `git diff pod.config` before you commit.

Commit only the kit paths; anything else `init` changed, such as `.gitattributes`, reaches `main`
in its own project pull request. Push the branch and open a pull request into `main` for the
founder to merge. If its `test-lock` check fails with "must contain only kit changes", the new kit
added a kit path that the lock on `main` does not list yet. Put the new lock alone in a pull request
for the founder to merge first, then re-run the upgrade's checks:

```
git switch -c kit-lock main
git checkout kit-upgrade -- ci/test-lock.sh
git commit -m "Teach the lock the new kit paths" -m "Kit-change: list the new kit paths"
```

To sync an active batch afterwards, merge `main` into a branch off the batch, take its kit, agent
configuration and workflows, and open a pull request into the batch.

## Moving a project from the old lock

GitHub runs `pull_request_target` workflows from the default branch, so the pull request that adds
`.github/workflows/pod-lock.yml` reports no `test-lock` until it is merged. Take it in two steps:
first merge a pull request that adds `pod-lock.yml` and keeps the old `test-lock` job in `pod.yml`
(both report `test-lock`); then remove the old job with a `Kit-change:` commit.

## Upgrading to v1.1

For v1.1, set `release.deploy` to `no` or `yes` in `pod.config`. Add `Chosen stack:` and
`Chosen host:` under `Chosen tier:` at the top of `docs/spec.md`.

## Upgrading to v1.2

Reviews gain a `founder` finding. The rules in `AGENTS.md` send findings about sign-in, one
account reaching another's data, payments, migrations or secrets to the founder below the 30%
bar and mark them `fix` above it.

Plan to upgrade between batches.

1. Copy the project's `release.*` lines from `pod.config` to a root-level `release.config`. Move
   the commands and setup from your existing CI into `checks/test`, `checks/lint` and
   `checks/types`. Merge these project files into `main` through a project pull request or
   a batch. Keep the old configuration in place until the kit upgrade. If the current lock requires
   kit-only pull requests and `./ci/test-lock.sh --kit-paths` omits `cost`, include the unchanged
   v1.2 `cost` executable in the project pull request so the kit upgrade can adopt it.
2. Run `/path/to/pod-works/init . --force` on a kit-upgrade branch to install the kit, including
   `./cost`. Check `git diff pod.config` for your models and prices, and delete the kept
   `release.*` and `fallback.*` lines at its end, which nothing reads now. Commit only the kit
   changes with `Kit-change: upgrade to v1.2` in the commit body and open a pull request into
   `main` for the founder to merge.
3. If you need to sync an active batch, merge `main` into a branch off the batch, take its
   kit, agent configuration and workflows, and open a pull request into the batch. For a
   v1.1 batch, include `Kit-change: upgrade to v1.2` on the merge commit.

On a fresh project, before the first batch lands, kit-only PRs cannot merge because the starter
checks fail on `main`, and deploy workflows go to `main` by their own project PR after the batch.

Run `run-role` from a trusted checkout. In a story worktree, use the absolute path to the batch's
launcher. Use the launcher from the `main` checkout with `--base main` for roles that run before the batch exists. Set any active
`fallback.<provider>=on` in the launcher's local `.pod/fallback`. Old `fallback.*` lines in
`pod.config` are ignored. `init` adds the local switch to Git's
exclude file. In other clones, add `/.pod/fallback` to the file named by
`git rev-parse --git-path info/exclude`.

## v1.3

- Give every defect and bug story a severity and category. Data and security defects are critical. Broken deploys and core flows with no workaround are at least high. Visual and test-only defects are at most medium.
- Fix critical and high defects during the batch. Review and QA pass with medium or low defects and the orchestrator files them in the backlog. Invalid locked-test changes still block review and must be put back. The two-round limit stays in place.
- The orchestrator runs `./ci/severity-check.sh` just before batch review. It checks bug story fields and category bounds outside CI.
- Locked-test changes need a `Why:` line with `Test-change:`. A put-back with `Restores:` is exempt. Pure additions to registries declared in the base's `pod.config` need no trailer. Review still checks the additions.
- Web QA and web tests use Chromium only by default. The founder can widen one project setting shared by QA and CI.
- Build in batches of four to six stories, with a smaller batch when fewer remain. Story QA covers each story's criteria. Batch QA runs the full regression before the batch pull request. At the merge stop, the founder chooses which open mockup differences to fix now.
- Estimate build time in AI hours and give a cost range from the project's story history. Before any story merges, use 30 minutes to 2 hours per story and the prices in `pod.config`.
- After the last batch merges, the completion message covers what users can do, what was checked, what it cost and any open bugs. It offers to start the app. Release is optional phase 2.
- Ask for changes in plain words. After the last batch merges, feature work starts on a planning branch off `main`. During a batch, plan edits off the batch.
- Ask for founder-only values at the spec choice. Accept "later" and ask again before release. The deploy config passes them through. Production refuses to start when a required value is missing.
- `init` prints when to commit the kit, how to start a session and where to find this README. A session without an assigned role acts as the orchestrator and opens a new project with the welcome.
- The kit uses the MIT licence.

## v1.4

- The orchestrator follows flow cards and resumes from a short local memory note. If the new note is absent, it also reads an old `.pod/handoff.md` for standing answers, pace and pending settings.
- At either per-story pace, the orchestrator offers a demo after story QA and merge into the batch,
  and again before the batch merge. Straight-through builds offer one demo before the final merge.
  Recordings stay in `.pod/demo/`.
- To install the flow cards and session-start hooks in an existing project, use the kit upgrade
  process between batches. `init` preserves any existing `.claude/settings.local.json` and
  `.codex/hooks.json`.

## v1.5

- New work uses the ids `STR-<n>` for stories, `BUG-<n>` for bugs, `REQ-<n>` for requirements and
  `JRN-<n>` for journeys. Acceptance criteria stay `AC<n>`. Existing projects keep their `S-`, `B-`,
  `R-` and `J-` ids: `run-role`, the test lock and the severity check accept both forms, and an old
  story or bug id and its new form name the same lock.
- A first mockup draws the main screen three ways that differ in layout, type and density. Before
  the founder picks, the orchestrator screenshots them at 1280 and 390 wide (390 through an iframe
  when the browser will not lay out that narrow), logs shared layouts, weak points and a main action
  that needs scrolling on the phone, and reruns `prd` once to fix them.
- Before the first spec run the orchestrator asks whether the founder already has a hosting
  provider. With one, the spec designs for it and shows no hosting price. Without one, it offers a
  recommendation within a monthly budget, with the monthly cost. If the founder declines, the app is
  built production-ready and deployable on any host, with written deploy steps and no deploy. The
  spec designs around a named host's limits and says when a choice is unusually expensive there.
- `run-role` refuses a provider CLI found first on `PATH` in a temporary, project or launcher
  directory, so a wrapper cannot add to role prompts. Set an absolute `bin.claude=` or `bin.codex=`
  in `pod.config` to name the CLI. The orchestrator never changes how roles launch.

## v1.6

- Founder messages answer the founder's question first and end with one line, "Need from you:
  <the question>", or with what runs next. "Nothing needed from you" is gone. Files to open are
  plain full paths, never Markdown links.
- Each stop card names the answer that closes it in a `Handoff:` line before `Next:`. When that
  answer comes, the orchestrator saves it and its whole reply is "Saved. Type /clear, then:
  continue." It starts the next stop only after the founder says continue, in any words. A design
  direction pick does not close the PRD stop. The batch stop keeps its own merge handoff.
- The stories stop asks the pace first, then the order and "build". Each pace says what it
  delivers. Straight through has no planned stops while a batch builds and offers a demo at every
  batch's end. Show me each story shares screenshots and keeps going. Pause after each story shows
  how to try each story the founder can try and waits for "go on".
- Before Story 0, the founder chooses a private or public GitHub repository: private needs a paid
  plan for branch protection, public works on every plan.
- The planning loops stop. With `prd-check` findings, `prd` and `prd-check` rerun once, and a second
  time only for a critical or high finding (`prd-check` now rates each finding with `Severity:`).
  Then the founder sees what is left, most serious first, and is asked "Which should I fix now?"; a
  change the founder asks for restarts the count. The mockup check reruns at most twice. A
  `spec-check` with findings gets one `spec` rerun and no second check. `run-role` warns when `prd`
  follows three `prd-check` reports with changes in a row, or `spec-check` follows two.
- When a story's CI fails, the orchestrator saves the failing job's log as
  `.pod/reports/STR-<n>-ci-<UTC time>.md`; `build` and `fix` read the latest one.
- The tier stop asks whether the founder has a tech stack in mind. The spec writes each tier in a
  fixed shape (Simple: one app; Medium: a front end and a separate back-end API; Complex: services
  split by product area, each owning its data) and starts with a table whose required
  **Architecture** column names the style: monolith, layered; layered or feature folders;
  domain-driven. A named stack is used in every tier; if it cannot be one app, Simple is not offered.
  Capacity is realistic, and Complex names each service. If the founder picks other than the
  recommendation, the orchestrator says what that adds and asks "Would you like to continue with
  your preferred solution?"
- The engineering section uses the framework's official or starter-template layout in the tier's
  style, cites it and keeps entry points thin; `spec-check` flags an undefended departure.
- Build estimates share one basis: 30 minutes to 2 AI hours per story, in the spec's tiers and at
  the stories stop.
- Role status is on by default. `run-role` writes a start line, a line about every
  `status.interval` seconds (default 300) while the role runs, and a finish line with the verdict,
  cost and report to the untracked `.pod/status/log`. The orchestrator starts each role in the
  background and repeats `./run-role --wait`, which prints the next line not yet shown (waiting up to
  100 seconds for one) or says no role is running, and relays each line; a run cut off before its
  finish line writes `stopped before finishing`, `--wait` clears the lock of a run whose `run-role`
  is gone with `stopped without a report`, and a second launch beside a live run in the same
  worktree is refused. Set
  `status.updates=off` in `pod.config` to turn the lines off. `init` adds `/.pod/status/` to Git's
  exclude file; in an existing clone, add it yourself.

## Licence

MIT. See [LICENSE](LICENSE).
