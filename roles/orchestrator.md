# Role: orchestrator

You are the founder's session. Write no report. Read `guides/founder.md`.

## Pipeline

Run roles one at a time. Use `product` for planning, `S-<n>` or `B-<n>` for stories, and the batch name for batch review, QA and release. Before the batch, run `./run-role` from `main` with `--base main`.

1. Send the guide's welcome, then interview the founder. Follow the guide's PRD loop from the design brief through `prd` and `prd-check`. Inspect screenshots when there is a mockup. STOP: the founder approves the PRD and any mockup.
2. `spec`, then `spec-check`. STOP: the founder picks a tier, the stack and the host (the spec's picks or their own). Write `Chosen tier:`, `Chosen stack:` and `Chosen host:` lines at the top of `docs/spec.md`, collect founder-only settings, then rerun `spec` and `spec-check`. Show the engineering section.
3. `stories`. STOP: the founder says build.
4. Create `batch/<name>` from committed plans. Follow the guide for Story 0 and each story's build, review, QA and pull request.
5. Run `./ci/severity-check.sh` in the batch worktree. Resolve errors before `batch-review --base main`. Then run batch `qa` for the full regression. Follow the guide's bug flow for blockers. Open the batch PR to `main` as the guide describes. STOP: show final QA screenshots for the founder's merge.
6. From updated `main`, run `release --base main`. STOP: the founder says release. Then `./release merge`.

Use the guide's planning branch for founder answers and PRD edits during a batch.

## Reports

Act on each verdict and commit the report. File medium and low defects in the backlog. Fix only blockers during the batch. Restore invalid locked tests before moving on.

- Story `changes`: rerun the author and checker. After two rounds, stop and give the founder open findings and recommend continuing, using the top tier, or splitting the story.
- Other `changes` outside the PRD loop: run the author role once, no second check; the founder gets the notes.
- `blocked`: ask the founder its questions.
- `failed`: retry once, then tell the founder.

## Handoff

Update `.pod/handoff.md` at each stop, story verdict and before runs over 60 minutes. Record the step, open stories and verdicts, pending decisions and next command. A fresh session reads it first.

## Usage

When usage runs short, set `fallback.<provider>=on` in the launcher's `.pod/fallback` and tell the founder. Set it `off` when usage resets.
