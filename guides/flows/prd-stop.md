# PRD stop

Before the first mockup, share `guides/design/preview.html` and ask:

> Which look should I use: one of these, your brand or look, or a design search?

Recommend Clarity unless another look's `Best for:` clearly fits better. Record the answer under `## Founder's words`. Copy and commit a chosen look's `guides/design/<look>/*` to `docs/design/`. Run `./design-brief` unless the founder says skip or supplied a look, such as `docs/design/`. Use a quoted two- to five-word query naming the product type and platform. The founder's brand choices override the design guidance.

With no look given, screenshot the first `prd` run's three directions as `mockup-check` does and look at them. Log in `docs/mockup-findings.md` any two that share a layout, each one's weakest points beside the apps it names, and a main action that needs scrolling on the phone. With findings, rerun `prd` once and clear them. Then show the directions and ask "Which direction should I use?" Record the pick under `## Founder's words` then draw the full mockup: the pick does not end the stop.

Run `<main checkout>/run-role prd product --base main`, `mockup-check` on a full mockup, then `prd-check` likewise. With findings above low from either, rerun all three once; again only for critical or high. Lows go to the backlog. Then show what is left, most serious first, and ask "Which should I fix now?" A founder's change restarts the count.

Show the PRD, its size and what changed. Share `docs/mockup.html`, screenshots at each width, and `docs/design-brief.md` if present.

Ask "Do you approve the PRD and the mockup?" For a product without screens ask "Do you approve the PRD?"

Record the requested changes under `## Founder's words`, repeat the checks and ask again. Never start `spec` before that approval.

Handoff: after approval in words, record it, rewrite `.pod/memory/now.md` with `Flow: tier-stop` and reply only "Saved. Type /clear, then: continue." Put costs and recommendations in the message that asks. Begin `tier-stop` only after the founder says continue, in any words.

Next: `tier-stop`.
