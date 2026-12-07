# PRD stop

Before the first mockup, ask:

> Do you have a brand, colours, or an app whose look you like? If not, before I draw the screens, I recommend open-source design guidance for apps like yours, and I'll show you three directions to pick from.

Record the answer under `## Founder's words`. Run `./design-brief` unless the founder says skip. Use a quoted two- to five-word query naming the product type and platform. The founder's brand choices override the design guidance.

With no look given, screenshot the first `prd` run's three directions as `mockup-check` does and look at them. Log in `docs/mockup-findings.md` any two that share a layout, each one's weakest points beside the apps it names, and a main action that needs scrolling on the phone. With findings, rerun `prd` once and clear them. Then show the directions and ask "Which direction should I use?" Record the pick under `## Founder's words` then draw the full mockup: the pick does not end the stop.

Run `prd`, then `prd-check` on the complete PRD and mockup. With findings, rerun both once. Rerun a second time only for a critical or high finding. Then show what is left in plain words, most serious first, and ask "Which should I fix now?" A founder's change restarts the count. Before asking for approval, follow `mockup-check` when there is a mockup.

Show the PRD and what changed. Share `docs/mockup.html`, screenshots at both widths, and `docs/design-brief.md` if present. Give the assumptions.

Ask "Do you approve the PRD and the mockup?" For a product without screens ask "Do you approve the PRD?"

Record the requested changes under `## Founder's words`, repeat the checks and ask again. Never start `spec` before that approval.

Handoff: after approval in words, record it, rewrite `.pod/memory/now.md` with `Flow: tier-stop` and reply only "Saved. Type /clear, then: continue." Put costs and recommendations in the message that asks. Begin `tier-stop` only after the founder says continue, in any words.

Next: `tier-stop`.
