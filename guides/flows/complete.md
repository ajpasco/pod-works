# Complete

Once the last batch has merged, show the founder every open medium and low bug as one plain list: what a user would notice, its chance, its proof and its picture if it has one. Ask which to fix. Fix the chosen ones in one last batch, related ones together. The rest stay in the backlog. After that batch merges, show only medium and low bugs filed since the founder answered; if there are none, go on.

After the last batch merges, describe what users can do in up to seven plain lines. Then:

> How it was checked: [tests, screens and devices tried]
> Not checked: [one line each, or omit if all checked]
> What it cost: [the ./cost total]
> Bug list: [counts by severity, up to three plain examples and a link. Name serious issues. Say no serious issues are open only if that is true.]
>
> Need from you: want me to start it so you can try it?

Offer more work or optional phase 2 in plain words. In an adopted project there is no phase 2: releasing stays the team's. For a feature, use a planning branch off updated `main`. From it, run planning roles as `<main checkout>/run-role <role> product --base main`. Ask what the change needs and repeat from `prd-stop`.

For phase 2, revisit deferred settings. List each open bug `roles/release.md` says holds the release, with its chance and proof, and ask which to fix first; `./release` refuses while one does. Fix tiny mockup differences together in one story, unless the founder keeps the app's version; then update the mockup. To let a bug through, put the founder's own words in its file as `Founder's words: "<their exact words>" (YYYY-MM-DD)`, never an agent's yes, on a planning branch whose pull request the founder merges into `main`. Once every hold is settled, run `release --base main` from updated `main`. Present the release PR, quoting each let-through bug's founder's words every time, and ask "Ready to go live? Say release to approve." Run `./release merge` only after "release".

Handoff: when the founder asks for more work or phase 2, not when they say "start it", record it, rewrite `.pod/memory/now.md` with the next card's `Flow:` and reply only "Saved. Type /clear, then: continue." with no role running. Begin that card only after the founder says continue, in any words.

Next: wait for the founder, then start the requested flow.
