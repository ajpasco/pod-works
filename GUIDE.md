# The pod-works guide

This guide is for people trying pod-works for the first time. It explains what the kit does, what you need, how to start, what happens at each step, and what to do when something goes wrong. No programming knowledge is needed to follow it, though you will type a few commands.

## What pod-works is

pod-works turns an idea for an app into a working, tested app. AI agents (Claude or Codex) do the writing, building, reviewing and testing. You make the decisions.

You are the **founder**. The AI that talks to you is the **orchestrator**. It never writes the app itself; it hands each job to a fresh AI session with one short role (writer, checker, builder, reviewer, tester), reads their reports, and brings you only the decisions that are yours.

Quality checks always stay on:

- Tests are written and locked **before** each feature is built, so a builder can't quietly weaken a test to make it pass.
- A separate reviewer and a separate tester check every feature.
- GitHub runs the checks on every change and refuses to merge anything that fails. Merging into your main code is your decision: the orchestrator and its agents are told never to do it. They use your GitHub login, so this is a rule they follow, not a lock.

## Your five decisions

1. **What the app does and how it looks.** You approve a written description (the PRD) and a mockup of every screen.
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
  - A repository owned by a GitHub **organization** also needs a free Gitleaks licence key, saved as the repository secret `GITLEAKS_LICENSE`, for the secret scan; one under your personal account does not.

