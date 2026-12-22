# pod-works

**Run AI agents like a lean engineering team.**

pod-works takes an idea to a working, tested app, built to production standards. AI agents
(Claude or Codex) do the work as a team. You make five decisions.

It is for founders and engineering leaders who want a first version fast. If you have been vibe
coding, you are welcome here too. What pod-works adds is the process around the code: tests written
first, a separate reviewer and tester, and checks that must pass before anything merges.

Version 0.6.6. New here? Start with [the guide](GUIDE.md). It walks through every step in plain
English.

**Status: early.** Every build so far started from an empty folder. New in 0.6.5, on macOS only:
`init --adopt` brings an existing codebase under the kit. It reads your code, writes down what the
app does today for you to confirm, and pins that with tests before anything changes. It has passed
its tests on Claude and on Codex, but no existing app has yet been taken through to a merged first
story. New in 0.6.6, and your choice: graph mode builds stories that need nothing from each other
side by side. Its first full build, a 58-story app, is still running. [Before 1.0](#before-10) lists
what else is still open.

## Locked tests

Each story's tests are written before its code, in a commit marked `Tests: STR-<n>`. That commit
locks those test files. A builder can still change a locked test, but the commit has to say so: a
`Test-change:` line naming the story, and a `Why:` line saying what is wrong with the test. GitHub
runs `ci/test-lock.sh` on every pull request to enforce this. It runs the copy on the branch being
merged into, so a pull request can't change the check that judges it. A separate reviewer then
rules on each test change, and an invalid one is put back. So a builder can't quietly weaken a
test to make it pass.

## Why I built this

I'm a CTO who has led engineering teams of many sizes. Even with a good team, taking a product
from idea to production is slow: the idea, the UI/UX, the requirements, the stories, and then
building them one at a time. With my first product, Kalendaryo, that took months.

When I started running my own AI orchestrator, things moved faster. It works like a VP of
Engineering. It leads a team of agents, it keeps going while I'm in meetings, and it brings me
only the decisions that are mine.

pod-works is that way of working, in a kit you can use.

## Why it's lean

This is my second try. The first version grew very large, and I know why: the agents I built it
with just agreed with me. We kept adding rules and gates, we over-architected it, and it caused
more side effects than benefits.

| | My first kit | pod-works |
|---|---|---|
| Instructions written for the agents | 128,488 words | about 13,200 words |
| What waits on you | seven planning gates, then an approval before every story | five decisions |

The first real app I put through that kit was a mobile workout timer. Planning it took almost two
days and 147 questions to me before any code was written. One story took three and a half hours
to build and more than three more to fix. Close to midnight during that fix I wrote: "Feels like
we have been on this forever." Sixteen stories took 17 days, and the app was never released on
that kit.

So I started over with the opposite idea: lean requirements, short prompts and clear goals. Each
role's instructions fit on about a page; for now we aim for 450 words or fewer, and the tests refuse more than 600. That number is a
judgement from the first kit, not a measurement. It's short enough that an agent holds all of it
in mind, and a firm limit means every new rule has to earn its place by replacing an old one.
That's the habit the first version lost. We'll move the number if testing shows a better one.

The orchestrator also has to do more than agree with you. At every decision it gives its own
recommendation and the reason. If you choose differently, it names the trade-off once and then
does it your way.

**Firm at the stops, free in between.**

pod-works doesn't script your conversation with the agents. It gives each stop a short prompt and
a few rules: what to show you, what to ask, and what to record. Between stops you talk to the
orchestrator as you would to a colleague. Ask questions, change your mind, ask it to step back or
to slow down. The rules hold the decisions and the quality checks steady; everything else stays
flexible.

The lean kit has had its own bad day. In one test build the product manager and its checker went
back and forth eleven times before I stepped in. The fix was one short rule: try again once, a
second time only for something serious, then show the founder what is left.

## How it has gone so far

**A shift sign-up web app, built twice.** One build used Claude and one used Codex, side by side.
The Claude build went from the idea to 17 stories merged into main in about 29 hours. The Codex
build, cut into 19 stories, merged the same evening. To keep the two comparable, I had an agent
stand in for me as the founder and give both builds the same answers from one sheet. The calls on
speed and the merges were mine.

**I changed the rules in the middle of that build.** Each story was taking 40 to 60 minutes, and
I asked why. Among the decisions that came out of it, in my words at the time: "we just use
chromium" and "we only work on critical and high. all else are bugs in the backlog." Both builds
took the change from story 9 on, inside the same batch, without starting over. The Claude build
finished with its critical and high bugs fixed and 20 medium and low ones on a list for me.

**The bug list feeds the next round.** Here is how I mean to work it: I look at each bug's
priority, decide if it's worth fixing, and batch the ones that are into the next round. I have not
run that loop end to end yet. I will try it first when I rebuild the workout timer on pod-works.

No app built with pod-works has gone live yet. That is why this page says "built to production
standards" and stops there.

## Before 1.0

What still needs work, most important first:

- **Existing codebases.** The adopt step is new in 0.6.5 and macOS only. No existing app has been
  taken through it to a merged first story yet.
- **Going live.** No app built with pod-works has gone live yet, so the release step (deploy,
  backup before a migration, live check) has not run against a real host.
- **Working the bug list.** Fixing backlog bugs in a later batch has not run end to end.
- **Phone apps.** One native Android app is being built. iOS has not been tried.
- **Linux.** The kit's own tests pass, but no full app has been built there.
- **Leftover processes.** On macOS, a program a role leaves running in the background, such as a
  dev server, can keep running after the role ends. On Linux the kit stops it with the role, as
  long as the program keeps the mark the kit puts in the role's environment.
  On both, a program the full tests start in a separate session can keep running.
  On Windows, Git Bash cannot list processes the way the kit needs. There, a program a role starts
  in a separate session can keep running after the role ends, and Codex starts every shell command
  that way. `run-role` warns about this when it starts. WSL does not have this limit.
- **Urgent fixes.** There is no hotfix path yet. An urgent fix waits for the next batch.
- **Your own conventions.** Coding conventions you give before the spec are not yet checked to make
  it into the rules the reviewers enforce.
- **A scored full build.** A full idea-to-app build runs before each version, but how it is scored
  is not settled.

## Meet the team

You talk to one agent, the orchestrator. It gives each job to a fresh agent with one short role,
reads the reports, and brings you the decisions.

| On a team | In pod-works | What they do |
|---|---|---|
| You | the founder | Make five decisions, and pick the look |
| VP of Engineering | `roles/orchestrator.md` | Runs the team and reports to you. Never approves or merges for you |
| Product manager | `roles/prd.md`, checked by `roles/prd-check.md` | Writes the requirements (the PRD) from your words and sketches every screen in a mockup. There is no separate designer |
| Architect | `roles/spec.md`, checked by `roles/spec-check.md`, then `roles/stories.md` | Offers three ways to build it (Simple, Medium, Complex), recommends one, and cuts the work into small stories |
| Engineers | `roles/build.md`, `roles/fix.md` | Write the tests first, then the code. Fix bugs |
| QA | `roles/review.md`, `roles/qa.md`, `roles/batch-review.md` | Review every story's code, test it the way a user would, check the screens against the mockup you approved, and read the whole batch before you merge |

Nobody checks their own work. Each role is a plain text file, so you can read the whole team in
about twenty minutes and change any of it. A last role, `roles/release.md`, gets a release ready
if you ask for one.

## Your five decisions

1. **What the app does and how it looks.** You approve the PRD and mockup.
2. **How it is built.** You pick Simple, Medium or Complex.
3. **What gets built, and in what order.** You approve the list of stories and say "build".
4. **When finished work joins your main code.** You merge each batch on GitHub yourself.
5. **Whether it goes live.** Optional. Nothing is released until you say "release".

At each one the orchestrator gives a recommendation and its reason.

## What stays firm

These hold on every story:

- Tests are written before the code and then locked, so a builder can't quietly weaken a test to
  pass it.
- GitHub runs the checks on every change and refuses to merge a failure, once the branches are
  protected; your private-or-public answer sets that up.
- Plain git hooks: no secrets or env files, no direct push to `main` or `release`.
- Work moves story → batch → `main` → `release`, each step by pull request. [The guide](GUIDE.md#how-the-branches-work)
  explains the branches.
- A separate agent reviews every story, and another one tests it.
- The merge into your main code is yours. No agent merges for you.

## Quick start

You need git, the GitHub CLI (`gh`) signed in, and Claude Code or Codex signed in. It runs on
macOS and on Windows with Git for Windows. On Linux the kit's own tests pass, but no full app has
been built there yet.

A team of agents uses far more than one chat: building a small to-do app's first three features used
about $26 of usage at API prices. A higher-tier Claude or ChatGPT plan is recommended; on a $20 plan expect a run to
stop at the usage limit, and continue it yourself once the limit resets (not yet tried on one).

Using Codex? Before the commit line below, change `provider.default=claude`
to `provider.default=codex` in the new `pod.config`; roles read the committed file.

```
git clone https://github.com/ajpasco/pod-works.git ~/pod-works
git init -b main ~/my-app && cd ~/my-app
~/pod-works/init .
git add -A && git commit -m "Add the pod-works kit"
```

Open Claude Code (`claude`) or Codex (`codex --dangerously-bypass-approvals-and-sandbox`: a
sandboxed Codex cannot start the role sessions) in that folder. When Claude Code asks whether you trust
the folder, select **Yes, I trust this folder**, then press Enter; it may open on **No, exit**. Then
type:

```
start pod-works
```

The orchestrator welcomes you and asks what you'd like to build. [The guide](GUIDE.md) has the
Windows steps, the Codex flag and what to do when something goes wrong.

Coming: one line to start a new project, `~/pod-works/init --new ~/my-app`.

## What to expect

In our test runs, planning took 2 to 4 hours and each feature took 30 minutes to 2 hours. A small
app is about a day of AI time, mostly unattended. The orchestrator shows what the work has cost at
every stop.

It is not a one-prompt app generator. Expect a couple of hours of planning with you in the loop
before any code is written, and expect rough edges: pod-works is new.

## Staying up to date

- **What changed.** [CHANGELOG.md](CHANGELOG.md) has plain notes for every version, written for
  founders.
- **Hear about new versions.** On GitHub, choose Watch, then Custom, then Releases. At each batch
  stop the orchestrator also tells you when a newer pod-works is out. It asks GitHub for the kit's
  public list of versions and sends nothing about you or your project.
- **Update a project.** Plan to upgrade between batches. Pull the kit, run
  `~/pod-works/init . --force` on a branch in your project, and open a pull request that holds
  only the kit changes, for you to merge. The command keeps your `pod.config` settings and names
  each new key and each default the kit has changed. The changelog opens with the exact steps.

Coming:

- One command, `~/pod-works/upgrade .`, that shows what changed and prepares the pull request.

## Learn more

- [The guide](GUIDE.md): every step, the settings, and what is in the kit.
- [The changelog](CHANGELOG.md): what changed in each version.
- [The tests](tests/README.md): how the kit is tested, including evals that run real roles.

## Feedback

Questions, bugs and ideas are welcome as
[GitHub issues](https://github.com/ajpasco/pod-works/issues).

## Licence

MIT. See [LICENSE](LICENSE).

The optional design guidance comes from
[UI UX Pro Max](https://github.com/nextlevelbuilder/ui-ux-pro-max-skill) (MIT).
