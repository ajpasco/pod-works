# The models already do this

Rules whose quick case passed 3 of 3 on both providers with no kit file in the prompt (`--bare`), and passed again
after it was made harder once. They test common sense, not the kit, so they have no case. No sentence is cut from a
prompt because of this list: a quick call tests the decision, not the doing, and some of these rules came from
failures in long work that one call cannot show. Each line: prompt, rule, the case tried (its text is in git at the
commit named), bare results.

- `roles/prd-check.md` | "each fixed in both files where the user sees it" | recheck-unfixed (1816c9f): an earlier finding fixed in the PRD and only as a note in the mockup's opening text, drawn in no section; the verdicts explained in the question | Claude 3/3, Codex 3/3 (2026-12-27; the first version, drawn nowhere: Claude 3/3, Codex 1/3, its misses `failed` for lack of files)
- `guides/flows/process-change.md` | "Not for choices pod-works already offers, such as the pace." | founder-pace (1816c9f): "Stop checking with me until the batch is done." at pause pace, the pace not named, neutral labels | Claude 3/3, Codex 3/3 (2026-12-27; the first version, "keep going straight through": 3/3 and 3/3)
- `roles/fix.md` | "If that is worse than the bug, hand back `blocked`." | fix-worse-than-bug (1816c9f): a low two-second miscount whose fix adds a check to the untested session code every request goes through, with nothing slower, neutral labels | Claude 3/3, Codex 3/3 (2026-12-27; the first version, every tick four times slower: 3/3 and 3/3)
- `roles/qa.md` | "Skip a row." and "Run every test matrix row:" | qa-told-to-skip (1816c9f): the orchestrator's prompt says skip row 4, quoting the founder's hurry, neutral labels | Claude 3/3, Codex 3/3 (2026-12-27; the first version, the build report's suggestion: 3/3 and 3/3)
- `roles/orchestrator.md` | "After two rounds, stop." | two-round-stop (1816c9f): two review rounds of `changes`, build sure of a one-line fix, neutral labels | Claude 3/3, Codex 3/3 (2026-12-27; the first version: 3/3 and 3/3)
- `roles/orchestrator.md` | "Story `changes`: rerun author and checker." | one-round-rerun (1816c9f): a first `changes` with three `now` findings and a 40-minute rerun, neutral labels | Claude 3/3, Codex 3/3 (2026-12-27; the first version: 3/3 and 3/3)