**On your computer** (macOS, or Windows with Git for Windows; Linux runs the kit's own tests, but no full app build has run there yet)

- `git` and `bash` (already on macOS and Linux; on Windows, install [Git for Windows](https://git-scm.com/download/win), which brings both)
- Node.js, for the browser checks of the mockup and of a web app (from nodejs.org, or `brew install node` on macOS)
- Python 3 (optional; it adds cost tracking and design guidance). On Windows, install it from python.org or `winget install Python.Python.3.13`; the Microsoft Store placeholder that only opens the Store does not count.
- For a phone app: Android needs a JDK and the Android command-line tools; Story 0 lists the rest and creates the emulator. iOS needs a Mac with Xcode, and hasn't been tried with the kit yet.

WSL on Windows also works: follow the macOS and Linux steps inside it.

One Windows limit: when a role ends, a command it started in a session of its own, as Codex does with each shell command, can keep running, because Git Bash cannot list processes the way the kit needs. `run-role` prints a line saying so. If a stopped role leaves a server or emulator running, close it in Task Manager, or use WSL.

**Get the kit.** Clone it:

```
git clone https://github.com/ajpasco/pod-works.git ~/pod-works
```

On Windows (Command Prompt): `git clone https://github.com/ajpasco/pod-works.git %USERPROFILE%\pod-works`

**Money and time.** The orchestrator shows what the work has cost at every stop, as the equivalent API price. If you use a Claude or ChatGPT subscription, that's what it would cost at API prices, not what you're billed. The total counts the kit's role runs only, not your chat with the orchestrator. In our test runs, planning (description, mockup, technical plan, story list) took 2 to 4 hours and $20 to $90; each feature then took 30 minutes to 2 hours and roughly $10 to $35. A small app is a day of AI time, mostly unattended. Heavy use can reach your subscription's limits; the orchestrator tells you if it switches to a fallback.

## Start a project

Open a terminal and run these three lines. Replace `my-app` with your app's folder name (it becomes the GitHub repository name too). Using Codex? Read the Codex note below before the last line.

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

If you use Codex, open `pod.config` in a text editor before `git add -A`. Change `provider.default=claude` to `provider.default=codex`, and check the model lines near the top match models your account can use. Roles read the committed `pod.config`, so a change made after the commit needs its own commit. Without that change, the first role looks for Claude and stops.

**What the agents can do on your computer.** Checkers and reviewers only read files. The planners (description, mockup, technical plan, stories) edit files in the project. On Claude, these roles run no commands. On Codex they can, but checkers' and reviewers' commands can't change anything, and planners' can change only the project, with no network access. Builders, testers, fixers and release run commands as you: they install packages, start the app, run tests and use your `gh` login.

- On Claude those roles run with permission prompts and Claude's sandbox turned off. They may also have the Claude connectors you've set up (such as email or chat); turn off any you don't want a builder to use.
- On Codex they run with full access, which includes writing outside the project folder.

Treat them like an engineer working on your machine: use a computer and accounts you're comfortable with, and keep other projects' secrets out of reach.

Now open the AI in that folder:

- **Claude:** run `claude`. When it asks **"Do you trust this folder?"**, select **Yes, I trust this folder**, then press Enter. It may open on **No, exit**, with a warning about the kit's start-up hook; pressing Enter there quits. Claude asks before it runs a command; when it asks about `./run-role`, `git` or `gh`, choose the option that stops it asking again for that command, or it will pause at every step.
- **Codex:** run `codex --dangerously-bypass-approvals-and-sandbox`. (A sandboxed Codex can't start the role sessions, and on Linux it ends a long local test run when the command that started it returns.) Choose **Trust and continue**, then **Trust all and continue** when it asks about hooks.

Type:

```
start pod-works
```

The orchestrator welcomes you and asks what you'd like to build, who it's for and what you'd like to call it.

## Step 1: describe your idea

Write a few lines: what the app does, who it's for, the main things a person does in it, and its name if you have one. Plain sentences or a short list both work. For example:

> A habit tracker called Streaky. One person signs in, adds up to five daily habits, ticks them off each day, and sees their current streak.

No name yet? Leave it out: the description lists a suggested name among its assumptions, and you can change it when you approve the description and mockup.

Already written it down? Put the files in the project folder under names of your own, such as `idea.md` (not `docs/spec.md`, which is the technical plan's file), and say where they are in your first message, for example `start pod-works. My spec is in idea.md.` A PDF, Markdown or text file works, and so do mockups, sketches and screenshots. The orchestrator reads every file, tells you in one line that it analyzed them, and asks only what they leave open. It notes any name, stack or host they give as your choice and your screens as the mockups to follow; it doesn't copy the files into the description. The description and the technical plan are written from your files, and their checks flag any point from them that was dropped or changed. If it can't read a file, such as a scan or a link that needs a sign-in, it says so and asks for a PDF or text copy.

The orchestrator then asks a few questions, one at a time: how people sign in, where it runs (website, phone, desktop), what "built to production standards" means for your app, and similar. Short answers are fine. If you don't know, say so and ask for its recommendation.

## Step 2: the look

It shows you four built-in looks side by side on one page, `guides/design/preview.html`, and asks which look to use. **Clarity** is the default: calm and spacious, at home on a phone. It recommends another only when your idea clearly fits it: **Minimal** for internal tools and data-heavy screens, **Steel** for developer and business tools used all day, **Volt** for sport apps and timers. Answer with a name, or "your recommendation".

You can answer instead with your own brand or a look you describe (colours, fonts or an app whose look you like), or ask for a design search: open-source [design guidance](#optional-mockup-design-guidance) for apps like yours and **three directions**, each with a different layout, type and density. Pick one ("B", or "B but with A's colours").

A chosen look's files (`tokens.css`, `components.css`, `tokens.json`) are copied to `docs/design/`, and the mockup and the built app take every colour, font, type size and corner from them. The looks use your device's own fonts: the mockup loads nothing from another site.

Brought mockups or sketches with your spec? They stay in the project and the mockup follows their layout, with no design search. It asks which look to use only if they don't already set colours and fonts.

Have design files of your own (colours, fonts, stylesheets)? Put them in `docs/design/`, commit them and say so when it asks; it then skips the design guidance, and builders get them with the approved mockup.

The mockup shows what you asked for and nothing more. Anything else users might expect, such as editing an item, is listed with the assumptions as a question for you, and is added only if you say yes.

It then draws the full mockup in that look, checks it at phone and desktop widths (phone width only for a phone-only app), and fixes the weakest parts before showing you.

## Step 3: approve the description and mockup (decision 1)

You get the description (`docs/prd.md`), the mockup (`docs/mockup.html`; open it in a browser), screenshots at both widths (phone width only for a phone-only app), and the assumptions it made. If its checks left anything, it lists it, most serious first, and asks **"Which should I fix now?"** Low findings go on the bug list.

Ask for any change in plain words. Ask for another look and its files replace those in `docs/design/`, and every screen is checked again. When you're happy, say so clearly, for example:

> I approve the PRD and the mockup.

Only clear words count as approval. Silence or "looks nice" doesn't.

## Step 4: hosting and the technical plan (decision 2)

Before writing the technical plan, it asks about hosting:

- **"Do you already have a hosting provider for this app?"** If yes, it designs for that host and doesn't push prices on you.
- If no: **"Would you like us to recommend one based on your monthly budget?"** Say a budget, and it recommends a host within it and shows the monthly cost.
- If no again: **"Shall we just build the app and you handle deployment?"** It builds the app to production standards and doesn't deploy it. It doesn't ask about hosting again, and sets up no deploy settings until you name a host.

If there's nothing to host, it skips these. For a phone app it asks: **"Will people install it by hand for now, or from an app store?"**

Then it asks whether you have a tech stack in mind (languages, frameworks, database). Name one, or let it recommend one; a stack you name is used in every tier. It skips any of these questions your idea or written spec already answers, such as a stack that names its language, framework and database.

It then writes the plan, has it checked against current published guidance, and offers three tiers in a table that names each one's architecture: **Simple**, one app (a monolith, layered); **Medium**, a front end and a separate back-end API (layered or feature folders); **Complex**, services split by area of the product, each owning its data (domain-driven). Pick one; the recommendation is usually the simplest that meets your needs. If you pick something else, it tells you once what that adds in time and cost and asks whether to continue with your choice. Each tier gives its build time for two options: **Option A, one by one**, and **Option B, graph**, where stories that need nothing from each other build at the same time. You choose between them after the stories are planned.

It may ask for things only you can give: a domain name, an email sender address, a cloud project name. "Later" is a fine answer; it asks again before going live.

## Step 5: approve the stories and say build (decision 3)

It splits the app into **stories** (STR-1, STR-2, ...), each a small piece a user can see, and shows the order with a time and cost range.

When stories need nothing from each other and touch different files, it shows both orders and asks "Do you want to build one by one, or as a graph?" In a graph, such stories build at the same time, each in its own worktree with its own ports and test database. It recommends one by one: a graph may finish sooner, but it cannot promise that, because stories still merge one at a time and a story that clashes with one merged earlier repeats its checks. If you choose a graph, it asks "How many stories at once?" and recommends two. Each extra story at once spends your usage that much faster; the total is about the same, plus those repeated checks. For a new app of ten or more stories whose features would otherwise edit the same files, the first story after Story 0 is a skeleton: every table, and a hidden stub for each feature, so later stories can build apart. If no two stories can build at once, you see only the usual order.

Then it asks how you'd like to follow the build:

- **Build straight through** (recommended for speed): No planned stops while a batch builds. At the end of each batch it offers a demo of everything in it, and you choose what to fix before you merge.
- **Show me each story**: it shares screenshots after each story merges and keeps going.
- **Pause after each story**: after each story you can try, it shows you how and waits for "go on". Choose this to try each story yourself.

Then it asks where the full test suite should run:

- **On GitHub, for every pull request**: the strongest check. GitHub's runners are free for a public repository; a private one draws on a limited free monthly allowance.
- **On this computer, before each merge**: GitHub runs only the quick checks, and the orchestrator runs the full suite here before it merges each story. Recommended when the tests start a phone emulator and the repository is private, so long emulator runs do not use up your GitHub allowance. A run that goes past `tests.minutes` in `pod.config` (60 minutes by default) is stopped, and the orchestrator asks you before raising that limit.

You can change either answer later. Then it asks **"Data and security stay critical. Want custom bug severity rules?"** Say no to keep the kit's ratings (`guides/defects.md`). Say yes and describe your rules. The orchestrator first commits a category's lowest and highest rating for open bugs as a `severity.` line in `pod.config` (such as `severity.visual=medium-high`, so every open visual bug is at least medium). That commit holds nothing else: once your project is on GitHub it is a kit-only pull request that you merge, and an active batch takes it in a sync. Then it writes anything else in plain words under `## Bug severity` in `rules/project.md`, which stories cannot change. It shows you the open bugs the new limits reject and offers to re-rate them. Before you say build, and before each merge, the open findings it pastes show every changed rule file as its lines before and after. Data and security bugs always stay critical. You can change these rules at any later stop.

Then it asks you to approve the order. If you agree:

> I approve this story order. Build.

## Step 6: GitHub setup

Before the first story, it asks whether the GitHub repository should be private or public, and the question shows the name it proposes: your GitHub account and your folder's name. Answer with another name if you want one. If the name is already taken on GitHub, it says so, shows whether that repository is private or public, and asks whether to use it or pick another name; it pushes nothing to an existing repository on this answer. Private hides your code, but protecting its branches needs a paid GitHub plan (Pro or higher); public is visible to anyone and protection works on every plan. Your answer also lets it create the branches pod-works uses (`main`, `release` and the first batch) and protect them, so nothing merges without passing the checks; it does not ask again. If your project already has a GitHub repository, it names what is missing and asks before changing anything.

It then proves the protection works with a throwaway pull request that must fail. GitHub may email you that its checks failed: that email is this safety test, not a problem. **If it says no checks started**, open your repository on github.com, click the **Actions** tab, and if there's a green button to enable workflows, click it. GitHub sometimes holds a new repository's checks until a person confirms; we lost a night to this once.

## Step 7: the build

For each story, separate AI sessions:

1. write the tests, commit them so GitHub's checks lock them, then build the feature (one session),
2. review the code,
3. test it the way a user would, in a real browser at phone and desktop widths (a phone app: on an Android emulator or the iOS Simulator),
4. merge it into the current batch once GitHub's checks pass.

While a role runs, it passes on a short status line when the role starts, about every five minutes while it works, and when it finishes. Type `status` between turns to see the latest. To turn these lines off, change `status.updates=on` to `status.updates=off` in `pod.config` and commit it, as [Settings](#settings) says (`status.interval=<seconds>` changes how often they come).

You'll mostly hear from it when there's something only you can decide, a security or data question, or something to try. Smaller problems go on a bug list (one file per bug in the `stories/` folder); ask "show me the bug list" any time.

Each problem it finds says when to fix it: **now**, before that story merges; **ask**, once you have answered its question; **release**, before going live; or **later**, on the bug list. A small difference from the mockup, one you would notice only with the two side by side, waits for the release. A problem with how a screen looks comes with a picture of what is wrong, unless it is rated low: then one marked screenshot, or none, is enough. Going live can be refused: while a problem not marked later is still open, it names each one, until it is fixed or you say in your own words that it can go live as it is.

**Changing your mind mid-build** is fine. Just say it in plain words, for example "Can the progress page also show how many days are left?" It records the change, updates the plan, and builds it in.

## Step 8: merge each batch (decision 4)

Stories are grouped into batches of four to six. When a batch is done, it runs a full review and a full test of everything, offers a demo, and opens a pull request into your main code. It asks:

> Will you merge the pull request into your main code?

Open the link, look at the checks (all green), and click **Merge** on GitHub. Then open a new session in the folder and type `start pod-works` to carry on.

## Step 9: finished, and going live (decision 5)

Before the first release, it offers a final check and says how many runs it takes: fresh agents test every requirement and mockup screen in the running app, try to break it, and compare the code with what you approved. One more agent then ranks their critical and high findings in three groups, Must fix, Your call and Can wait, and you confirm that list, adding, removing, moving or reordering, before anything is fixed. You decide on anything built that nobody asked for.

After the last batch, it tells you what users can do, how it was checked, what it cost and what's on the bug list, and offers to start the app on your computer so you can try it.

Going live is optional. If you want it, it asks again for anything you said "later" to, prepares a release, and asks:

> Ready to go live? Say release to approve.

Nothing is deployed until you say **release**.

A phone app with no server has no host: until you choose an app store, you install the signed build on your phone by hand. Its signing keys are among the things only you can give; "later" is fine, and it asks again before release.

## How the branches work

Work moves story → batch → `main` → `release`, each step by pull request. Two branches are permanent; the other two last only while their work is open.

| Branch | What it holds | When it moves on |
|---|---|---|
| `story/STR-<n>` | One story, built in its own worktree: tests first, then code | The orchestrator merges it into the batch once review, QA and GitHub's checks pass |
| `batch/<name>` | Four to six finished stories | You merge it into `main` after its full review, full test and demo |
| `main` | Your approved code | When you say "release", a pull request takes it to `release` |
| `release` | What is live | Your host deploys from it, if you have one |

`main`, `release` and every batch take pull requests only: branch protection refuses direct pushes, force-pushes and deletion, and the git hooks refuse a direct push to `main` or `release`.

Used to GitFlow (`develop`, `release`, `main`)? A batch does the job of `develop`, but each batch is new and short-lived: you review it as one set and merge it, so unfinished work never waits on a long-lived branch. `main` is your approved code and `release` is what is deployed. There is no hotfix branch yet: an urgent fix goes through a story and a batch like any other change.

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
- **Mockup**: a drawing of every screen as one web page, with links to jump between them. There is no real data behind it, and its buttons may not work.
- **Tier**: how big the technical setup is. Simple is usually right.
- **Story (STR-n)**: one small feature a user can see.
- **Story 0 (STR-0)**: the first story. It sets up the checks GitHub runs, the git hooks, the app's README and, once you have a host, its deploy settings.
- **Bug (BUG-n)**: something that doesn't work as described; rated critical, high, medium or low.
- **Requirement (REQ-n)** and **journey (JRN-n)**: numbered lines in the description that tests point back to.
- **Batch**: a group of four to six stories merged into your main code together.
- **Pull request**: a proposed change on GitHub that you can look at and merge.
- **CI / checks**: the tests GitHub runs on every change.

## Settings

Settings are in `pod.config`. Roles and `./run-role --tests` read the committed file, not your working copy, so commit a change before it counts. Once your project is on GitHub, a `pod.config` change is a kit change: like an upgrade, it reaches `main` in a kit-only pull request that you merge, and an active batch takes it in a sync. Ask the orchestrator to prepare it.

### Web access for spec roles

`spec` and `spec-check` have the `web` flag by default in `pod.config`. They use built-in web tools to check current stack conventions and published costs and to verify the sources in the spec. Append `web` after the time limit on a `role.<name>` line, committed as above, to enable these tools for that role. The launcher disables the built-in web tools for entries without the flag. Each role keeps its configured sandbox.

### Optional mockup design guidance

`./design-brief` uses UI UX Pro Max (MIT), pinned to `eceaaca451febd5d6928f7edde90809ad20d7831` in `pod.config`. Give it a quoted, two- to five-word query naming the product type and platform from the PRD. For example, run `./design-brief "volunteer shift scheduling web app"`. The skill runs locally and the kit records the query and recommendations in `docs/design-brief.md`. The founder can override its recommendations. [UI UX Pro Max source](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill)

The first run fetches that commit into `~/.pod-works/ui-ux-pro-max/<commit>`. Later runs reuse the cached checkout offline. Leave `design.skill_dir` empty for that default or set it to an external directory for the pinned checkout. Update by deliberately changing `design.skill_commit` to a reviewed full commit SHA and using a checkout for that pin. The PRD workflow can proceed when the founder skips guidance or Python 3 or the download is unavailable. When the founder asks for a design search, the first mockup shows three directions for the core screen.

### Run costs

Each role report shows `cost_usd` as an API-price equivalent. Subscription billing is separate. Claude supplies its total. Codex estimates its total using standard input, cached input and output rates in `pod.config`. The output rate covers reasoning tokens. The estimate excludes cache-write surcharges. Missing usage or an unavailable price produces an `unknown` cost with a reason.

Run `./cost` from the project or batch root. Pass the paths of any story worktrees with additional reports. The summary adds the amounts as rounded to cents in each report and counts absent fields in older reports as `not recorded`. Claude's input count excludes cache reads and writes. Codex's input count includes cached input. Set `budget.<role>` in `pod.config`, committed as above, to receive a warning when a run's reported cost exceeds the threshold.

### The memory note and the session-start hook

The orchestrator keeps `.pod/memory/now.md` and `.pod/memory/log.md` in the checkout you open. They stay local. When you give the answer that closes a stop, the orchestrator saves it and its whole reply asks you to type `/clear`, then `continue`. A fresh session reads the note and its named flow card.

`init` registers `hooks/session-start` as a SessionStart hook for both agents, in the untracked `.claude/settings.local.json` and `.codex/hooks.json`, when each file is new. If a file already exists, `init` keeps it and prints the hook JSON to add. Claude Code's folder-trust prompt names this file and offers **Yes, I trust this folder**. Claude Code can load the main checkout's settings in a Git worktree. The hook looks in the current worktree and stays silent there when the memory note is absent.

Codex asks twice on the first start. Its folder prompt, **Trust this folder?**, offers **Trust and continue**. Then **Hooks need review** offers **Trust all and continue** or **Continue without trusting (hooks won't run)**; trust it to get the hook. Codex asks the hook question again at every start until you trust it. Once trusted, Codex does not review later edits to `hooks/session-start`, so whoever can change that script changes what runs at each session start. Start Codex from the project root. Without the hook, the orchestrator still re-reads the note and its card at each story and stop, and after a summary.

`init` also writes an untracked `.codex/config.toml`, when it is new, that turns off Codex's question box (`[tools.experimental_request_user_input]` with `enabled = false`). With the box on, the orchestrator can ask you something in a box that waits behind a keypress (`? 1 question ⇧← to answer`) while it keeps working, so a question can sit unseen; with it off, it asks in its reply. Codex reads the file only in a folder you trusted. If the file already exists, `init` keeps it and prints the lines to add.

## What is in the kit

| Path | What it is |
|---|---|
| `AGENTS.md`, `CLAUDE.md` | The process rules every agent reads |
| `roles/*.md` | One short prompt per role |
| `guides/prd.md` | The basics every PRD covers without the founder asking |
| `guides/spec.md` | How the tech spec writes three tiers and the stack rules |
| `guides/architecture.md` | The engineering for the chosen tier: diagram, code structure, production practices |
| `guides/defects.md` | How to rate defects and write bug stories |
| `guides/mobile.md` | How to build, drive, screenshot and test a phone app (Android emulator, iOS Simulator) |
| `guides/github.md` | How the orchestrator sets up a new or existing GitHub repository and proves CI can refuse a merge |
| `guides/founder.md`, `guides/orchestrator-ops.md`, `guides/flows/` | Shared rules for founder messages, orchestrator operations and one card for each flow |
| `guides/test-lock.md`, `guides/report.md` | Locked-test and protected-path rules, and the worker report header format |
| `run-role`, `pod.config` | Runs Claude or Codex with prompts and settings from the trusted batch or an explicit `--base`; appends a mechanical telemetry trail of opened files, verdicts and costs to `.pod/trail.md` after each run; `./run-role --steps [N]` checks that each PRD criterion has a test row, checks the story order and groups it into steps of up to N stories (two unless given) for a graph build |
| `design-brief` | Generates optional design guidance before the first PRD mockup |
| `cost` | Sums recorded API-equivalent costs and token counts by role and story |
| `ci/test-lock.sh` | Enforces the tests-first lock and restricts kit changes to the pull request paths described in `guides/test-lock.md` |
| `ci/severity-check.sh` | Checks bug stories before batch review, against `guides/defects.md` and your `severity.` lines in `pod.config`, and keeps the kit's own text in `rules/project.md` within 150 words |
| `ci/findings.sh` | Counts open bugs by severity, names every critical, high and unrated one with its one-line title, gives each check's newest verdict and, once stories exist, shows each file in `rules/` that differs from `main` as its lines before and after, with no AI, and writes a page with every open bug, the mockup findings and the newest check reports in full. The orchestrator shows its lines before each approval question; `./run-role --findings` runs it |
| `ci/kit-version` | The kit's version, so each project knows which kit it has |
| `templates/pod-lock.yml` | Runs the lock from the base branch on every pull request (`pull_request_target`), so a pull request cannot change the lock that judges it |
| `hooks/` | Plain Git hooks: no secrets or env files, no direct push to `main` or `release`. Also includes the session-start memory hook for Claude Code and Codex. |
| `templates/pod.yml` | Fixed CI workflow that runs the project check scripts |
| `checks/test`, `checks/lint`, `checks/types` | Project-owned scripts filled in by Story 0 |
| `release` | Release pull request, backup before a migration, deploy wait, live check, tag |
| `init` | Copies the kit into a project |
| `*.cmd` | Windows wrappers: run each script from Command Prompt or PowerShell through Git for Windows |

## Giving feedback

You're testing the kit, not just your app. Please note:

- every time it asked something it should have known, or asked twice,
- anything you didn't understand,
- anything that broke, with the time and what was on screen,
- the cost it showed at each stop.

Open an issue at https://github.com/ajpasco/pod-works/issues. Screenshots help.
