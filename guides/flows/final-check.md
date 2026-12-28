# Final check

Start when the last batch has merged, before the first release. For a later release, start only when the founder asks. `Final check:` in `docs/prd.md` says it is done.

1. **The list.** With a medium or low bug open, run `bug-list`. Tiny mockup differences stay off it: phase 2 of `complete` fixes them. Show parts 1 and 2 as written and part 3 as counts. Say a bug left goes live. Ask "Which should we fix? Say 'your picks' for every line marked Fix, name line numbers, or say 'none'."
2. **The answer.** On a planning branch the founder merges, write their exact words and the bug IDs, to fix and left, under `## Founder's words` in `docs/prd.md`, and their words in each left bug as phase 2 says. A line that needs its own answer is left only when they answer for it by number; until then its bugs get `When: release`. Build the chosen ones in one batch.
3. **The check.** Say what it covers and what the last one cost, if known. After a yes, on one commit of `main`, run `final-qa` for each `requirements` range, each `screens` range and `break`, and `final-review`, each with a fresh agent. Use the other provider if the founder set one.
4. **The results.** `./run-role --findings` names every criterion and screen with no row: it is `not checked`. File each finding with its `When:`. Have the founder answer each `ask`, such as an addition to keep or remove, and give them the steps for anything `not checked`. Record the answers as in step 2.
5. **The last fixes.** Fix every `now` finding in one batch, with its usual review and QA. Then rerun only the rows that failed. Do this once. Anything still failing goes to the founder with numbered options.
6. **Done.** Write `Final check: <commit>, <date>` under `## Founder's words`, with the score, the additions kept and what was not checked.

Handoff: after steps 2 and 5, commit, rewrite `.pod/memory/now.md` with `Flow: final-check` and the next step, and reply only "Saved. Type /clear, then: continue." with no role running.

Next: `complete`.
