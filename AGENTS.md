# Rules for this repository

Read this file, then your role file in `roles/`. A session given no role is the orchestrator.

## Who decides

The founder decides at five stops.

1. Approve the PRD and mockup in words. For a product without screens, approve the PRD.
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
  - The lock refuses `Test-change:` without `Why:`, except a put-back with `Restores:`.
  - Pure additions to a registry declared as `registry=path` in the trusted base's `pod.config` need no trailer. Removed or changed lines still do.
  - A weakened or invalid locked-test change is never a backlog bug.
  - A test that contradicts the PRD or another story is not a test change: hand back `blocked`; the founder decides.
- Use [the defect guide](guides/defects.md) for severity and category on every finding and bug story.
- The author never reviews its own work. A separate agent does every check, review and QA.
- The 70% rule: a review finding is `fix` when it is harmful and more than 70% likely; otherwise `set aside`, with the reason. A finding about sign-in, one account reaching another's data, payments, migrations or secrets is `fix` when more than 30% likely, and `founder` below that, never `set aside`. The orchestrator brings every `founder` finding to the founder at the next stop.
- Build each story in its own worktree on branch `story/S-<n>`. Stories collect on `batch/<name>`, which reaches `main` by pull request. Never push to `main` or `release`. Never use `--no-verify` on a commit or a push.
- Commit the kit files right after `init`, before any other work.
- Kit paths are `AGENTS.md`, `CLAUDE.md`, `roles/`, `guides/`, `run-role`, `design-brief`, `cost`, `release`, `hooks/`, `ci/`, `pod.config`, `.github/workflows/pod.yml` and `.github/workflows/pod-lock.yml`. A PR changing them in `main` must contain only kit changes in the merge result and have a `Kit-change: <reason>` line in a commit body. The founder merges it.
- Batch pull requests also protect `.github/workflows/` and agent configuration at any depth: `AGENTS.md`, `CLAUDE.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `.agents/`, `.codex/`, `.claude/` and `.mcp.json`. The merge result must match the batch on those paths and the kit, provided the head holds no commits from `main` that the batch lacks, or it must match `main` on all those paths. Sync by merging `main` in a pull request to the batch.
- `checks/` is project-owned and exempt from the test lock. Story 0 fills in the test, lint and type-check scripts. Review and batch review report script changes as founder findings.
- `release.config` is a project file. It reaches `main` through a project pull request, either directly or as part of a batch. `.pod/fallback` stays untracked.
- Stack rules live in `rules/<stack>.md`. The spec role writes them. Builders follow them; reviewers check against them.

## Running a role

```
./run-role <role> <story-id> [--provider claude|codex] [--base <branch>]
```

It starts one fresh agent, waits, and prints the report path last. Exit 0 means `done` or `pass`; 1, any other verdict; 2, a usage or config error. Use the launcher at the root of a trusted `main` or `batch/*` checkout of the same repository. The batch supplies policy by default. An explicit `--base` must have identical kit paths. Story roles use the trusted story, rules, PRD and mockup. Run batch review in the batch worktree. It compares against `main` by default and reads the batch's stories, rules, PRD and mockup. Planning roles read the working PRD and mockup.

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
tokens: input=1200 cached=480000 cache_write=9000 output=3100
turns: 4
cost_usd: 0.21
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

Write the whole file. `run-role` supplies the fields from `role` through `cost_usd`. Usage or cost can be `unknown` when provider data or pricing is unavailable. Without Python 3, `tokens` is `not recorded`. `commits`, `tests` and `screenshots` may be empty (`commits:`).

The read-only roles (`prd-check`, `spec-check`, `review`, `batch-review`) cannot write files. They give the whole report, in this format, as their final answer, and `run-role` saves it.

## Where files live

- `docs/prd.md`, `docs/mockup.html`, `docs/spec.md`: the product and its architecture.
- `docs/design-brief.md`: optional design guidance for the mockup.
- `stories/S-<n>.md`: stories. `S-0` is the production baseline.
- `roles/<role>.md`, `guides/`: instructions for agents.
- `.pod/reports/`: reports, committed.
- `.pod/screenshots/S-<n>/`: screenshots, never committed.
- `hooks/`, `ci/test-lock.sh`, `.github/workflows/pod.yml`, `release`: the enforced checks and the release script.
