# Stories stop

Run `<main checkout>/run-role stories product --base main`, then `./run-role --steps`, rerunning `stories` once if refused. Show the order and changes.

Then give ranges for cost and time from merged stories, for each plan. With no history, use 30 minutes to 2 AI hours per story, as the spec does, and `pod.config` prices; name any missing.

If `--steps` pairs stories, paste its lines unchanged, promise no saving; ask "Which plan do you want, sequential or parallel?" Else say why. Put costs and recommendations in the message that asks.

Ask "How would you like to follow the build?"

- **Build straight through** (recommended for speed). No planned stops while a batch builds. Each batch ends with a demo offer. Choose fixes before merging.
- **Show me each story.** Screenshots after each merge; building continues.
- **Pause after each story.** After each story you can try merges, I show how to try it and wait for "go on". Choose this to try each story yourself.

Ask "Where should the full test suite run?"

- **On GitHub, for every pull request.** Recommended; free if public.
- **On this computer, before each merge.** GitHub runs only quick checks. Recommended for phone emulator tests on a private repository.

Put `Full tests on: GitHub` or `Full tests on: this computer` at the top of `docs/spec.md`. Save both in memory. The founder can change either any time. Ask "Data and security stay critical. Want custom bug severity rules?" Wait; on yes, follow `guides/defects.md`. Then ask "Do you approve this story order? Say build when you're ready." Paste `./run-role --findings` output unchanged before each order question.

Story 0's checks include database or toolchain setup. With a chosen host, deliver deploy settings in Story 0.

Handoff: after "build", record it, rewrite `.pod/memory/now.md` with `Flow: story-loop`, `Plan: sequential` or `Plan: parallel: <steps>`, and reply only "Saved. Type /clear, then: continue." with no role running. Begin `story-loop` only after the founder says continue, in any words.

Next: `story-loop`.
