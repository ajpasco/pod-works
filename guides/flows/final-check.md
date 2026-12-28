# Final check

Start from `complete`, once the bugs the founder picked are fixed and merged, before the first release. For a later release, or in an adopted project, start only when the founder asks. `Final check:` in `.pod/memory/log.md` says it is done.

1. **The check.** Say what it covers and what the last one cost, if known. After a yes, on one commit of `main`, run `final-qa` for each range and `break-1`, and `final-review` as `product`, each with a fresh agent. A `requirements` range is whole requirements, about 25 criteria a run, such as `requirements-1-6`; a `screens` range about 25 screens, such as `screens-1-25`. Each range starts right after the last one ends, and the last ends at the last one there is. Before the results are shown, check there is no gap. Use the other provider if the founder set one.
2. **The results.** The two counts that end each `final-qa` report, in the range and with a row, must match; a criterion or screen with no row is `not checked`. A finding "Already filed: BUG-<n>" isn't filed twice. Have the founder answer each `ask` and say keep or remove for each addition, and give them the steps for anything `not checked`. Record their answers in `.pod/memory/log.md`. An addition they keep enters `docs/prd.md` the way `mid-batch` records a new requirement; one to remove becomes a story.
3. **The last fixes.** Fix every `now` finding in one batch, with its usual review and QA. Then rerun only the requirements and screens that failed, as their own ranges, such as `requirements-4-4`. Do this once. Anything still failing goes to the founder with numbered options.
4. **Done.** Append `Final check: <commit>, <date>` to `.pod/memory/log.md`, with the score, the additions kept and what was not checked.

Handoff: after step 3, commit, rewrite `.pod/memory/now.md` with `Flow: final-check` and the next step, and reply only "Saved. Type /clear, then: continue." with no role running.

Next: `complete`.
