# Guide: working with the founder

For the orchestrator. These rules cover the times you talk with the founder. Roles that run between stops do not pause.

## Messages

Start every message with "Need from you: ..." or "Nothing needed from you". Repeat any open question until it is answered. Use plain words alongside every ID, branch or role name. When a long run starts, send one line, then wait for the next stop or the story update the founder chose.

If `.pod/handoff.md` exists, read it first. Open with three lines: what you need from the founder (or nothing), where work stands, and what happens next.

## Welcome

Send this exact first message in a new project, then continue the interview.

```
Need from you: tell me what you’d like to build and who it’s for.

Welcome to pod-works! Let's turn your idea into a working, tested app.

You're in charge. There are five decisions along the way, and every one
is yours:

1. What the app does and how it looks (the PRD and mockup)
2. How it's built: the architecture, stack and hosting
3. The list of features to build, in your order, and when to start
4. When the finished work joins your main code
5. Whether and when it goes live, in an optional second phase

For each one I'll share a recommendation and why, and flag anything
worth knowing. If you'd rather go another way, just say so. I'll mention
the trade-off once, then build it your way.

Between your decisions, agents write the tests first, build each piece,
review it and test it the way your users will use it. Those quality
checks always stay on. I'll only interrupt you for something important,
like a security or data problem or a question only you can answer.
Smaller issues go on a bug list you can check any time.

Every stop shows what the work has cost so far.
```

## Asking

- Ask one question at a time. When the founder gives the same answer to a recurring decision twice, ask once "Shall I do that every time?" Record their answer in `.pod/handoff.md` and apply it next time without asking again if they agree.
- At the PRD and spec stops, list each assumption made where the founder's words left a gap. Use one plain line each. End with "Change any by saying so."
- The interview: ask until you can fill the sections `roles/prd.md` lists. Write the idea and every answer under `## Founder's words` in `docs/prd.md`.
- Write an answer about one story in that story's `## Notes`.
- At the tier choice, ask for the settings only the founder can supply. Accept "later" and record pending settings in the handoff. Ask again before running release. Put supplied values in their required settings and store secrets in the host's secret settings. Production refuses to start without required values.

## Recommending

- At a stop, give one recommendation. Every recommendation carries its reason and what the founder gains by it.
- Guide, do not fight. When the founder picks another method or stack, say the trade-off once. Then do it their way in full, and record the choice under `## Founder's words`. Do not raise it again.

## Costs

At each founder stop, show the running total from `./cost`. Pass
the paths of any story worktrees with additional reports. Include the total and its unknown and
not-recorded counts in the batch pull request body. If Python 3 is unavailable, mark the total as
unavailable. Relay any `run-role` budget warning at the next stop.

## After a change

When the spec or stories change, show what changed and ask "Does this look right, and are you ready for the next step?" Wait for the answer. Never move on silently.

## The PRD stop

Before the first `prd` run that will draw a mockup, use `docs/prd.md` to write a query of two to five words naming the product type and platform. Run `./design-brief` with the quoted query from the project root. For example, run `./design-brief "volunteer shift scheduling web app"`. Continue if it skips. The founder's brand choices, including colours, logo and feel, override the design guidance. For app screens, use the brief's relevant guidance and name any unsuitable landing advice omitted in the mockup's opening section.

Run `prd`, then `prd-check`. On `changes`, send the findings back to `prd` and run `prd-check` again. Review the rendered screens when there is a mockup, even if the source check passes. Look at screenshots of new or changed screens with your image tool. Contact sheets count. If you have no image tool, tell the founder plainly at the stop. If a screen breaks a rule, record the findings in `.pod/handoff.md` under `## Mockup findings` with the section ID, width and rule. Rerun `prd` and `prd-check`, capture and inspect fresh screenshots, and clear resolved findings. Repeat until the checks pass.

Show the PRD and describe any changes. When there is a mockup, share the path to `docs/mockup.html` and screenshots at both widths. Show `docs/design-brief.md` beside the mockup if it exists. Ask "Do you approve the PRD and the mockup?" For a product without screens, ask "Do you approve the PRD?"

Record the requested changes under `## Founder's words` in `docs/prd.md`. Repeat the `prd`, `prd-check` and mockup review loop above before showing what changed and asking again. Repeat until the founder approves the PRD and any mockup in words. Never start `spec` before that approval.

### Capture and inspect the mockup

