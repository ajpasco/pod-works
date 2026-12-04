# pod-works

A lean kit that takes an idea to a production-ready application with any AI model (Claude or
Codex) doing the work, and a founder who makes only the decisions that matter.

The founder decides at five stops. They approve the PRD and mockup (if any), pick an architecture
tier, approve the story order and say build, merge the batch pull request, and say release.
Agents do everything else.
Production quality is enforced by CI, branch protection and plain git hooks, not by long
instructions.

## Start a project

```
git init my-app && cd my-app
/path/to/pod-works/init .
git add -A && git commit -m "Add the pod-works kit"
```

Then fill in the Codex models in `pod.config` if you use Codex, and open your agent (Claude Code
or Codex) in the project. `AGENTS.md` tells it how to work; `roles/orchestrator.md` is the session
you talk to.

## What is in the kit

| Path | What it is |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | The process rules every agent reads |
| `roles/*.md` | One short prompt per role |
| `guides/prd.md` | The basics every PRD covers without the founder asking |
| `guides/spec.md` | How the tech spec writes three tiers and the stack rules |
| `guides/architecture.md` | The engineering for the chosen tier: diagram, code structure, production practices |
| `guides/founder.md` | How the orchestrator asks, recommends and offers |
| `run-role`, `pod.config` | Starts a role with Claude or Codex; models as tiers, sandbox and time limit per role |
| `ci/test-lock.sh` | Fails a change to a story's tests after its `Tests: S-<n>` commit and a change to the files that enforce the checks without `Kit-change:` |
| `templates/pod-lock.yml` | Runs the lock from the base branch on every pull request (`pull_request_target`), so a pull request cannot change the lock that judges it |
| `hooks/` | Plain git hooks: no secrets or env files, no direct push to `main` or `release` |
| `templates/pod.yml` | Starter CI for a project |
| `release` | Release pull request, backup before a migration, deploy wait, live check, tag |
| `init` | Copies the kit into a project |

## Tests

```
bash tests/run.sh
```

The earlier, larger kit is kept as `pod-works-complex`.

## Moving a project from the old lock

GitHub runs `pull_request_target` workflows from the default branch, so the pull request that adds
`.github/workflows/pod-lock.yml` reports no `test-lock` until it is merged. Take it in two steps:
first merge a pull request that adds `pod-lock.yml` and keeps the old `test-lock` job in `pod.yml`
(both report `test-lock`); then remove the old job with a `Kit-change:` commit.

## Upgrading to v1.1

Add `release.deploy=no` (or `yes`) to `pod.config`: `./release merge` stops until it is set. Add the
`Chosen stack:` and `Chosen host:` lines under `Chosen tier:` at the top of `docs/spec.md`.

## Upgrading to v1.2

Copy `AGENTS.md`, `roles/review.md` and `roles/batch-review.md` from the kit. Reviews gain a third
finding type, `founder`: a finding about sign-in, one account reaching another's data, payments,
migrations or secrets is fixed above 30% likely and goes to the founder below that.
