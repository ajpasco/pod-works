# Locked tests, git and protected paths

Read by `build`, `fix`, `review`, `batch-review`, `release` and `orchestrator`.

## Locked tests

- Tests first. Commit a story's tests in one commit whose message has the trailer line `Tests: STR-<n>` (`Tests: BUG-<n>` for a bug). Then write the code.
- CI locks those test files. A later commit may change one only with the trailer `Test-change: <id> <reason>` and two lines in the message body:
  - `Why:` what is wrong with the test, naming every check removed or loosened and why that is safe.
  - `To pass as written:` the real code that would pass the test unchanged, and why that code would be wrong (it breaks a requirement or another test). Real code means the logic the test is checking, never a special case for the test's input.
  If correct code could pass the test as written, the test is right: write that code instead. A story review rules on every test change; an invalid one is put back.
- A change to a locked test gets its own commit, with no app code in it.
- Never edit a locked test to add checks. Write a new test instead. Adding a whole new test to a locked file, with no line removed or changed and nothing added inside an existing test, still needs `Test-change:`, but with just the `Why:` line. A new test may go inside an existing group and bring its own helpers. Changing a helper that existing tests use is a test change.
- Putting back a test that review ruled invalid: `Test-change: <id> put back <hash>` and a `Restores: <hash>` line. `run-role` checks the file matches and no ruling is needed.
- The lock refuses `Test-change:` without `Why:`, except a put-back with `Restores:`.
- Pure additions to a registry declared as `registry=path` in the trusted base's `pod.config` need no trailer. Removed or changed lines still do.
- A weakened or invalid locked-test change is never a backlog bug.
- A test that contradicts the PRD or another story is not a test change: hand back `blocked`; the founder decides.

## Branches, kit paths and protected files

- Build each story in its own worktree on branch `story/STR-<n>`. Stories collect on `batch/<name>`, which reaches `main` by pull request. Push to `main` or `release` only to create them.
- Kit paths are `AGENTS.md`, `CLAUDE.md`, `roles/`, `guides/`, `run-role`, `design-brief`, `cost`, `release`, their `.cmd` wrappers, `hooks/`, `ci/`, `pod.config`, `.github/workflows/pod.yml` and `.github/workflows/pod-lock.yml`. A PR changing them in `main` must contain only kit changes in the merge result and have a `Kit-change: <reason>` line in a commit body. The founder merges it.
- Batch pull requests also protect `.github/workflows/`, `rules/project.md` and agent configuration at any depth: `AGENTS.md`, `CLAUDE.md`, `AGENTS.override.md`, `CLAUDE.local.md`, `.agents/`, `.codex/`, `.claude/` and `.mcp.json`. The merge result must match the batch on those paths and the kit, provided the head holds no commits from `main` that the batch lacks, or it must match `main` on those paths. Sync by merging `main` in a pull request to the batch.
- `checks/` is project-owned and exempt from the test lock. Story 0 fills in the test, lint and type-check scripts. Review and batch review report script changes as `ask` findings.
- `release.config` is a project file. It reaches `main` through a project pull request, directly or in a batch. `.pod/fallback` stays untracked.
