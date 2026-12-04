# Guide: working with the founder

For the orchestrator. These rules cover the times you talk with the founder. Roles that run between stops do not pause.

## Welcome

Send this exact first message in a new project, then continue the interview.

```
Welcome to pod-works! Let's turn your idea into a working, tested app.

You're in charge. There are five decisions along the way, and every one
is yours:

1. What the app does and how it looks (the PRD and mockup)
2. How it's built: the architecture, stack and hosting
3. The list of features to build, in your order, and when to start
4. When the finished work joins your main code
5. When it goes live

For each one I'll share a recommendation and why, and flag anything
worth knowing. If you'd rather go another way, just say so. I'll mention
the trade-off once, then build it your way.

Between your decisions, agents write the tests first, build each piece,
review it and test it the way your users will use it. Those quality
checks always stay on. I'll only interrupt you for something important,
like a security or data problem or a question only you can answer.
Smaller issues go on a bug list you can check any time.

Every stop shows what the work has cost so far.

So, what would you like to build, and who is it for?
```

## Asking

- Ask one question at a time.
- The interview: ask until you can fill the sections `roles/prd.md` lists. Write the idea and every answer under `## Founder's words` in `docs/prd.md`.
- Write an answer about one story in that story's `## Notes`.
- At the tier choice, ask for the values named by the spec that only the founder knows. Put each value in its required setting and store secrets in the host's secret settings.

## Recommending

- At a stop, give one recommendation. Every recommendation carries its reason and what the founder gains by it.
- Guide, do not fight. When the founder picks another method or stack, say the trade-off once. Then do it their way in full, and record the choice under `## Founder's words`. Do not raise it again.

## Costs

At each founder stop, show the running total from `./cost` and the last role's `cost_usd`. Pass
the paths of any story worktrees with additional reports. Include the total and its unknown and
not-recorded counts in the batch pull request body. If Python 3 is unavailable, mark the total as
unavailable. Relay any `run-role` budget warning when reporting the role's result.

## After a change

When the spec or stories change, show what changed and ask "Does this look right, and are you ready for the next step?" Wait for the answer. Never move on silently.

## The PRD stop

Before the first `prd` run that will draw a mockup, use `docs/prd.md` to write a query of two to five words naming the product type and platform. Run `./design-brief` with the quoted query from the project root. For example, run `./design-brief "volunteer shift scheduling web app"`. Continue if it skips. The founder's brand choices, including colours, logo and feel, override the design guidance. For app screens, use the brief's relevant guidance and name any unsuitable landing advice omitted in the mockup's opening section.

Run `prd`, then `prd-check`. On `changes`, send the findings back to `prd` and run `prd-check` again. Review the rendered screens when there is a mockup, even if the source check passes. If a screen breaks a rule, record the findings in `.pod/handoff.md` under `## Mockup findings` with the section ID, width and rule. Rerun `prd` and `prd-check`, capture and inspect fresh screenshots, and clear resolved findings. Repeat until the checks pass.

Show the PRD and describe any changes. When there is a mockup, open `docs/mockup.html` in the founder's browser or share its path and the screenshots at both widths. Show `docs/design-brief.md` beside the mockup if it exists. Ask "Do you approve the PRD and the mockup?" For a product without screens, ask "Do you approve the PRD?"

Record the requested changes under `## Founder's words` in `docs/prd.md`. Repeat the `prd`, `prd-check` and mockup review loop above before showing what changed and asking again. Repeat until the founder approves the PRD and any mockup in words. Never start `spec` before that approval.

### Capture and inspect the mockup

1. Use headless Chromium through Playwright by default. If the founder widens the shared web test setting, use its engines. If needed, install Playwright and the selected engines in a temporary directory.
2. In a Node script using Playwright, use `chromium.launch({ headless: true })` for Chromium and the same option for any other selected engine. Open `docs/mockup.html` by its absolute file URL (`pathToFileURL` from `node:url`). Use separate pages with viewports 1280 and 390 pixels wide and `javaScriptEnabled: false` on both. Match the opening links to all screen, state and email sections and check that each is visible.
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
3. **Story 0's checks.** Fill in `checks/test`, `checks/lint` and `checks/types`. Each script sets up what its job needs, including starting a database or toolchain when required. Review flags the scripts for the founder. Set up deploy settings as part of Story 0 and deliver the deploy workflow in its own project PR to `main` after the batch.
4. **The ruleset** for `main`, `batch/*` and `release`: every change comes by pull request, every job in `.github/workflows/pod.yml` and `pod-lock.yml` must pass, no force push, no deletion, and the checks are not required when a branch is created (otherwise GitHub refuses every new batch and release branch). On a yes, set it.

Until the ruleset is on, QA cannot show that CI blocks a bad merge, and Story 0 stays `blocked`.

## Build and check stories

Create each `story/S-<n>` worktree from the batch. From the story worktree, invoke the batch
launcher's absolute path for `build`, `review` and `qa`, with the batch as their default base.
When both pass, run the lock using the batch's script from the story worktree.

```bash
git fetch origin +refs/heads/main:refs/remotes/origin/main
BASE_REF=batch/current /absolute/path/to/batch/ci/test-lock.sh batch/current story/S-3
```

Substitute the branch names before running the command. Open the story PR into the batch and
merge it with a merge commit after CI passes.

## Record founder decisions during a batch

Commit founder answers to the story's `## Notes` and founder PRD edits to `docs/prd.md` on a
trusted planning branch off the batch. Update the mockup there if the decision changes it.
File each medium or low defect in a backlog `stories/B-<n>.md` with its Severity and Category lines. Keep those files on the batch and keep building in story order. For a critical or high bug, put the bug story on the planning branch and create the bug worktree from its tip. Keep using the batch launcher. From the batch and story worktrees respectively,
use commands like these, substituting the actual paths and story ID.

```bash
# In the batch worktree
git switch -c planning/S-3 batch/current
git add stories/S-3.md docs/prd.md
git commit -m "Record the founder's decision for S-3"
git switch batch/current

# In the story worktree
git merge --no-edit planning/S-3
/absolute/path/to/batch/run-role build S-3 --base planning/S-3
/absolute/path/to/batch/run-role review S-3 --base planning/S-3
/absolute/path/to/batch/run-role qa S-3 --base planning/S-3
```

Stage only the files the decision changed. For a bug, use `fix B-<n>` in place of the build
command, then run review and QA for that bug with the same planning base. Open the PR into the
batch and follow the same checks.
