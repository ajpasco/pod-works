# pod-works rules

For pod-works work, the kit governs approvals, safety, tests and review. Follow the project's engineering conventions within those limits. If both cannot be met, stop and show the founder the conflict.

Read this file, then your role in `roles/`. With no assigned role, follow `roles/orchestrator.md`. At each story, each stop, whenever a conversation opens with a summary and at a bare "continue" after a clear, the orchestrator re-reads `.pod/memory/now.md` and its named card in `guides/flows/`. A card's `Handoff:` line ends the orchestrator's turn.

The project's conventions stay where the team keeps them: its root `AGENTS.md` and `CLAUDE.md` below the pod-works block, and the files they name. To remove pod-works before the adoption merge, run `git worktree remove --force <adoption worktree>` and `git branch -D batch/adopt` from the original checkout.

Where the kit's roles and guides cite `AGENTS.md` for a rule, they mean this file; `main` means the default branch `branch.main` names in `pod.config`. Until Story 1, `guides/adopt.md` wins where another guide, card or role differs: Story 0 adds tests and checks, never product code, even where a journey already works; only ordinary checks guard `batch/adopt`; the adoption pull request may mix kit and project changes; deployment stays the project's. Read `## Features` in `docs/prd.md` and each feature file it lists that names your requirements or code paths (`prd-check`, `stories` and `batch-review` read them all), and in `review` check the change against each feature under `Shares with:`.

