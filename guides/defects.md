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
- Test-only defects are at most medium. Visual defects are at most high. In the built app a visual defect is at least high when any of these shows at 100% zoom, 1280 or 390 CSS pixels wide or a `guides/mobile.md` device size:
  1. Parts overlap that the mockup draws apart.
  2. Content is cut off, or the page scrolls sideways.
  3. An image is stretched or broken.
  4. Edges the mockup lines up sit 4 pixels or more apart.
  5. A part the mockup draws is missing or in another section.
  6. A hover or focus state the mockup draws never shows.

  5 and 6 count only with the app's and the mockup's screenshots cited; without both, report the difference for QA to check. Differences due only to sample content do not count. Other visual defects, and any in a mockup, are at most medium.
- Rate other broken PRD criteria by impact. A main path broken with no workaround is at least high.

The founder's `severity.<category>=<lowest>-<highest>` lines in `pod.config` replace a category's limits, and `## Bug severity` in `rules/project.md` adds rules in plain words. Data and security stay critical.

Rarity changes severity only within those bounds. A privacy breach exposes data the person was never entitled to at the time of the request. If the request was authorized when it began, revoking access milliseconds later does not make that response a breach.

BUG-24: a removed member's waiting claim answered with the old group's list, names included. Rare timing, still security, so critical.

Review applies the likelihood rule in AGENTS.md before deciding which findings need action. Critical and high defects block review or QA. Fix them during the batch. At the batch stop, also fix any mockup differences the founder chooses. The orchestrator files each reported medium or low defect as a backlog bug. When a bug's fix merges, or a PRD or mockup change fixes it, add `Status: fixed` to its file. Keep the approved story order. Bring founder findings to the next stop.

An invalid locked-test change always blocks review. Put it back through the process in AGENTS.md.

To change bug rules, the orchestrator writes the founder's limits in `pod.config` and plain rules in `rules/project.md`, its kit text within 150 words, runs `./ci/severity-check.sh`, shows the lines removed and added, and offers to re-rate open bugs.
