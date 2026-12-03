# pod-works

A lean kit that takes an idea to a production-ready application with any AI model (Claude or
Codex) doing the work, and a founder who makes only the decisions that matter.

The founder decides at five stops: accept the PRD, pick an architecture tier, approve the story
order and say build, merge the batch pull request, and say release. Agents do everything else.
Production quality is enforced by CI, branch protection and plain git hooks, not by long
instructions.

## Start a project

```
git init -b main my-app && cd my-app
/path/to/pod-works/init .
# Set the Codex models in pod.config here if you use Codex.
git add -A && git commit -m "Add the pod-works kit"
```

Open Claude Code or Codex in the project. Start with `AGENTS.md` and `roles/orchestrator.md`.

## What is in the kit

| Path | What it is |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | The process rules every agent reads |
| `roles/*.md` | One short prompt per role |
| `guides/prd.md` | The basics every PRD covers without the founder asking |
| `guides/spec.md` | How the tech spec writes three tiers and the stack rules |
| `guides/architecture.md` | The engineering for the chosen tier: diagram, code structure, production practices |
| `guides/founder.md` | How the orchestrator asks, recommends and offers |
| `run-role`, `pod.config` | Runs Claude or Codex with prompts and settings from the trusted batch or an explicit `--base` |
| `ci/test-lock.sh` | Enforces the tests-first lock and restricts kit changes to the pull request paths described in `AGENTS.md` |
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

For v1.1, set `release.deploy` to `no` or `yes` in `pod.config`. Add `Chosen stack:` and
`Chosen host:` under `Chosen tier:` at the top of `docs/spec.md`.

## Upgrading to v1.2

Reviews gain a `founder` finding. The rules in `AGENTS.md` send findings about sign-in, one
account reaching another's data, payments, migrations or secrets to the founder below the 30%
bar and mark them `fix` above it.

1. Copy the project's `release.*` lines from `pod.config` to a root-level `release.config`.
   Merge this project change into `main` through a regular project pull request or a batch pull
   request. Keep the old lines in place until the kit upgrade.
2. Run `/path/to/pod-works/init . --force` on a kit-upgrade branch. Reapply your configured
   models and project CI commands in `pod.config` and `.github/workflows/pod.yml`. Commit only
   the kit changes with `Kit-change: upgrade to v1.2` in the commit body and open a pull request
   into `main` for the founder to merge.
3. To update an active batch, merge `main` into a branch off the batch and open a pull request into
   the batch. Keep the kit and agent configuration from `main`. You can keep the batch's existing
   `pod.yml` if it already has working checks. For a later fix to those checks, make the change in a
   kit-only pull request into `main`, then take the corrected `pod.yml` in the sync.

Run `run-role` from a trusted checkout. In a story worktree, use the absolute path to the batch's
launcher. Use `--base main` for roles that run before the batch exists. Set any active
`fallback.<provider>=on` in the launcher's local `.pod/fallback`. Old `fallback.*` lines in
`pod.config` are ignored. `init` adds the local switch to Git's
exclude file. In other clones, add `/.pod/fallback` to the file named by
`git rev-parse --git-path info/exclude`.

The lock uses GitHub's merged pull request record to carry Story 0's workflow into `main`
while `main` still has the kit's starter `pod.yml`. Merge Story 0 with a merge commit.
