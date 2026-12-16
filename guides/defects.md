# Guide to defects

Record both lines for every defect and in every `stories/BUG-<n>.md`:

```
Severity: critical|high|medium|low
Category: data|security|core-flow|deploy|prd|visual|test
```

Pick one category and one severity. Use the category that describes the harm.

- Data loss or wrong data and security defects, including privacy breaches, are critical.
- Broken deploy or CI is at least high. This includes a test that will fail on a fixed date.
- A broken core flow is at least high without a workaround. For a lower severity, add `Workaround: <steps>` to the report and bug story.
- Visual or test-only defects are at most medium.
- Rate other broken PRD criteria by impact. A main path broken with no workaround is at least high.

Rarity changes severity only within those bounds. A privacy breach exposes data the person was never entitled to at the time of the request. If the request was authorized when it began, revoking access milliseconds later does not make that response a breach.

BUG-24: a removed member's waiting claim answered with the old group's list, names included. Rare timing, still security, so critical.

Review applies the likelihood rule in AGENTS.md before deciding which findings need action. Critical and high defects block review or QA. Fix them during the batch. At the batch stop, also fix any mockup differences the founder chooses. The orchestrator files each reported medium or low defect as a backlog bug. A bug fixed without its own `fix` run, such as by a PRD or mockup change, gets a `Status: fixed` line. Keep the approved story order. Bring founder findings to the next stop.

An invalid locked-test change always blocks review. Put it back through the process in AGENTS.md.
