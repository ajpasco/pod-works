# Stories stop

Run `<main checkout>/run-role stories product --base main` and show the order. Show what changed on revisions.

Then give ranges for cost and time in AI hours from merged stories' build-to-merge times and role costs. With no history, use 30 minutes to 2 AI hours per story, as the spec does, and estimate cost from expected tokens and `pod.config` prices. Say when a price is missing.

Ask "How would you like to follow the build?"

- **Build straight through** (recommended for speed). No planned stops while a batch builds. Each batch ends with a demo offer. Choose fixes before merging.
- **Show me each story.** Screenshots after each merge; building continues.
- **Pause after each story.** After each story you can try merges, I show how to try it and wait for "go on". Choose this to try each story yourself.

Then ask "Where should the full test suite run?"

- **On GitHub, for every pull request.** Recommended unless tests start a phone emulator. Free for a public repository.
- **On this computer, before each merge.** GitHub runs only the quick checks. Recommended when tests start a phone emulator: a private repository's free GitHub minutes are limited.

Put `Full tests on: GitHub` or `Full tests on: this computer` at the top of `docs/spec.md`. Save both in memory. The founder can change either any time. Ask "Data and security stay critical. Want custom bug severity rules?" Wait; on yes, follow `guides/defects.md`. Then ask "Do you approve this story order? Say build when you're ready." Paste `./run-role --findings` output unchanged before each order question.

Story 0 fills `checks/test`, `checks/lint` and `checks/types`, including database or toolchain setup. With a chosen host, deliver deploy settings in Story 0.

Handoff: after "build", record it, rewrite `.pod/memory/now.md` with `Flow: story-loop` and reply only "Saved. Type /clear, then: continue." with no role running. Put costs and recommendations in the message that asks. Begin `story-loop` only after the founder says continue, in any words.

Next: `story-loop`.
