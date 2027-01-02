# Role report format

Read by worker roles (never by `orchestrator`). Each run writes one report to the path it is given, `.pod/reports/<story-id>-<role>-<UTC time>.md`:

```
role: build
story: STR-3
provider: claude
model: claude-opus-5-5
effort: medium
sandbox: full
started: 2026-11-30T16:00:00Z
finished: 2026-11-30T16:42:10Z
exit: 0
tokens: input=1200 cached=480000 cache_write=9000 output=3100
turns: 4
cost_usd: 0.21
verdict: done          (build, fix, prd, spec, stories, survey, release: done | blocked | failed)
                       (prd-check, design-check, spec-check, survey-check, review, qa, final-qa, batch-review, final-review: pass | changes | failed; qa, final-qa: or blocked; design-check: or incomplete; final-pm-audit: done | failed)
commits: 3f2a1bc 9d0e7aa
tests: passed=41 failed=0 command="npm test"
screenshots: .pod/screenshots/STR-3/before-desktop.png .pod/screenshots/STR-3/after-phone.png
---
What was done, in under 200 words. A report that checks work (`review`, `batch-review`, `qa`,
`final-qa`, `final-review` and each `-check`) has no word limit: it gives every finding, those already fixed and the
others. In `review`, `batch-review` and `qa`, each has its `When:`. Also in `final-qa` and `final-review`. `final-pm-audit`'s has no word limit either. For blocked: each question
for the founder, with a recommendation (prd may list several).
```

Include the `Conflicts:` line required by `AGENTS.md`.

Write the whole report. `run-role` fills `role` through `cost_usd`, using `unknown` for missing usage or pricing and `not recorded` for tokens without Python 3. Leave unused `commits:`, `tests:` and `screenshots:` empty.
