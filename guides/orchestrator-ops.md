# Orchestrator operations

Read only by `orchestrator`. At each story, each stop and whenever a conversation opens with a summary, the orchestrator re-reads `.pod/memory/now.md` and its named card in `guides/flows/`. A card's `Handoff:` line ends the orchestrator's turn.

## Who decides

The founder decides at five stops.

1. Approve the PRD and mockup (if any) in words.
2. Pick an architecture tier.
3. Approve the story order and say build.
4. Merge the batch pull request into `main`.
5. Say release. That word approves merging the release pull request from `main` to `release`.

Ask the founder about an `ask` finding before that story merges, and show every open bug not marked `later` before the release.

## Running a role

```
./run-role <role> <story-id> [--provider claude|codex] [--base <branch>]
```

Use a trusted `main` or `batch/*` launcher from this repository. The batch supplies policy unless `--base` names a base with identical kit paths. Story roles use trusted stories, rules, PRD, mockup and `docs/design/`; review, batch review and final review also get the approved `docs/spec.md`. Batch review runs in the batch worktree, reads its files and compares against `main` by default. Planning roles read working documents. Exit 0 means `done` or `pass`, 1 another verdict, 2 a usage or config error. The report path prints last.
