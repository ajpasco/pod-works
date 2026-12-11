# The pod-works guide

This guide is for people trying pod-works for the first time. It explains what the kit does, what you need, how to start, what happens at each step, and what to do when something goes wrong. No programming knowledge is needed to follow it, though you will type a few commands.

## What pod-works is

pod-works turns an idea for an app into a working, tested app. AI agents (Claude or Codex) do the writing, building, reviewing and testing. You make the decisions.

You are the **founder**. The AI that talks to you is the **orchestrator**. It never writes the app itself; it hands each job to a fresh AI session with one short role (writer, checker, builder, reviewer, tester), reads their reports, and brings you only the decisions that are yours.

Quality checks always stay on:

- Tests are written and locked **before** each feature is built, so a builder can't weaken a test to make it pass.
- A separate reviewer and a separate tester check every feature.
- GitHub runs the checks on every change and refuses to merge anything that fails. Merging into your main code is your decision: the orchestrator and its agents are told never to do it. They use your GitHub login, so this is a rule they follow, not a lock.

## Your five decisions

1. **What the app does and how it looks.** You approve a written description (the PRD) and a clickable mockup.
2. **How it is built.** You pick a tier (Simple: one app; Medium: a front end and a back end; Complex: services built for scale), the technology and the hosting.
3. **The features and their order.** You approve the list of stories and say "build".
4. **When finished work joins your main code.** You merge each batch on GitHub yourself.
5. **Whether it goes live.** Optional, at the very end.

At each one the orchestrator gives a recommendation and its reason. You can always say "do it differently"; it will name the trade-off once, then do it your way.

## What you need

**Accounts**

- **Claude Code** (signed in) or **Codex CLI** (signed in). Either works; you need only one.
- **A GitHub account**, with the GitHub command-line tool `gh` installed and signed in (`gh auth login`). The kit uses GitHub to run the checks and protect your main code.
  - Branch protection on a **private** repository needs a paid GitHub plan (Pro or higher). On a free plan, make the app's repository public, or ask the orchestrator what it recommends.

