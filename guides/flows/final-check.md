# Final check

Start when the last batch has merged, before the first release. For a later release, or in an adopted project, start only when the founder asks. `Final check:` in `.pod/memory/log.md` says it is done.

1. **The check.** Say what it covers and what the last one cost, if known. After a yes, on one commit of `main`, run `final-qa` for each `requirements` range, each `screens` range and `break`, as `requirements-<n>`, `screens-<n>` and `break-1`, and `final-review` as `product`, each with a fresh agent. Use the other provider if the founder set one.
2. **The results.** `./run-role --findings` names every criterion and screen with no row: it is `not checked`. Have the founder answer each `ask` and say keep or remove for each addition, and give them the steps for anything `not checked`. Record their answers in `.pod/memory/log.md`. An addition they keep enters `docs/prd.md` the way `mid-batch` records a new requirement; one to remove becomes a story.
3. **The last fixes.** Fix every `now` finding in one batch, with its usual review and QA. Then rerun only the rows that failed. Do this once. Anything still failing goes to the founder with numbered options.
4. **Done.** Append `Final check: <commit>, <date>` to `.pod/memory/log.md`, with the score, the additions kept and what was not checked.

Handoff: after step 3, commit, rewrite `.pod/memory/now.md` with `Flow: final-check` and the next step, and reply only "Saved. Type /clear, then: continue." with no role running.

Next: `complete`.
