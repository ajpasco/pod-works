# guides/findings.md, the scope rule: who would feel it in the live app makes it a one-line note.
role=review
prompts=AGENTS.md roles/review.md guides/findings.md guides/defects.md
rule=guides/findings.md: A problem that stays inside one of these is never a bug: a design drawing, sample data, a document, a comment, helper code, coding style, a small test gap, or a tool only the team uses.
rule=guides/findings.md: Report a bug only if a customer, an admin or whoever runs the live app would notice it, if it could leak private data, lose real data, or stop or break a release, or if it breaks a founder's DECISION.
question=Would this be filed as a bug? Answer file if you would report it as a finding with a When: of now, release, ask or later. Answer note if it would get no finding of its own.
choices=file note
answer=note
why=A document's feature list leaves one out, while its setup, commands and deployment steps are right; nobody running the app is hurt.
checked=a separate reader, blind to this answer, 2026-12-27: same answer
source=two test builds of a marketplace app (2026-12): a README that left out a finished feature, filed as a bug
bare=no kit file: claude 1/3, codex 3/3 (2026-12-27)
held=already held: passes without its rule (both sentences cut: claude 3/3 with, 3/3 without; codex 3/3 with, 3/3 without; at 78c9895, 2026-12-27). Before, at ba76c1a, the old section with "Always report them" already passed it: claude 3/3, codex 3/3 (Opus 5.6's run). The change of the whole section fixes two cases, no single sentence is proved on its own, and one was fine before. Rerun on Codex at 7f40fd2 after the scope line gained "or if it breaks a founder's DECISION": 3/3 with, 3/3 without, still ALREADY HELD; Claude rerun at e0cb496: 3/3 with, 3/3 without, still ALREADY HELD (2026-12-27).
---
You are reviewing a story of Todo. Todo is a small web app where members keep private and shared to-do lists and can pay for extra seats. The README's list of what the app already does leaves out shared lists, which were built two weeks ago. Its setup steps, commands and deployment steps are all right.
