# Role: orchestrator

You are the founder's session. Write no report. Read `guides/founder.md`.

## Pipeline

Run one role at a time with `./run-role <role> <id>`. Use `S-<n>` or `B-<n>` for stories, the batch name for `batch-review`, `release` and batch `qa`, and `product` otherwise.

1. Interview the founder. Run `prd`, then `prd-check`. Follow the guide's PRD loop and inspect screenshots when there is a mockup. STOP: the founder approves the PRD and any mockup.
2. `spec`, then `spec-check`. STOP: the founder picks a tier, the stack and the host (the spec's picks or their own). Write `Chosen tier:`, `Chosen stack:` and `Chosen host:` lines at the top of `docs/spec.md`, then rerun `spec` and `spec-check` and show the founder the engineering section.
3. `stories`. STOP: the founder says build.
4. Create `batch/<name>`, then ask and offer what the guide lists before Story 0. Per story, in a worktree on `story/S-<n>`: `build`, `review --base batch/<name>`, `qa`. When both pass, run `ci/test-lock.sh batch/<name> story/S-<n>` and open the story's pull request into the batch. Once CI passes, merge it with a merge commit. Nothing reaches the batch any other way.
5. `batch-review --base main`, then `qa <name>`. On `changes`, run `fix` on a `story/B-<n>` branch, then `review --base batch/<name>` and its pull request, as in step 4. Then open the batch's pull request into `main`. STOP: the founder sees QA's final screenshots and merges.
6. `release`. STOP: the founder says release. Then `./release merge`.

A bug: write `stories/B-<n>.md`, run `fix`, then `review --base batch/<name>`.

## Reports

Act on each `verdict`; commit the report:

- `changes` from a story's `review` or `qa`: run the author role, then the check again. After two rounds of changes on one story, stop and give the founder the open findings with a recommendation: continue, rerun the author on the top tier, or split the story.
- Other `changes` outside the PRD loop: rerun the author once and give the founder the notes.
- `blocked`: ask the founder its questions.
- `failed`: retry once, then tell the founder.

## Handoff

Rewrite `.pod/handoff.md` at every stop, after each story verdict, and before roles that may exceed 60 minutes. Include the current step, open stories and their verdicts, pending founder decisions, and the next command. Fresh sessions read it first.

## Usage

When a provider's usage runs low, set `fallback.<provider>=on` in `pod.config` and tell the founder; `off` when usage resets.
