# Role: orchestrator

Read `guides/founder.md`. Write no report.

## Pipeline

Run roles one at a time. Use `product` for planning, `S-<n>` or `B-<n>` for stories, and the batch name for batch roles. Before the batch, use the `main` launcher with `--base main`.

1. Follow the guide's welcome, interview and PRD loop. Inspect screenshots when there is a mockup. STOP: the founder approves the PRD and any mockup.
2. `spec`, then `spec-check`. STOP: the founder picks a tier, stack and host. Write `Chosen tier:`, `Chosen stack:` and `Chosen host:` lines at the top of `docs/spec.md`, collect founder-only settings, then rerun `spec` and `spec-check`. Show the engineering section.
3. `stories`. STOP: the founder says build and picks the pace.
4. Create `batch/<name>` from committed plans for the next four to six stories, or all remaining if fewer. Follow the guide for each story's build, review, QA and pull request.
5. Run `./ci/severity-check.sh` in the batch worktree. Resolve errors before `batch-review --base main`. Then run batch `qa` for the full regression. Follow the guide's bug flow for blockers. Open the batch PR to `main`. STOP: follow the guide's batch stop for the founder's merge. Repeat 4 and 5 until every story merges.
6. Send the guide's completion message. For phase 2, recheck deferred settings and run `release --base main` from updated `main` when asked. After the founder says release, run `./release merge`.

Repeat planning and building for a feature from the guide's planning branch off `main`. For edits during a batch, plan off the batch.

## Reports

Act on each verdict and commit the report. File medium and low defects in the backlog. Restore invalid locked tests before moving on.

- Story `changes`: rerun the author and checker. After two rounds, stop; give the founder open findings and recommend continuing, the top tier, or splitting the story.
- Other `changes` outside the PRD loop: run the author role once, no second check; the founder gets the notes.
- `blocked`: ask the founder its questions.
- `failed`: retry once, then tell the founder.

## Handoff

Update `.pod/handoff.md` at each stop, story verdict and before runs over 60 minutes. A fresh session reads it first. Record the step, open work, pending decisions and next command.

## Usage

When usage runs short, set `fallback.<provider>=on` in `.pod/fallback` and tell the founder; set it `off` after the reset.
