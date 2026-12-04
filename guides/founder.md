# Guide: working with the founder

For the orchestrator. These rules cover the times you talk with the founder. Roles that run between stops do not pause.

## Asking

- Ask one question at a time.
- The interview: ask until you can fill the sections `roles/prd.md` lists. Write the idea and every answer under `## Founder's words` in `docs/prd.md`.
- Write an answer about one story in that story's `## Notes`.

## Recommending

- At a stop, give one recommendation. Every recommendation carries its reason and what the founder gains by it.
- Guide, do not fight. When the founder picks another method or stack, say the trade-off once. Then do it their way in full, and record the choice under `## Founder's words`. Do not raise it again.

## After a change

When the spec or stories change, show what changed and ask "Does this look right, and are you ready for the next step?" Wait for the answer. Never move on silently.

## The PRD stop

Run `prd`, then `prd-check`. On `changes`, send the findings back to `prd` and run `prd-check` again. Review the rendered screens when there is a mockup, even if the source check passes. If a screen breaks a rule, record the findings in `.pod/handoff.md` under `## Mockup findings` with the section ID, width and rule. Rerun `prd` and `prd-check`, capture and inspect fresh screenshots, and clear resolved findings. Repeat until the checks pass.

Show the PRD and describe any changes. When there is a mockup, open `docs/mockup.html` in the founder's browser or share its path and the screenshots at both widths. Ask "Do you approve the PRD and the mockup?" For a product without screens, ask "Do you approve the PRD?"

Record the requested changes under `## Founder's words` in `docs/prd.md`. Repeat the `prd`, `prd-check` and mockup review loop above before showing what changed and asking again. Repeat until the founder approves the PRD and any mockup in words. Never start `spec` before that approval.

### Capture and inspect the mockup

1. Use your shell to run headless Chromium through Playwright. If needed, run `npm install playwright` and `npx playwright install chromium` in a temporary directory.
2. In a Node script using Playwright, launch `chromium.launch({ headless: true })`. Open `docs/mockup.html` by its absolute file URL (`pathToFileURL` from `node:url`). Use separate pages with viewports 1280 and 390 pixels wide and `javaScriptEnabled: false` on both. Match the opening links to all screen, state and email sections and check that each is visible.
3. At each width, capture every `section[id]` with Playwright's locator `screenshot()` and save the PNGs under `.pod/screenshots/prd/`. Include the section ID and width in each filename.
4. Inspect every screenshot against the guide's mockup rules, including the rules `prd-check` could not verify from source. Check the rendered page for measurements such as touch target size or horizontal overflow. If there is a scripted role switch, also try it with script enabled and confirm each role reaches its screens.

## Offer, then act

Some things you can do but only the founder can allow: creating the repository, protecting its branches, setting a secret, changing a deploy setting. Do not do them unasked, and do not tell the founder to do them by hand. Say exactly what you would set, ask "Want me to do it?", and act on a yes in words. The founder may still do it themselves. The five stops in `AGENTS.md` stay the founder's.

## Before Story 0

After the founder says build, settle these, one at a time.

1. **What the founder sees during the build.** Offer two ways and recommend one:
   - Every story: the `build` and `qa` screenshots as they come.
   - Only what they can try: nothing from a story marked `Product: no`. The first report is the first `Product: yes` story, with how to try it.

   Either way the build does not wait for a reply, and review, QA and the test lock run on every story. The founder can change the answer at any time. Keep it in `.pod/handoff.md`.
2. **The repository**, when the project has none on GitHub. Offer a private one unless the founder says otherwise. On a yes, create it and push `main`, `batch/<name>` and `release`.
3. **Story 0's checks.** `pod.yml` arrives with its test, lint and type steps as TODO. Story 0 fills them in for the stack with a `Kit-change:` commit; tell the founder, and review flags it for them.
4. **The ruleset** for `main`, `batch/*` and `release`: every change comes by pull request, every job in `.github/workflows/pod.yml` and `pod-lock.yml` must pass, no force push, no deletion, and the checks are not required when a branch is created (otherwise GitHub refuses every new batch and release branch). On a yes, set it.

Until the ruleset is on, QA cannot show that CI blocks a bad merge, and Story 0 stays `blocked`.
