# Scorecard for the finished code

Does the code do what the approved spec and rules say? This card is fixed: nobody changes it during a review.

| # | Area | Points | What belongs here |
| --- | --- | --- | --- |
| 1 | Architecture | 10 | The parts, who talks to whom, and where outside services are called. |
| 2 | Structure | 10 | Where files go, thin endpoints, and where business rules live. |
| 3 | Conventions | 10 | The rule files: naming, formats, settings, and what may be used where. |
| 4 | Data | 10 | Tables, constraints, indexes, what must never change, and undoing a schema change. |
| 5 | The hard parts | 15 | What the spec calls difficult or risky. |
| 6 | Security and privacy | 15 | Sign-in, sessions, who can see and do what, limits, secrets, and what stays out of logs and public pages. |
| 7 | Errors and logging | 10 | How failures are handled, the promised messages, logs and monitoring. |
| 8 | Tests and checks | 10 | The promised kinds of test, and the automatic checks. |
| 9 | Running it | 5 | Setup, health checks, backup, restore, rollback and their instructions. |
| 10 | Tools | 5 | The picks and versions the spec names. |

## Scoring

- An area earns its points times (`kept` + half of `partly`) ÷ promises checked.
- A `partly` or `broken` promise that is LOSS, EXPOSED or MISLED in `guides/findings.md` limits its area to half its points.
- An area with no promises is left out, and the total is scaled to 100.
- Show how many promises each area checked. Under 85%, the area and the total are provisional. Under half, the area isn't scored and there is no total.