**On your computer** (macOS, or Windows with Git for Windows; Linux runs the kit's own tests, but no full app build has run there yet)

- `git` and `bash` (already on macOS and Linux; on Windows, install [Git for Windows](https://git-scm.com/download/win), which brings both)
- `jq` (only for going live; `brew install jq` on macOS, `winget install jqlang.jq` on Windows)
- Python 3 (optional; it adds cost tracking and design guidance). On Windows, install it from python.org or `winget install Python.Python.3.13`; the Microsoft Store placeholder that only opens the Store does not count.

WSL on Windows also works: follow the macOS and Linux steps inside it.

**Get the kit.** Clone it:

```
git clone https://github.com/ajpasco/pod-works.git ~/pod-works
```

On Windows (Command Prompt): `git clone https://github.com/ajpasco/pod-works.git %USERPROFILE%\pod-works`

**Money and time.** The orchestrator shows what the work has cost at every stop, as the equivalent API price. If you use a Claude or ChatGPT subscription, that's what it would cost at API prices, not what you're billed. In our test runs, planning (description, mockup, technical plan, story list) took 2 to 4 hours and $20 to $90; each feature then took 30 minutes to 2 hours and roughly $10 to $35. A small app is a day of AI time, mostly unattended. Heavy use can reach your subscription's limits; the orchestrator tells you if it switches to a fallback.

## Start a project

Open a terminal and run these four lines. Replace `my-app` with your app's folder name (it becomes the GitHub repository name too).

```
git init -b main ~/my-app && cd ~/my-app
~/pod-works/init .
git add -A && git commit -m "Add the pod-works kit"
```

**On Windows**, in Command Prompt or PowerShell (this assumes you cloned the kit to `%USERPROFILE%\pod-works`):

```
git init -b main %USERPROFILE%\my-app
cd %USERPROFILE%\my-app
%USERPROFILE%\pod-works\init.cmd .
git add -A
git commit -m "Add the pod-works kit"
```

In PowerShell, run the kit with `& "$env:USERPROFILE\pod-works\init.cmd" .` and use `$env:USERPROFILE` instead of `%USERPROFILE%` in the other lines. Type `init.cmd` in full: PowerShell would open the file named `init` instead of running it. On Windows, `init` also marks the kit's scripts executable in Git by staging them, so they stay runnable for collaborators on macOS and Linux; the `git add -A` that follows picks them up. The kit's other commands come with the same `.cmd` helpers (`.\cost.cmd`, `.\design-brief.cmd`, `.\release.cmd`, `.\run-role.cmd`); each runs the real script through Git for Windows. `init` also adds rules to `.gitattributes` so Windows keeps the kit's scripts in the format bash needs.

If you use Codex, open `pod.config` in a text editor first. Change `provider.default=claude` to `provider.default=codex`, and check the model lines near the top match models your account can use. Without that change, the first role looks for Claude and stops.

**What the agents can do on your computer.** Checkers and reviewers only read files. The planners (description, mockup, technical plan, stories) edit files in the project and run no commands. Builders, testers, fixers and release run commands as you: they install packages, start the app, run tests and use your `gh` login.

- On Claude those roles run with permission prompts and Claude's sandbox turned off. They may also have the Claude connectors you've set up (such as email or chat); turn off any you don't want a builder to use.
- On Codex they run with full access, which includes writing outside the project folder.

Treat them like an engineer working on your machine: use a computer and accounts you're comfortable with, and keep other projects' secrets out of reach.

Now open the AI in that folder:

- **Claude:** run `claude`. When it asks **"Do you trust this folder?"**, choose **Yes, I trust this folder**. Claude asks before it runs a command; when it asks about `./run-role`, `git` or `gh`, choose the option that stops it asking again for that command, or it will pause at every step.
- **Codex:** run `codex --dangerously-bypass-approvals-and-sandbox`. (A sandboxed Codex can't start the role sessions.) Choose **Trust and continue**, then **Trust all and continue** when it asks about hooks.

Type:

```
start pod-works
```

The orchestrator welcomes you and asks what you'd like to build.

## Step 1: describe your idea

Write a few lines: what the app does, who it's for, and the main things a person does in it. Plain sentences or a short list both work. For example:

> A habit tracker. One person signs in, adds up to five daily habits, ticks them off each day, and sees their current streak.

The orchestrator then asks a few questions, one at a time: how people sign in, where it runs (website, phone, desktop), what "production ready" means to you, and similar. Short answers are fine. If you don't know, say so and ask for its recommendation.

## Step 2: the look

It asks whether you have a brand, colours or an app whose look you like. If not, it uses open-source design guidance and shows you **three directions**, each with a different layout, type and density. Pick one ("B", or "B but with A's colours").

It then draws the full clickable mockup in that direction, checks it at phone and desktop widths, and fixes the weakest parts before showing you.

## Step 3: approve the description and mockup (decision 1)

You get the description (`docs/prd.md`), the mockup (`docs/mockup.html`; open it in a browser), screenshots at both widths, and the assumptions it made.

Ask for any change in plain words. When you're happy, say so clearly, for example:

> I approve the PRD and the mockup.

Only clear words count as approval. Silence or "looks nice" doesn't.

## Step 4: hosting and the technical plan (decision 2)

Before writing the technical plan, it asks about hosting:

- **"Do you already have a hosting provider for this app?"** If yes, it designs for that host and doesn't push prices on you.
- If no: **"Would you like us to recommend one based on your monthly budget?"** Say a budget, and it recommends a host within it and shows the monthly cost.
- If no again: **"Shall we just build the app and you handle deployment?"** It builds the app production-ready and deployable anywhere, and doesn't deploy it.

Then it asks whether you have a tech stack in mind (languages, frameworks, database). Name one, or let it recommend one; a stack you name is used in every tier.

It then writes the plan, has it checked against current published guidance, and offers three tiers in a table that names each one's architecture: **Simple**, one app (a monolith, layered); **Medium**, a front end and a separate back-end API (layered or feature folders); **Complex**, services split by area of the product, each owning its data (domain-driven). Pick one; the recommendation is usually the simplest that meets your needs. If you pick something else, it tells you once what that adds in time and cost and asks whether to continue with your choice.

It may ask for things only you can give: a domain name, an email sender address, a cloud project name. "Later" is a fine answer; it asks again before going live.

## Step 5: approve the stories and say build (decision 3)

It splits the app into **stories** (STR-1, STR-2, ...), each a small piece a user can see, and shows the order with a time and cost range. First it asks how you'd like to follow the build:

- **Build straight through** (recommended for speed): No planned stops while a batch builds. At the end of each batch it offers a demo of everything in it, and you choose what to fix before you merge.
- **Show me each story**: it shares screenshots after each story merges and keeps going.
- **Pause after each story**: after each story you can try, it shows you how and waits for "go on". Choose this to try each story yourself.

Then it asks you to approve the order. If you agree:

> I approve this story order. Build.

## Step 6: GitHub setup

Before the first story, it asks whether the GitHub repository (named after your folder) should be private or public. Private hides your code, but protecting its branches needs a paid GitHub plan (Pro or higher); public is visible to anyone and protection works on every plan. It then offers to protect the branches, so nothing merges without passing the checks. Say yes.

It then proves the protection works with a throwaway pull request that must fail. **If it says no checks started**, open your repository on github.com, click the **Actions** tab, and if there's a green button to enable workflows, click it. GitHub sometimes holds a new repository's checks until a person confirms; we lost a night to this once.

## Step 7: the build

For each story, separate AI sessions:

1. write the tests and lock them,
2. build the feature,
3. review the code,
4. test it the way a user would, in a real browser at phone and desktop widths,
5. merge it into the current batch once GitHub's checks pass.

While a role runs, it passes on a short status line when the role starts, about every five minutes while it works, and when it finishes. Type `status` between turns to see the latest. To turn these lines off, add `status.updates=off` to `pod.config` (and `status.interval=<seconds>` changes how often they come).

You'll mostly hear from it when there's something only you can decide, a security or data question, or something to try. Smaller problems go on a bug list (one file per bug in the `stories/` folder); ask "show me the bug list" any time.

**Changing your mind mid-build** is fine. Just say it in plain words, for example "Can the progress page also show how many days are left?" It records the change, updates the plan, and builds it in.

## Step 8: merge each batch (decision 4)

Stories are grouped into batches of four to six. When a batch is done, it runs a full review and a full test of everything, offers a demo, and opens a pull request into your main code. It asks:

> Will you merge the pull request into your main code?

Open the link, look at the checks (all green), and click **Merge** on GitHub. Then open a new session in the folder and type `start pod-works` to carry on.

## Step 9: finished, and going live (decision 5)

After the last batch, it tells you what users can do, how it was checked, what it cost and what's on the bug list, and offers to start the app on your computer so you can try it.

Going live is optional. If you want it, it asks again for anything you said "later" to, prepares a release, and asks:

> Ready to go live? Say release to approve.

Nothing is deployed until you say **release**.

## Pausing, clearing and coming back

The orchestrator keeps a short memory note (`.pod/memory/now.md`) in your folder, so you can stop and come back any time.

- When you give the answer that closes a stop (your approval, your yes to the plan, "build"), its whole reply is **"Saved. Type /clear, then: continue."** Do that. It keeps the AI fresh and cheap; the note brings it straight back to where it was. If you type `continue` without clearing, it goes on too.
- To come back later, open the AI in the folder and type `continue` (or `start pod-works`).
- Long sessions sometimes compress their own history automatically. That's normal; it picks up from the note.

## Asking for more later

After the app is finished, ask for a new feature in plain words, for example "Add a note per book that members can post." It goes through the same steps, smaller: update the description, plan, stories, build, your merge.

## When something goes wrong

| What you see | What to do |
|---|---|
| It says no GitHub checks started | Repository → **Actions** tab → click the green enable button if there is one. Then tell it. |
| It seems to have stopped with no question | Type `continue`. |
| "Autocompact is thrashing" or it's going in circles | Type `/clear`, then `continue`. |
| It asks permission for small steps again and again | Say "Go ahead without asking for each step; bring me only real decisions." |
| A cost or limit warning | It may switch to a fallback model and tell you. You can say stop and resume after your limit resets. |
| It asks something you don't understand | Ask it to explain in plain words, or ask "What do you recommend, and why?" |

## Words you'll see

- **PRD**: the written description of what the app does.
- **Mockup**: a clickable picture of the screens, no real data behind it.
- **Tier**: how big the technical setup is. Simple is usually right.
- **Story (STR-n)**: one small feature a user can see.
- **Bug (BUG-n)**: something that doesn't work as described; rated critical, high, medium or low.
- **Requirement (REQ-n)** and **journey (JRN-n)**: numbered lines in the description that tests point back to.
- **Batch**: a group of four to six stories merged into your main code together.
- **Pull request**: a proposed change on GitHub that you can look at and merge.
- **CI / checks**: the tests GitHub runs on every change.

## Giving feedback

You're testing the kit, not just your app. Please note:

- every time it asked something it should have known, or asked twice,
- anything you didn't understand,
- anything that broke, with the time and what was on screen,
- the cost it showed at each stop.

Open an issue at https://github.com/ajpasco/pod-works/issues. Screenshots help.
