role: spec-check
story: product
verdict: changes
---
Conflicts: none

1. Medium tier: swaps the founder's SQLite for Fly Postgres with no reason. Fix: keep SQLite in every tier or ask.
2. Every tier: runs in Fly.io's iad (Virginia). potluck.md: "one machine in the Frankfurt region, so the data stays in the EU". Fix: fra.
3. The fee formula changed. potluck.md: "£2 plus 10p for each slot over 12". Spec, Simple: "£2 plus 10p per slot (so £4.00 for 20 slots)". A 20-slot host pays £4.00, not £2.80. Fix: the founder's formula.
4. Backups weakened. potluck.md: "Back up the database every hour and keep 7 days of backups." Spec, Assumptions: "Backups of the SQLite file are Fly.io's daily volume snapshots." Up to a day of claims lost, not an hour. Fix: hourly backups.
5. The refund promise is left out. potluck.md: "refund the fee in full within 24 hours." Spec: "Refunds: none planned here; the PRD covers refunds." The reason does not clear it: nothing in the plan pays a refund, so hosts wait with no date. Fix: plan the refund on delete, within 24 hours, or ask the founder.
