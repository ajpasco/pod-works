# Adopt

Detail: `guides/adopt.md`.

1. Ask "What does this app do, and who is it for?" unless `## Founder's words` answers it. Save the answer there.
2. Run `./run-role survey product`. Before its area question, show `./cost`. Save the answer and return point, then reply only "Saved. Type /clear, then: continue."
3. Run `./run-role survey-check product`, on the other provider when both are set up. On `changes`, rerun `survey`, then `survey-check` once.
4. Show the tests, CI workflows and results. With CI results for this exact commit, ask "Without a baseline, an old test failure found later counts as a new bug and can't be skipped. Should I establish a baseline using [matching CI results]?" and wait; else explain the gap. Record `Baseline:` as the guide says. Only a failure the baseline proves identical skips its one test, with a bug.
5. Only with existing tests, ask "I recommend using your tests. We'll add journey tests in your framework and lock the new tests so stories can change them only through the approved test-first process. A separate pod harness leaves yours running alongside it, with two suites and two CI jobs to keep green. Use yours or build ours?" and wait; without, build ours. Record `Harness:` as the guide says.
6. Ask "Data and security stay critical. Want custom bug severity rules?" Wait; on yes, follow `guides/defects.md`.
7. Paste `./run-role --findings` output unchanged. Show both documents, what the guide lists and `./cost`. Ask "Does this describe your app as it is today? Say adopt when it does, and I'll add the checks and the tests that pin it. No product code changes." Recheck any correction, then ask again.

Before Story 0, prove a failing check blocks a pull request into `batch/adopt`. Then one pull request to the default branch, which the founder merges.

Handoff: on "adopt", record it under `## Founder's words`, save `Flow: story-loop`, `Next: STR-0` and `Adoption: guides/adopt.md`, and reply only "Saved. Type /clear, then: continue."

Next: `story-loop`.
