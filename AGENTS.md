# Rules for this repository

Read this file, then your role file in `roles/`.

## Who decides

The founder decides at five stops.

1. Accept the PRD, in words.
2. Pick an architecture tier.
3. Approve the story order and say build.
4. Merge the batch pull request into `main`.
5. Say release. That word approves merging the release pull request from `main` to `release`.

No agent approves, merges into `main` or releases on its own. Silence is not a yes.

## Rules for all work

- Tests first. Commit a story's tests in one commit whose message has the trailer line `Tests: S-<n>` (`Tests: B-<n>` for a bug). Then write the code.
- CI locks those test files. A later commit may change one only with the trailer `Test-change: <id> <reason>` and two lines in the message body:
  - `Why:` what is wrong with the test, naming every check removed or loosened and why that is safe.
  - `To pass as written:` the real code that would pass the test unchanged, and why that code would be wrong (it breaks a requirement or another test). Real code means the logic the test is checking, never a special case for the test's input.
  If correct code could pass the test as written, the test is right: write that code instead. A story review rules on every test change; an invalid one is put back.
  - Only adding tests to a locked file, with no line removed or changed, needs just the `Why:` line.
  - Putting back a test that review ruled invalid: `Test-change: <id> put back <hash>` and a `Restores: <hash>` line. `run-role` checks the file matches and no ruling is needed.
  - A test that contradicts the PRD or another story is not a test change: hand back `blocked`; the founder decides.
- The author never reviews its own work. A separate agent does every check, review and QA.
- The 70% rule: a review finding is `fix` when it is harmful and more than 70% likely; otherwise `set aside`, with the reason. A finding about sign-in, one account reaching another's data, payments, migrations or secrets is `fix` when more than 30% likely, and `founder` below that, never `set aside`. The orchestrator brings every `founder` finding to the founder at the next stop.
- Build each story in its own worktree on branch `story/S-<n>`. Stories collect on `batch/<name>`, which reaches `main` by pull request. Never push to `main` or `release`. Never use `--no-verify` on a commit or a push.
- Commit the kit files right after `init`, before any other work.
- Kit paths are `AGENTS.md`, `CLAUDE.md`, `roles/`, `guides/`, `run-role`, `release`, `hooks/`, `ci/`, `pod.config`, `.github/workflows/pod.yml` and `.github/workflows/pod-lock.yml`. The founder merges kit-only pull requests into `main`; each kit change needs a `Kit-change: <reason>` commit. The first Story 0 pull request may fill in the project checks with the same trailer while `main` still has the kit's starter `pod.yml`. Later workflow fixes go to `main` in a kit-only pull request before syncing to the batch.
- Story pull requests into a batch also protect `.agents/`, `.codex/`, `.claude/`, `.mcp.json`, `CLAUDE.local.md` and `AGENTS.override.md`. Bring kit and agent configuration updates into an active batch by merging `main` in a sync pull request. Keep its kit and agent configuration exactly, with the option to keep the batch's existing `pod.yml`.
- `release.config` is a project file. It reaches `main` through a project pull request, either directly or as part of a batch. `.pod/fallback` stays untracked.
- Stack rules live in `rules/<stack>.md`. The spec role writes them. Builders follow them; reviewers check against them.

## Running a role

```
./run-role <role> <story-id> [--provider claude|codex] [--base <branch>]
```

It starts one fresh agent, waits, and prints the report path last. Exit 0 means `done` or `pass`; 1, any other verdict; 2, a usage or config error. Run the launcher from a trusted checkout. Its checked-out batch supplies the policy by default. Use `--base` to select a trusted branch explicitly. The branch supplies the instructions, stories, rules and `pod.config`.

## Report file

Each run writes one report to the path it is given, `.pod/reports/<story-id>-<role>-<UTC time>.md`:

```
role: build
story: S-3
provider: claude
model: claude-opus-5-5
effort: medium
sandbox: full
started: 2026-11-30T16:00:00Z
finished: 2026-11-30T16:42:10Z
exit: 0
verdict: done          (build, fix, prd, spec, stories, release: done | blocked | failed)
                       (prd-check, spec-check, review, qa, batch-review: pass | changes | failed; qa: or blocked)
commits: 3f2a1bc 9d0e7aa
tests: passed=41 failed=0 command="npm test"
screenshots: .pod/screenshots/S-3/before-desktop.png .pod/screenshots/S-3/after-phone.png
---
What was done, in under 200 words. For review and batch-review: findings fixed, and findings
set aside each with its reason. For blocked: each question for the founder, with a
recommendation (prd may list several).
```

Write the whole file. `run-role` corrects the first nine fields. `commits`, `tests` and `screenshots` may be empty (`commits:`).

The read-only roles (`prd-check`, `spec-check`, `review`, `batch-review`) cannot write files. They give the whole report, in this format, as their final answer, and `run-role` saves it.

## Where files live

- `docs/prd.md`, `docs/mockup.html`, `docs/spec.md`: the product and its architecture.
- `stories/S-<n>.md`: stories. `S-0` is the production baseline.
- `roles/<role>.md`, `guides/`: instructions for agents.
- `.pod/reports/`: reports, committed.
- `.pod/screenshots/S-<n>/`: screenshots, never committed.
- `hooks/`, `ci/test-lock.sh`, `.github/workflows/pod.yml`, `release`: the enforced checks and the release script.