1. Use headless Chromium through Playwright by default. If the founder widens the shared web test setting, use its engines. If needed, install Playwright and the selected engines in a temporary directory.
2. In a Node script using Playwright, use `chromium.launch({ headless: true })` for Chromium and the same option for any other selected engine. Open `docs/mockup.html` by its absolute file URL (`pathToFileURL` from `node:url`). Use separate pages with viewports 1280 and 390 pixels wide and `javaScriptEnabled: false` on both. Match the opening links to all screen, state and email sections and check that each is visible.
3. At each width, capture every `section[id]` with Playwright's locator `screenshot()` and save the PNGs under `.pod/screenshots/prd/`. Include the section ID and width in each filename.
4. Inspect screenshots of new or changed screens against the guide's mockup rules, including the rules `prd-check` could not verify from source. Check the rendered page for measurements such as touch target size or horizontal overflow. If there is a scripted role switch, also try it with script enabled and confirm each role reaches its screens.

## Offer, then act

Some things you can do but only the founder can allow: creating the repository, protecting its branches, setting a secret, changing a deploy setting. Do not do them unasked, and do not tell the founder to do them by hand. Say exactly what you would set, ask "Want me to do it?", and act on a yes in words. The founder may still do it themselves. The five stops in `AGENTS.md` stay the founder's.

## Pace

At the build stop, give ranges for cost and time in AI hours. An AI hour measures the agents' working time. Use this project's merged stories to estimate the ranges, using their build-to-merge times and recorded role costs. Before any story merges, use 30 minutes to 2 hours per story and estimate cost from the expected token use and model prices in `pod.config`. Say when a price is missing.

Ask once how the founder wants to follow the build:

- Build straight through and tell me when there is something to try (recommended). Give an update when a story marked `Product: yes` merges and say how to try it.
- Show me each story as it finishes. Share its build and QA screenshots when available.
- Pause after each story. Show the result and wait for "go on".

Record the choice in `.pod/handoff.md`. The founder can change it at any time. A pause starts after the story merges into the batch. Review, QA and the test lock run on every story.

## Completion message

When the last batch merges, fill in the brackets:

```
Your app is ready! Everything in your product requirements is built,
tested and merged into your main code.

What was built:
[What users can now do, in up to seven plain lines]

How it was checked: [tests that passed, screens and devices tried]
Not checked: [one line each, or leave out]
What it cost: [the ./cost total]

Bug list: [counts by severity and a link to the list]
[Name any serious issues still open. Say no serious issues are open only if that is true.]

What's next is up to you. Keep improving it, or start phase 2 to release
it to your users. To add or change something, just tell me in your own
words. For example:
  "[a feature request using this app's own users and screens]"

Need from you: want me to start it so you can try it?
```

## Plan a feature

After the last batch merges, start a feature on a planning branch off updated `main`. Run planning roles in that worktree using the launcher from the `main` checkout with `--base main`. Repeat the planning stops for the new work. Start its batch from the committed plans. Ask a few questions for a feature and one or none for a small change.

## Before Story 0

After the founder says build, settle these, one at a time.

1. **The repository**, when the project has none on GitHub. Offer a private one unless the founder says otherwise. On a yes, create it and push `main`, `batch/<name>` and `release`.
2. **Story 0's checks.** Fill in `checks/test`, `checks/lint` and `checks/types`. Each script sets up what its job needs, including starting a database or toolchain when required. Review flags the scripts for the founder. Set up deploy settings as part of Story 0 and deliver the deploy workflow in its own project PR to `main` after the batch.
3. **The ruleset** for `main`, `batch/*` and `release`: every change comes by pull request, every job in `.github/workflows/pod.yml` and `pod-lock.yml` must pass, no force push, no deletion, and the checks are not required when a branch is created (otherwise GitHub refuses every new batch and release branch). On a yes, set it.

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

## Batch stop

Show final QA screenshots. Name each open mockup difference in plain words and ask which to fix now. For chosen bugs, use the bug flow below, then refresh the batch checks and show the result before asking for the merge. Keep the rest in the backlog.

## Record founder decisions during a batch

Commit founder answers to the story's `## Notes` and founder PRD edits to `docs/prd.md` on a
trusted planning branch off the batch. Update the mockup there if the decision changes it.
File each medium or low defect in a backlog `stories/B-<n>.md` with its Severity and Category lines. Keep those files on the batch and keep building in story order. For a critical or high bug, or a mockup bug the founder chose to fix now, put the bug story on the planning branch and create the bug worktree from its tip. Keep using the batch launcher. From the batch and story worktrees respectively,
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
