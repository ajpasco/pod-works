# Story loop

Start after "build", after a story merge, or with a fix from `mid-batch`.

1. Start each `batch/<name>` from committed plans for four to six stories, or all remaining if fewer.
2. Before Story 0 with no GitHub repository, ask "Should the GitHub repository be private or public?" Explain: private hides the code, but protecting it needs a paid GitHub plan (Pro or higher); public is visible to anyone, with protection on every plan. Recommend private on a paid plan, else public. On the answer, create it and push the initial `main`, batch and `release` branches. Offer pull-request-only protection for those branches and `batch/*`, with all jobs in `pod.yml` and `pod-lock.yml` required, no force-push or deletion, and checks not required when a branch is created. Story 0 is blocked without proof CI can refuse a bad merge.
3. Create each `story/STR-<n>` worktree from the batch. From it, use the batch launcher's absolute path for `build`, `review` and `qa`. For a bug use `fix`; use the trusted base from `mid-batch` when applicable.
4. When both pass, run `git fetch origin +refs/heads/main:refs/remotes/origin/main`. Run `BASE_REF=<batch> <batch path>/ci/test-lock.sh <batch> story/STR-<n>` from the story worktree. Open the story pull request into the batch and check it can merge before waiting on CI. Sync first if it conflicts. Merge with a merge commit after CI passes. If CI fails, save the failing job's log as `.pod/reports/STR-<n>-ci-<UTC time>.md` in the story worktree and rerun `build` or `fix`.
5. After QA and merge: at show-each pace, share the story's screenshots and keep building. At pause pace, for a `Product: yes` story, offer `demo`, show how to try it and wait for "go on". At straight-through pace, say in one line that the story merged, then start the next story in the same turn.

Next: repeat for the next story, read `mid-batch` for a decision or fix, or `batch-stop` when the batch is done.
