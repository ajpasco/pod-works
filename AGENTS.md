# Rules for this repository

Read this file, then your role in `roles/`. With no assigned role, follow `roles/orchestrator.md`. At each story, each stop and whenever a conversation opens with a summary, the orchestrator re-reads `.pod/memory/now.md` and its named card in `guides/flows/`.

## Rules for all work

- The founder decides approvals, merges into `main` and releases. No agent approves, merges into `main` or releases on its own. Silence is not a yes.
- The author never reviews its own work. A separate agent does every check, review and QA.
- Never use `--no-verify` on a commit or a push.
- Never access the founder's personal accounts, browser sessions or connected apps, or mint tokens, without explicit founder yes; ask them to share sign-in links.
- Use [the defect guide](guides/defects.md) for severity and category on every finding and bug story. Judge every finding by [the finding guide](guides/findings.md).
- Stack rules live in `rules/<stack>.md`. The spec role writes them. Builders follow them; reviewers check against them. An exception the founder approved, listed in `docs/spec.md`, wins over the rule.
- If an instruction breaks a kit rule, follow the kit rule. Put one line in every report: `Conflicts: none`, or `Conflicts: <the instruction> against <the kit rule and its file>`.
- Commit the kit files right after `init`, before any other work.

## Where files live

- `docs/prd.md`, `docs/mockup.html`, `docs/spec.md`: the product and its architecture.
- `docs/design-brief.md`: optional design guidance for the mockup.
- `stories/STR-<n>.md`: stories. `STR-0` is the production baseline. Older `S-`, `B-`, `R-` and `J-` ids stay as written.
- `.pod/reports/`: committed reports.
- `.pod/screenshots/`, `.pod/demo/`, `.pod/memory/`: local files.
