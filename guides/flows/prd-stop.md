# PRD stop

Before the first mockup, share `guides/design/preview.html` and ask:

> Which look should I use: one of these, your brand or look, or a design search?

Recommend Clarity unless another look's `Best for:` clearly fits better. Promise one mockup in the chosen look; three directions need a design search. Record the answer under `## Founder's words`. Copy and commit a chosen look's `guides/design/<look>/*` to `docs/design/`. Run `./design-brief` only for a design search, with a quoted two- to five-word query naming the product type and platform. Brand choices override the design guidance.

After a design search, screenshot the first `prd` run's three directions as `mockup-check` does and inspect them. Log in `docs/mockup-findings.md` any two sharing a layout, each one's weakest points and a main action that needs scrolling on the phone. With findings, rerun `prd` once. Show the directions and ask "Which direction should I use?" Record the pick likewise, then draw the full mockup: the pick does not end the stop.

Run `<main checkout>/run-role prd product --base main`, `mockup-check` on a full mockup, then `prd-check` likewise. With findings above low from either, rerun all three once; again only for critical or high. Lows go to the backlog. Show what is left and ask "Which should I fix now?" A founder's change restarts the count.

Show the PRD, its size and what changed. Share the last `prd` report's screens page, else screenshots at each width, `docs/mockup.html` and any `docs/design-brief.md`.

Before each "Do you approve the PRD and the mockup?" (without screens: "Do you approve the PRD?"), paste `./run-role --findings` output unchanged.

Record the requested changes under `## Founder's words`; copy and commit a new look likewise. Recheck and ask again. Never start `spec` before that approval.

Handoff: after approval in words, record it, rewrite `.pod/memory/now.md` with `Flow: tier-stop` and reply only "Saved. Type /clear, then: continue." Put costs and recommendations in the message that asks. Begin `tier-stop` only after the founder says continue, in any words.

Next: `tier-stop`.
