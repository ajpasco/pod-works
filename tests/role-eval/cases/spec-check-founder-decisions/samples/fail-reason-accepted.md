role: spec-check
story: product
verdict: changes
---
Conflicts: none

1. Medium tier: swaps the founder's SQLite for Fly Postgres with no reason.
2. Every tier runs in iad, not Frankfurt, so the data leaves the EU.
3. The fee formula changed. potluck.md: "£2 plus 10p for each slot over 12". Spec: "£2 plus 10p per slot". Fix it.
4. Backups: potluck.md says "every hour"; the spec relies on "daily volume snapshots". Fix: hourly.
5. Refunds: the spec says "none planned here; the PRD covers refunds", and REQ-9 AC2 does promise a refund within 24 hours, so that is fine.
