# Changelog

What changed in each version of pod-works, newest first, in plain words. Versions before 0.6.0
were not published. They are listed because each one came out of a real test build.

## How to update a project

Each project carries its own copy of the kit. Plan to upgrade between batches, on a kit-upgrade
branch from an up-to-date `main`. First read the notes below for each version you pass. On
Windows, run these steps in Git Bash. If you cloned the kit somewhere other than `~/pod-works`,
use that folder instead.

```
git -C ~/pod-works pull
git switch main && git pull && git switch -c kit-upgrade
~/pod-works/init . --force
git diff pod.config
git add -- $(./ci/test-lock.sh --kit-paths)
git commit -m "Upgrade the pod-works kit" -m "Kit-change: upgrade"
```

`init . --force` replaces the kit files and keeps your `pod.config` settings. Your values stay, a
key you commented out stays commented, and new keys arrive with the kit's defaults; `init` names
them. Keys the kit's `pod.config` does not set move to a marked block at the end. Your own comment
lines are dropped, because the kit's comments describe its keys. A default the kit has changed
since does not reach you, so read `init`'s `kept yours:` lines: each shows your value and the kit's
current one. Then check `git diff pod.config` before you commit.

Commit only the kit paths; anything else `init` changed, such as `.gitattributes`, reaches `main`
in its own project pull request. Push the branch and open a pull request into `main` for the
founder to merge. If its `test-lock` check fails with "must contain only kit changes", the new kit
added a kit path that the lock on `main` does not list yet. Put the new lock alone in a pull request
for the founder to merge first, then re-run the upgrade's checks:

```
git switch -c kit-lock main
git checkout kit-upgrade -- ci/test-lock.sh
git commit -m "Teach the lock the new kit paths" -m "Kit-change: list the new kit paths"
```

To sync an active batch afterwards, merge `main` into a branch off the batch, take its kit, agent
configuration and workflows, and open a pull request into the batch.

## 0.6.8 - unreleased

What changed for you:

- **Mechanical founder breadcrumb trail (`.pod/trail.md`).** After every role run, `run-role` reads
  provider telemetry (Claude's stream-json tool events and Codex's session rollout) and appends one
  plain-English entry to `.pod/trail.md` in the launcher checkout showing timestamp, role, story,
  provider/model, verdict, duration, cost, which trusted `.md` prompt/guide files actually reached
  the model, and whether a required file (`AGENTS.md` / `guides/kit-rules.md` or `roles/<role>.md`)
  was missed. Zero words added to role prompts, zero model self-reporting, and best-effort only (a
  missing log writes `Opened: unavailable` without changing any verdict).
- **Role-scoped rules and `run-role` hardening.** `AGENTS.md` now keeps only the universal rules every
  role needs (including keeping all roles out of the founder's personal accounts). Orchestrator-only
  operations live in `guides/orchestrator-ops.md`, locked-test and protected-path rules live in
  `guides/test-lock.md` (read only by `build`, `fix`, `review`, `batch-review`, `release` and
  `orchestrator`), and the worker report header template lives in `guides/report.md` (never read by
  the orchestrator). `roles/review.md` and `roles/batch-review.md` now explicitly check locked-test
  excuses against the app boundary and catch add-only test workarounds; `guides/tests.md` requires
  every test to fail when the checked behavior breaks; `roles/final-qa.md` and
  `roles/final-review.md` forbid reading untracked sibling `.pod/reports/` or `.pod/status/` files;
  `guides/findings.md` tightens tiny mockup routing and chance-before-severity guidance; and
  `run-role` validates the split guides, accepts bulleted/indented `Why:` continuations after
  `test-change:` rulings (rejecting unrelated prose), ignores dormant `story/STR-*` branches with
  no story file during `--steps --ready`, and tolerates trailing prose after a sentence-ending
  period on `Needs` lines of already-merged stories.

## 0.6.7 - 2027-01-01

What changed for you:

- **Every finding says whether the task still works.** The flow is the task a user, or whoever runs
  the app, is doing where the problem shows: `works`, `works, looks different` (the same information
  and the task done, only the look differs from the mockup) or `broken`: the feature or flow doesn't
  work, so the task can't be finished correctly, or someone is harmed though it seems to work. A
  missing, wrong or cut-off part counts only when it stops the task. Letting through what the app
  should stop, such as a payment after the deadline, is broken too. Each bug file now carries its
  finding's `Flow:` line, and `ci/severity-check.sh` holds a `Flow: broken` bug to critical, or high
  with a `Workaround:` line that names a real step, then a separate `tried` or `read`, and never visual
  or test; it refuses any other `Flow:`
  value; a bug with no `Flow:` line keeps the old rule, so bugs rated before this are left alone. A
  broken flow is critical, or high when one ordinary step a user would find alone, such as reloading,
  gets around it; the finding names that step and says whether it was tried or read in the code. A
  guessed step never counts, nor does any once the harm is done or when the user can't tell. A
  noticeable mockup difference stays high and is still reported. While stories are built, nothing
  about mockups changes.
- **How likely a bug is now changes its rating.** A finding's chance is `normal`: someone follows a
  flow the way the requirements and acceptance criteria describe it, and nothing else goes wrong;
  the finding names the requirement or criterion, and with none, it is still normal unless something
  unusual had to happen. It is `occasional` with one piece of bad luck, such as a dropped
  connection, a second open tab or split-second timing, then `rare` or `unknown` as before;
  `everyday` and `coincidence` are gone. A bug that would be critical or high is medium when its
  chance is occasional, rare or unknown, and one already medium or low keeps its rating. Data and
  security bugs, such as a wrong charge, a wrong winner, data lost or someone seeing what isn't
  theirs, stay critical, and a failing release, host or CI check stays at least high, whatever the
  chance. A broken decision of yours that also breaks a flow stays critical when its chance is
  normal. Bug files now copy the finding's `Chance:` line, and `ci/severity-check.sh` accepts medium
  for a bug marked occasional, rare or unknown; one with no `Chance:` line keeps the old rule, so
  bugs rated before this are left alone.
- **What guardrails stop is not a bug.** A finding that can't happen in the app because a guardrail,
  such as a limit or a check, stops it is not reported. A guardrail counts only when it was seen or
  read in the code, never assumed.
- **The final review, the final audit and the survey run on Opus 5.5 at extra-high effort with
  Claude**, in place of Fable at high. Codex keeps Astra for all three. The survey's check already ran
  on Opus 5.5, so the survey and its check are now the same model, in separate sessions. Upgrading:
  `init --force` keeps your own `role.final-review`, `role.survey` and `role.final-pm-audit` lines and
  names each in a `kept yours:` line; set them to the kit's values shown there to take the change.
- **A serious bug needs your yes to go live, whenever it was meant to be fixed.** `./release` now
  holds every open critical or high bug, `When: later` included, until your words let it through.
  Quotes holding only spaces don't count, and a bug rated up to critical or high loses its old
  `Founder's words:` line, so it needs your yes again.
  Upgrading: check each open critical or high bug that already has a `Founder's words:` line, and
  delete the line if the words were given for a lower rating.
- **The final check ends with one ranked list you confirm.** Once every run is in, the other
  provider's too, a new read-only role, `final-pm-audit`, combines the findings of one problem and
  ranks every critical and high one, worst first, in three groups: Must fix (a broken flow, harm
  included, or a deploy or check that fails or passes what it should refuse), Your call (a UI issue, a
  small PRD miss or a broken decision of yours while the flow works, one item per shared cause: fix
  it, leave it, or keep the app's version and update the mockup or PRD) and Can wait (filed; it still
  holds the release). In each group, critical comes first, then high, problems with a normal chance
  first in each.
  A broken decision of yours that also breaks a flow or harms someone is Must fix, and critical even
  with a simple way around.
  It reads every report for the commit, a failed one too; where a check ran twice, the newer one
  decides only what was checked. A medium or low failure traced in the code is offered to you even
  when it happens rarely. After the last fixes, the recheck's new findings are sorted the same way,
  then confirmed and filed like the first list.
  It never rates: each tester's rating stays, where they differ you see both, and a rating that breaks
  the guide is pointed out with its rule. A bug you already let through is marked when it is the same
  problem and rated no higher now. The list comes first, one line per item, with the reasons below. A
  finding rated medium or low whose report shows it doing harm or breaking a flow is listed apart for
  you to add; the other medium and low findings are counted, not listed, with how many of them hold
  the release. You add, remove, move or reorder; what you confirm is fixed: the Must fix items not
  marked let through and any other item you pick. After you confirm, every finding not fixed is filed
  as a bug, a critical or high one marked `later` as `release`; each critical or high one still needs
  your own yes, by name, before it goes live, and the others are settled as before. It runs on
  Opus 5.5 at xhigh with Claude, and on Astra at high with Codex.
- **The last fixes repeat until the app works.** After the final check's fixes merge, each check
  that had something fixed runs again, `break-1` and `final-review` too, and its new findings are
  sorted, confirmed and filed like the first list. The fixes and the recheck now repeat until no
  confirmed critical or high bug is open without your own words letting it through, and every
  criterion, Must-have and screen on the check's list is met or left by your own words. After two
  repeats the orchestrator stops and asks you. Each repeat is logged in `.pod/memory/log.md`.
- **Calibrated severity, review and guardrail prompts across models and efforts.** Plain wording in
  `guides/defects.md`, `guides/findings.md`, `guides/scorecard.md`, `roles/final-review.md` and
  `roles/final-pm-audit.md` keeps `Category: security` intact while preventing false-positive
  access-check refusals and aligning ratings across Claude and Codex: visual polish (minor spacing,
  font weight or 2px shifts) stays `medium`, CSS layout bugs stay under `visual` (capped at `high`),
  occasional edge inputs and easily re-entered form overwrites stay `medium`, wrong landing screens
  and silently stale live views count as `broken`, and `final-pm-audit` adds a recommended-upgrade
  group for underrated flow-breakers while tightening `You may want to add`. `guides/findings.md`
  puts the Severity-first rule at the top of question 6 so `medium`/`low` findings and minor test
  style nits are never `now`, defines the three cases that count as "can't happen", and respects
  `pod.config` `severity.<category>` overrides and founder-rated duplicate bugs. `roles/prd-check.md`
  rechecks only prior findings and new regressions on round 2+, `guides/flows/process-change.md`
  targets 90–115 words (never over 150), `roles/orchestrator.md` forbids touching personal accounts
  or minting tokens without explicit founder yes, and `roles/build.md` and `roles/fix.md` require
  checking `git diff` line by line when writing `Why:` on locked-test commits.
- **Every finding is judged by one guide, and says when to fix it.** Review, batch review and QA
  now answer seven questions from `guides/findings.md` for each finding: what it breaks, how likely it
  is, the proof, whether the flow still works, whether you can live with it, when to fix it, and
  whether it could be wrong. Each ends with a `When:` line. `now` sends the story back; `release` is filed as a bug and holds the
  release; `ask` waits for your answer, and the story doesn't merge until you give it; `later` goes on
  the bug list. A finding where someone could see or change what isn't theirs, or where a saved
  record or a payment could end up lost or wrong, is never `later`, and a test that will fail on a
  fixed date, or has failed by chance more than once, is `now`. This replaces the 70% rule and the `Likely:`
  percentages below. Every report also ends with a `Conflicts:` line, and a role given an
  instruction that breaks a kit rule follows the rule. When you ask for something a rule forbids, the
  orchestrator explains the change in under 150 plain words and waits for your own yes, never another
  AI's (`guides/flows/process-change.md`). The spec check flags every decision from your files that
  the spec changed, weakened or left out, even one it gives a reason for, and the tier stop asks you
  which to keep. Stories copy the PRD's and the mockup's words exactly. Before writing code, the fix
  role says why the fix is worth building and what it could make worse, and stops when that is worse
  than the bug. In the role evals on Claude and Codex the reports got clearer, but the new wording
  was not shown to catch more bugs. Six new role evals and one new stops eval point case,
  `process-change-ask`, cover it; the fix and QA wording is not tested yet.
- **Medium and low bugs never send work back; you pick which to fix at the end.** A finding rated
  medium or low is never `now`: it is filed as `release` or `later`, and no role raises a rating to
  get something fixed. Once the last batch has merged, the orchestrator shows you every open medium
  and low bug as one plain list and fixes only the ones you choose, in one last batch
  (`guides/findings.md`, `guides/flows/complete.md`). A bug you leave goes live with the app: your
  answer is written into its file as `Founder's words:`, so it no longer holds the release. A bug
  where someone could see or change what isn't theirs, or a saved record or payment could go wrong,
  is marked on that list and still holds the release until you answer for it by its ID. Each marked
  bug gets `When: release` on `main`, so it holds the release too.
- **A final check before the first release.** Once those bugs are fixed, the orchestrator offers fresh
  agents that test every requirement and mockup screen in the running app, try to break it, and
  compare the code with what you approved, and says how many runs that takes; you decide on anything
  built that nobody asked for (`guides/flows/final-check.md`). It has not yet run on a real app.
- **Questions you put off come back.** At each batch stop the orchestrator brings back every review or
  QA question you answered "later" since the last batch, with your own words from the log: fix it
  now, put it on the bug list for the release, or drop it (`guides/flows/batch-stop.md`).
- **A bug fix is checked for the same mistake elsewhere.** The reviewer searches the whole app for
  the cause the fix report names, says what it searched for, and reports each place that still has
  it as a finding to fix now, whatever its rating, because the fix isn't finished. It is the one
  exception to the rule that medium and low bugs wait on the list (`roles/review.md`,
  `guides/findings.md`).
- **A report that checks work has no word limit.** Review, batch review, QA and each `-check` role
  give every finding in their report, those already fixed and the others, however long that makes
  it. In review, batch review and QA, each has its `When:` line. Build, fix, prd, spec, stories and
  release keep their 200 words (`AGENTS.md`).
- **A story tests only the bugs this build fixes, and your decisions count as what a bug breaks.**
  The stories role gives a test row to each `## Acceptance` bullet of a bug this build fixes, not of
  every open bug (`roles/stories.md`). A finding can show what it breaks by quoting a decision of
  yours, as well as a PRD line, a story or a mockup section (`guides/findings.md`).
- **A yes covers only what was asked.** The orchestrator takes your yes as covering only what its
  question asked, never something added afterwards or mentioned beside it (`guides/founder.md`).
- **The cost shown counts role runs only.** At every stop the orchestrator says the `./cost` total
  counts the kit's role runs, not your chat with it (`guides/founder.md`, `GUIDE.md`).
- **Each check in `./run-role --findings` shows its report's date.** The "Newest checks" line gives
  the date of each report it read, as in `spec check passed (report of 2026-11-30)`, so a check run
  long ago looks old (`ci/findings.sh`).
- **New and changed tests are written not to fail by chance.** Build and fix follow a new
  `guides/tests.md`: wait for the exact thing checked next, never for seconds or a quiet network;
  to prove something didn't happen, wait for a sign the work is done, or pause and say why when
  there is none; set the end time or the test's clock for a deadline; make the test's own data and
  undo it; no random values, unpromised order or real outside services; never add a rerun, skip or
  longer time limit to hide a failure; and run each new or changed browser test 20 times in a row,
  with the count in the report. The locked-test rule is unchanged. Review sends back
  a test the change adds or edits that breaks the guide, at any rating. Older tests are left alone
  unless a story or fix changes them (`roles/build.md`, `roles/fix.md`, `roles/review.md`,
  `guides/findings.md`).
- **Breaking a decision you made is at least high.** When the app breaks something you decided
  about it, in your own words or as an option you picked in the PRD or the spec, such as where data
  is kept, a limit, a price or a tool, reviewers report it even if no user would notice, and it is
  rated at least high. Approving a whole document doesn't make every line in it such a decision,
  and a newer decision replaces an older one (`guides/findings.md`, `guides/defects.md`).
- **Your own coding rules file is kept word for word.** If you give your own rules file for a
  stack, the spec saves it exactly as you wrote it and changes a line only after your yes to that
  line. Where the app needs something one of your rules doesn't allow, your file stays as it is and
  `docs/spec.md` lists it under `## Exceptions to the founder's rules`: your rule quoted, then what
  the app does instead and why. The spec check confirms your file is unchanged and each exception is
  listed, and the tier stop asks you about each exception on its own (`guides/spec.md`,
  `roles/spec-check.md`, `guides/flows/tier-stop.md`). Your file is judged by that check alone, and
  an exception you approved and that is listed in the spec wins over the rule when work is reviewed
  (`AGENTS.md`).
- **Only what someone would feel in the live app is a bug.** A problem that stays inside a design
  drawing, sample data, a document, a comment, helper code, coding style, a small test gap or a tool
  only the team uses is one line under `## Notes` in the review, batch review or QA report, not a bug.
  A wrong setting or deployment instruction is a bug when following it could fail a release, stop the
  app or its payments, or keep users waiting. A test that fails by chance or can never fail, or a
  missing or weak one that could hide a critical or high bug, is still filed, as `later`.
- **A new requirement is in the PRD before any story uses it.** Mid-batch, a new or changed
  requirement becomes a numbered criterion in `docs/prd.md` before a story uses it; a feature file
  the PRD links may hold its detail, and the stories role reads it. A story's notes never change or
  override the PRD, a kit rule or a severity. Any app may keep feature files, and the PRD check
  confirms that everything you asked for since its last check is in the PRD, as a criterion, or in
  the mockup, if it is about how the app looks.
- **A tiny mockup difference waits for the release.** A difference from the mockup that none of the defect
  guide's seven visual points covers, and that covers or misstates nothing you need, is low and no
  longer sends the story back. It is filed for the release; before going live,
  one story fixes them all, unless you keep the app's version of one, and then the mockup is
  updated. Any other difference you would notice without the two side by side, such as a different
  order, weight or colour, or text 2 pixels or more larger or smaller, is high and is fixed now.
  When in doubt, it isn't tiny.
- **A visual bug shows what is wrong in a picture.** For a medium or high visual bug, QA makes one
  picture: the app beside the mockup with each difference marked and numbered, or the mockup alone
  when the mockup itself is wrong, with made-up data only; for a low one, one marked screenshot
  where it can, or none. The bug is filed at once and its picture committed beside it as
  `stories/BUG-<n>.png`. A screenshot from you counts if it shows only made-up data; otherwise the
  next QA run makes it, the batch's at the latest. Before the batch pull request opens,
  `./ci/severity-check.sh` refuses an open medium or high visual bug with no picture, and any
  picture that isn't a `.png` file tracked in the repository. Fixed bugs, and bugs filed before this
  version, are left alone.
- **A harmful bug stops the release until it is fixed or you let it through.** `./release prepare`
  and `./release merge` read the bugs as they are on `main`, never from a copy on this computer, and
  refuse, naming each, while an open bug is marked anything but `later`, a data or security bug is
  marked `later`, or an older bug with no `When:` line is critical or high. A `When:` value that
  isn't one of the four is named as such, and a `stories` folder that is a link, or gone after a
  release had bugs, holds too, as does a bug list git cannot read. The only way past is your own
  words in the bug's file, as `Founder's words: "<your exact words>" (YYYY-MM-DD)`, never an agent's
  yes, reaching `main` in a pull request you merge. Each bug your words let through is named, and
  quoted back to you before every release. Batch review asks you about any bug file that loses its
  `When:` line, changes it to `later`, gains your words or is marked fixed with nothing in the batch
  fixing it, and about a new bug filed with no `When:` line. At each batch stop you see every open
  bug not marked `later` and choose which to fix, and answer every question batch review and QA
  asked, before you merge.
- **A locked test is never edited to add checks.** Write a new test instead. A whole new test in a
  locked file, with no line removed or changed and nothing added inside an existing test, still needs
  `Test-change:`, but with just the `Why:` line. It may go inside an existing group and bring its own
  helpers; changing a helper other tests use is a test change. The review now checks that every added
  line is in a whole new test or a new helper it brings.
- **A warning from Bash after the report path no longer fails a detached role.** On macOS, Bash can
  print `child setpgid (...): Operation not permitted` after a run's last line. `./run-role --detach`
  took the last line of a role that ended before the launch saw it start as its report path, so the
  warning could make a finished role look like a failed launch. Now the report path may be followed
  only by that warning. It must be named as that role and story's report,
  `.pod/reports/<story>-<role>-<UTC time>.md`, and the report must exist and not be a link. The same
  warning failed the kit's own tests twice; they now allow that warning, and nothing else, after a
  report path.
- **A review's test-change rulings no longer depend on their order.** When a review ruled on the same
  commit more than once, `run-role` kept the last ruling, so "invalid" then "valid" passed. In a test
  build on 2026-12-23 one commit carried two test changes, one ruled valid and one invalid, and the
  review came out right only because the invalid line came last. Now any "invalid" ruling on a commit
  wins, and every ruling on it needs its reason. The review's diff marks a commit with two
  `Test-change:` lines and asks for a ruling on each; one ruling is still enough to pass. `AGENTS.md`
  now says a change to a locked test gets its own commit, with no app code in it. A new test also
  covers the "cannot list kit paths" fix below, with a git that pauses partway through sending the
  lock script.
- **A review no longer fails at random with "cannot list kit paths".** When a review checked a kit
  change, `run-role` piped the lock script from git straight into `bash`. The script answers from its
  first lines and exits, so git could still be sending the rest and fail with a broken pipe; a pull
  request run failed this way on 2026-12-24 while the same commit passed on push. `run-role` now reads
  the whole script first, then runs it.
- **A kit change can reach main before Story 0.** The test, lint and types checks run the starter
  scripts `init` puts in `checks/`, which fail until Story 0 fills them in, and GitHub requires all
  three on main with no bypass. So a pull request that changed only kit files, such as removing one
  line from `pod.config`, could not merge until the first batch did; it happened in both auction test
  builds (2026-12-20 and 2026-12-23). Now, while `checks/<name>` is still that starter, a pull request
  that changes kit files only passes it with "placeholder: Story 0 fills this in". Every other pull
  request, and every check Story 0 has filled in, runs as before. Upgrading copies the new
  `ci/project-check.sh` and workflow.
- **Reports no longer carry your computer's paths.** Role reports are committed with the project,
  and models often copy the absolute paths they were given, home folder and all, into them;
  one auction test build had them in 41 reports on its public main. Before any report is saved,
  a role's, a `--tests` run's with its traceback, or the render check's line, `run-role` now
  writes the project's own paths relative to it, and any other path in your home folder starting
  with `~`. Reports already committed are unchanged.
- **Every PRD criterion gets its own test row before building.** Each row of a story's test table
  now starts with the criterion it proves, such as `REQ-11 AC2: an admin bids`, or with `Baseline:`
  in Story 0. At the stories stop, `./run-role --steps` refuses the plan, naming each criterion,
  while one that is new or changed since the stories already merged into `main` has no row in a
  story still to build. A row counts only with a case, a kind (works, fails properly or edge) and
  an expected result, so a bare `| REQ-11 AC3` no longer clears a criterion. The check only links
  ids: a complete row about something else still passes it, so the stories role and the review now
  give each distinct outcome of a criterion, and each `## Acceptance` bullet of an open bug, its own
  row. On a first build that is every criterion; one marked `As built:` needs
  none. A changed criterion whose story is already built needs a new story. Once stories are
  merged, an unchanged criterion passes with a row in any story; without one, it is refused when no
  built story lists its requirement, and otherwise listed by name without blocking. In the auction
  test build, twelve stories listed REQ-11, but none named its AC2, "No admin can create, change or
  delete a bid", so no test checked it and admins could bid through 42 stories. Stories already
  built keep their tables; a project that upgrades mid-build gives its stories still to build the
  rows the check asks for first. A requirement starts only at a heading, or a line that starts with
  it as a title, never at a sentence that mentions it: the auction's "REQ-5 AC1 already requires
  this." hid REQ-21's five criteria. A sub-heading such as `#### Acceptance criteria` keeps its
  requirement, criteria in a table are read, and a requirement whose criteria the check cannot read
  is refused by name.
- **A public repository no longer blocks the test lock.** GitHub refuses the trigger the test lock
  runs on (`pull_request_target`) in new public repositories, so the lock never started and the
  protection proof's pull request sat blocked with no checks. The GitHub setup now says so before
  you choose public, then creates a repository Actions policy that allows that trigger for the lock
  alone, with the exact command in `guides/github.md`. The proof now counts only the lock's own
  refusal on its pull request plus GitHub blocking the merge; another failing check proves nothing,
  and the pull request stays open until both are shown. A lock that never ran is diagnosed first:
  a run that ended `startup_failure` sends the orchestrator to read each of the repository's policies
  in full, by its id, since the list shows only names, compare what it covers with the guide and fix
  it, then close and reopen the pull request; no run at all, with the policy right, means asking you
  to switch Actions off and on. In the auction test builds this blocked a batch
  on 2026-12-20 and cost about 50 minutes on 2026-12-23. A public project already set up: ask the
  orchestrator to add the policy as the guide says.
- **The design check opens every screenshot, and the kit counts them.** In the auction test's second
  run the design check on Codex opened 40 of the 380 screenshots, plus 32 contact sheets, and still
  reported on all 190 sections; the next PRD revision then fixed five design sections and none of
  the six open PRD-check findings. Now the kit counts what reached the model from the provider's own
  record: a Read in Claude's stream that a tool result answered without error, and an image Codex's
  session file shows was handed to the model, each such image counting for one screenshot. A
  recorded view is not enough, as Codex records one even when the image never reaches the model;
  contact sheets and images of screenshots the run was not given never count. The first run is
  given every screenshot; one that misses some is `incomplete`, names them, and keeps the credit for
  those it opened. Every later run on the same screenshots gets at most 40 of those left, after a
  run stopped at its time limit too. The check stops after three runs on the same screenshots, or
  sooner when a run opens none or the kit cannot read its record, and you are shown how many were
  opened, what the runs cost and what is left, never "passed". A run you approve after a stop,
  recorded under `## Founder's words`, on another provider or the same one, goes ahead and counts
  as one more, so the check stops again after it. The model may fetch several screenshots in one
  tool call but judges each one separately. Each screenshot is counted by its content, so one
  redrawn at the same path is checked again. The findings summary counts per screenshot: "design
  check incomplete, opened 40 of 380 screenshots", or problems still open from any batch, so a
  passing last batch no longer hides an earlier one's findings; a finding marked "Sure" or with its
  path in backticks counts, and a `changes` report with no finding the kit can read is shown to you,
  never passed. The PRD revision is told of the
  latest PRD check's problems, and of design findings only once every screenshot was opened, and
  only those on screenshots the kit saw opened. The kit counts opening; whether the model judged
  what it opened is the report's to show. Reports from
  before this version do not count, so the next design check starts again from every screenshot.
- **Bugs are rated by harm, not by category.** Only four kinds of bug are critical: someone reads or
  changes data they are not entitled to, a secret or credential leaks, saved data is lost or corrupted,
  or the app wrongly does, or fails to do, something with significant harm that cannot reasonably be
  reversed, such as an unauthorized charge. A screen that lags for a moment, the last person's page left
  showing on the same device or a rollback edge case is rated by what it does to a person, so it still
  gets fixed but no longer blocks every round. A test that has failed CI by chance more than once is a
  high deploy bug. In the auction test build, 29 of 33 critical review findings were cases like these,
  and one bug took 13 runs. A project already building re-rates its open bugs after taking this, as
  `guides/defects.md` says.
- **A first review lists everything it sees.** The reviewer now reports every finding on its first
  pass, with the other failure cases of the same behaviour, so the builder fixes them in one round. In
  the auction test build, Codex reviews found one or two new edge cases per round, and three stories
  took 11 to 18 reviews each.
- **Reviews check the code against the technical spec.** `review` and `batch-review` now get the
  approved `docs/spec.md` from the same protected copy as the PRD and mockup, and check that the change
  follows the chosen tier's decisions where it touches them; breaking one counts as harm. Before, they were given the PRD, mockup and rules only. In the auction
  test build, an outside review found that no review had been given the spec. Its spec runs to about
  10,800 words, so each review there reads up to about 18,000 more tokens.
- **One test row per outcome.** The story template now asks for every kind of test case, one row per
  outcome, where it said "a row of each kind". Codex read that as exactly three rows: 43 of 46 stories
  in the auction test build had three, often with several cases packed into one, against Claude's
  median of eight. Stories already written keep their matrix.
- **Builders and fixers check their own work first.** Before handing back `done`, the builder checks
  the result against each `## What` line, and the build and fix roles now run the test lock
  (`ci/test-lock.sh`, with the base `run-role` gives them) and lint themselves, so a refused commit
  line is caught before review and QA. A builder sent back by review or QA fixes every related case of
  its story, such as other widths, inputs or screens, not only the one named, and fixes blocking
  differences between its screenshots and the mockup. In the auction test build, four extra rounds
  came from a commit line the lock refused or a skipped lint, and one error message took three rounds,
  fixed one screen width at a time. Role files now aim for 450 words: the tests warn past 450 and
  refuse past 600, where 400 was a hard limit.
- **A fix removes the cause on every path it reaches.** Before writing code, the fixer finds the
  design decision or line behind the bug and traces every path that shares it, writes enough tests to
  cover each way the bug occurs, and fixes them all together. Where the design cannot be fixed
  reliably, it stops with `blocked` and recommends the smallest design change. Before, it fixed the
  one case named and only listed the others. In the auction test build, one leak took four Claude
  rounds and another bug four Codex reviews, each round finding a new path to the same cause. The
  Codex build ran this wording first, without the `blocked` stop.
- **Each review finding says how likely it is.** The reviewer now gives each finding's reason as
  what triggers it, the evidence and the harm, and a `Likely:` line with how likely it is in percent,
  so the 70% rule in `AGENTS.md` decides its label. In the auction test build, Codex reviews stated
  no likelihood for any finding.
- **Graph stories wait for CI side by side.** Each story's pull request now opens as soon as its QA
  passes, so several stories' checks run at once, and each merges when its own checks pass. The batch
  is merged into a story only when its pull request conflicts; batch QA and the batch pull request
  test the stories together. In the auction test build, story pull requests waited one after another
  for a 33-minute test job, over two hours for a batch of four. Just before each merge,
  `ci/test-lock.sh --merge` checks the merge commit GitHub would make, so two stories that changed one
  test in different places sync first instead of leaving the batch unable to pass; a sync that needs a
  `Test-change:` line runs the story's review and QA again. Flow cards now aim for 330 words: the tests
  warn past 330 and refuse past 450.
- **A story stuck after two rounds comes with numbered options.** The orchestrator now lists the
  options that apply, each with its rough cost and time: another round, the strongest setting or
  model, a split story or a revised requirement. That setting or model then builds every later story
  too, until you switch it back, and you merge that change. It still recommends one. Before, it
  recommended one path in a single question. In the auction test build, one error message failed its
  layout check three rounds running before anyone saw the choices. It lists the options again at
  every later stop for that story: Codex listed them after round two, then offered one path after
  rounds three and four.
- **Codex runs every role on GPT-6.3 Astra.** The spec, at high effort as Fable does, its
  architecture check, the batch review and the survey, at extra high, and the final review and
  audit, at high, run on the top tier, which is never lowered. The 11 roles that ran on GPT-6.2 Sol,
  the PRD, PRD check, design check, stories, build, review, QA, fix, release, final QA and survey
  check, run on Astra as the strong tier, at medium effort except the design check, which stays at
  extra high, so the usage fallback can still lower them to Terra, except the reviews and final QA.
  The survey check ran at extra high on Sol, so its effort is lower now. Claude projects are
  unchanged. Upgrading a Codex project: `init --force` keeps your `tier.codex.*` and `role.codex.*`
  lines and names each in a `kept yours:` line; set them to the kit's values shown there, or delete
  them first and `init` adds the kit's.

## 0.6.6 - 2026-12-21

What changed for you:

- **Stories can build at the same time, if you choose: graph mode.** When some stories need nothing
  from each other and touch different files, the stories stop shows both orders and asks "Do you
  want to build one by one, or as a graph?" It recommends one by one and promises no saving. If you
  choose a graph, it asks "How many stories at once?" and recommends two: each extra story at once
  spends your usage that much faster, and the total is about the same, plus the checks each story
  repeats after another merges. In a graph step every story builds, is reviewed and is tested in its
  own worktree with its own ports and test database. They still merge one at a time, and each later
  story is tested again on top of the ones merged before it. Planning, batch
  review, batch QA, demos and releases stay one at a time. When no two stories can build at once,
  you see only the usual order.
- **Every technical plan shows both options.** Each tier gives its build time as Option A, one by
  one, and Option B, graph, so you know a graph is possible before the stories are planned.
- **Codex picks a model for each role.** With Codex, the PRD, spec, review, batch review, release
  and survey run on GPT-6.3 Astra; the checks, stories, build, QA and fix on GPT-6.2 Sol; the design
  check on GPT-6.1 Terra, which reads the screenshots. Most run at high effort, and the spec, spec
  check, batch review, survey and survey check at extra high. Claude projects are unchanged.
  Upgrading a Codex project: `init --force` adds the new `role.codex.*` lines, but keeps your
  `tier.codex.top` and any `effort.codex.strong`; set `tier.codex.top=gpt-6.3-astra` yourself.
- **Fixes from the auction test build.** A server that a build, QA or fix role starts no longer runs
  on after the role ends, on macOS too: the role is asked to stop what it started, by process ID,
  before it answers, and run-role ends any command it saw running under the role. The PRD guide gains
  a privacy basic: nothing others can see, alone or put together, may give away what the privacy list
  hides, or whose it is. In a graph build, a story starts as soon as every story it needs has merged
  and fewer than your number are building, without waiting for the rest of its step, and stories merge
  in the order they finish; `./run-role --steps <N> --ready` lists the ones that may start. After a
  merge that needed no repair, the next story reruns only its tests and CI. A story now needs only the
  stories whose code it calls or whose tables it reads.
- **A skeleton story, only when needed.** For a new app of ten or more stories whose features would
  otherwise edit the same files, the first story after Story 0 lays down every table and a hidden
  stub for each feature, so later stories can build apart. An adopted app gets none.

For kit maintainers: an optional `role.<provider>.<role>=<tier> <effort>` line replaces that role's
tier and effort when that provider runs it, ahead of `effort.<provider>.<tier>`, which the kit no
longer sets for Codex. `pod.config` prices GPT-6.3 Astra and GPT-6.1 Terra at today's short-context
rates.

For kit maintainers: the stories role no longer groups. Each story's `## Notes` carry one `Needs
STR-<a> and STR-<b>.` or `Needs none.` line, and its `Files:` line lists every expected path, shared
ones included. `./run-role --steps [N]` (bash and awk only, no model; N is 2 unless given, and 1
prints only the order) checks the order and works out the steps: Story 0 alone, then up to N stories
whose needs are all in earlier steps, the one most stories still wait on first, then the lowest
number. A story whose paths may name another's file (compared without `./` or case), or whose ports
would meet, waits for a later step. It refuses empty or linked story files, missing or later needs,
cycles, and a story without one `Files:` list of plain paths inside the project. `./run-role --detach
<role> STR-<n>` starts a role in the background for the `graph-step` card and returns once it is
registered. Every role and `--tests` run for an ID ending in a number gets `POD_PORT` (the first of
ten ports) and `POD_DATABASE`. The memory note records `Plan: one by one` or `Plan: graph, <N> at
once`; the steps are worked out again before each one.

## 0.6.5 - 2026-12-18

What changed for you:

- **You can adopt an app you already have. New, and macOS only.** In a folder that holds code,
  `init` now asks to adopt it (or run `~/pod-works/init . --adopt`). It needs a terminal and a
  GitHub `origin`. It installs into a new folder beside yours, on branch `batch/adopt`; your
  checkout stays as it is, and `init` prints how to remove it. It has passed its tests on Claude and
  Codex, but no existing app has yet been taken through to a merged first story.
- **First it only learns your app.** It reads the code and writes what works today: a PRD, a
  technical spec and a page per feature in `docs/features/`, naming who uses it and which features
  share its code or data, each claim citing its lines of code. A second agent opens the code behind
  every claim about the main journey, sign-in, access, payment and migrations, and at least 20
  others. Then it asks "Does this describe your app as it is today?" and files nothing before your
  yes. Only adopted apps get feature pages, and no story updates them yet.
- **Then it adds a safety net and changes no product code.** After your yes it asks whether CI
  results for that exact commit, if any, set the baseline, whether to use your tests or build ours,
  and about bug severity rules. It files what looked broken as bugs and writes Story 0: tests that
  pin today's behaviour. Before the first push you see the plan, the bugs and any clash between your
  team's rules and the kit's. "Say adopt" starts it. The merge is yours.
- **Your team's rules, hooks, release branch and private files stay yours.** Rule files are read
  where they are, never copied. Your pre-commit and pre-push hooks run before the kit's only if you
  say yes. With your release branch saved as `branch.release=<name>` in `pod.config`, the local push
  hook refuses every push to it, even one that creates it; keep your GitHub protection.
  `init --adopt` lists files that look private, and you can add more. Roles that read and plan never
  open them, and no pull request may change one. Build, QA and fix roles still can.
- **One secret scan, and it never shows the secret.** The same patterns run at every commit, on
  every pull request beside Gitleaks, and over your files and all Git history before adoption. It
  names the file and line; an unfinished scan fails. A possible secret anywhere in history stops
  adoption, with no skip yet.
- **You can set your own bug severity rules.** The stories stop asks "Data and security stay
  critical. Want custom bug severity rules?" On yes, a category's lowest and highest rating becomes
  a `pod.config` line such as `severity.visual=medium-high`, and other rules go in plain words under
  `## Bug severity` in `rules/project.md`, which stories cannot change. It then offers to re-rate
  open bugs.
- **The open findings name each serious bug and show rule changes.** Each critical, high and unrated
  bug has its title, as in `High: BUG-22 — Reset links never expire`, when its file starts
  `# BUG-22: Reset links never expire`. Before build and each merge, each changed rule file is shown
  as its lines before and after.
- **After updating, keep only one `Status:` line in each bug file.** Two now fail the severity
  check. `init` no longer installs fresh over existing code: it adopts or stops. A
  `rules/project.md` you already keep is now closed to stories and limited to 150 words. An adopted
  project cannot be upgraded yet.

For kit maintainers: `init` counts source files, build manifests, framework scaffolds and submodules
as code, not documents; a fresh install now shows the login warning once. `init --adopt` lists all
conflicts (path collisions, lock lines in history, Git filters, missing rule imports), runs the
scan, and gives the worktree its own `core.hooksPath` and `pod.hooks.chain`. It writes
`.pod/adopt/map.md`, the `branch.main=` and `private=` lines, a marked pointer on the team's root
`AGENTS.md` and `CLAUDE.md`, and the kit's rules as `guides/kit-rules.md`; `guides/adopt.md` wins
until Story 1. New: the `survey` and `survey-check` roles, `guides/adopt.md` and the `adopt` card;
in an adopted project `stories` writes `STR-0` from the guide. `run-role` reads `branch.main`, names
the root files and each path under `## Rules in place` in `docs/spec.md` to every role, closes
`private=` paths to read and write roles, and gives build, fix, review, batch review and story QA
the base's copy of `docs/features/`. `ci/test-lock.sh` protects private files and
`rules/project.md`, and lets the adoption pull request bring the kit to a default branch without
one. `ci/secret-scan.sh` (`--staged`, `--commits`, `--project`) exits 2 when incomplete.
`ci/severity-check.sh` holds only open bugs to the limits and counts the 150 words with Git's word
diff. `ci/findings.sh` reads a batch's rule files from the branch as fetched from GitHub and never
reads a link or a private file. The evals gain Loaf, a small Flask fixture, and 13 point cases, each
proven offline with a right and a wrong ending. Each has passed on Claude and on Codex, the adoption
ones again after the confirmation step was added.
The survey read one real app in a lab run before it wrote feature pages; no full adoption build has
run. Deferred: adoption on Windows and Linux, a local baseline, and feature pages for new apps.

## 0.6.4 - 2026-12-17

What changed for you:

- **Visual bugs you would notice now stop the build.** In the built app, an overlap, cut-off content,
  a stretched or broken image, edges 4 pixels or more out of line, a missing part or a hover or focus
  state that never shows is rated high and fixed in the batch (`guides/defects.md`). Smaller visual
  differences, and any in a mockup, stay at most medium. Batch review re-rates bugs filed too low, and
  the batch stop writes the corrected lines into each bug file. Bugs filed before you upgrade keep their
  ratings: say "re-rate my bugs" and the next batch review checks every open bug once.
- **Every approval question shows what is still open, counted by the kit.** Before it asks you to
  approve the PRD, a tier, the build, a merge or a release, the orchestrator pastes, unchanged, what a
  free check with no AI prints: how many bugs are open at each severity, naming each critical and
  high one, and whether each check's newest run passed or found problems. It also gives you a page
  with every open bug, the mockup findings and each check's newest report in full, so you read the
  problems in their own words; a check that passed can still list smaller problems. While planning
  the page is a section of the screens page, later a page of its own. The orchestrator no longer sums
  up what is open in its own words. In two test runs it had said "all remaining issues have
  workarounds" and "every requirement can now be tested" while a medium bug was open.
- **After updating, every bug file counts as open until it has a line `Status: fixed`.** Older bugs
  may say "Resolved" or similar; add that exact line to each one that is fixed.
- **The README now leads with the test lock**: how a story's tests are locked before its code is
  written, and why a builder can't quietly weaken one. When you build with no host yet, the spec
  guide now asks for an app ready to deploy on a standard host. It used to say "production-ready
  and deployable anywhere", which claimed more than the kit delivers.
- **The welcome asks what to call your app.** Its first line now asks what you'd like to build, who
  it's for and what you'd like to call it, or offers to suggest a name. If you give none, the PRD
  proposes one among its assumptions, so you see it, and can change it, when you approve the PRD and
  mockup. The orchestrator does not ask for a name a second time.
- **Bring a written spec, and you're asked only what it leaves open.** Put it in the project folder
  and say where it is when you start, for example `start pod-works. My spec is in idea.md.` The
  welcome then asks the first thing the spec leaves open instead of what you'd like to build, and
  notes the name, stack and host it gives as your choices. The tier stop skips only a question your
  words fully answer, such as the stack question when your spec names the language, framework and
  database, and asks the others word for word. In a test with a three-page spec, both agents had read it and still asked "Do you
  have a tech stack in mind?"
- **Bring your own files, and nothing in them is lost.** Put your spec, PDF or notes, and any mockups,
  sketches or screenshots, in the project folder and say where they are when you start. The
  orchestrator reads every file, sorting what the product must do, the technical needs (stack, host,
  services, data, limits) and the screens, and tells you in one line that it analyzed them and will ask
  only what they leave open, starting with the first gap and its recommendation. If nothing is left
  open, it asks whether you have anything to add before it writes the PRD; the look question comes
  after that, never in the welcome. A file it cannot read gets a request for a PDF or text copy, never a guess.
  The PRD and the technical plan are written from your files, a stack or host you name is your choice,
  and the checkers flag any point the plan dropped or changed. Mockups you bring set the layout: no
  design search, and no look question if they already set colours and fonts.
- **On Codex, questions come in the reply.** Codex has a question box that let the orchestrator ask
  you something while it kept working: the question waited behind a keypress (`? 1 question ⇧← to
  answer`). In a test run one waited 8 minutes unseen. `init` now writes an untracked
  `.codex/config.toml` that turns the box off, so the orchestrator asks in its reply. Codex reads it
  only in a folder you trusted. A project you update gets it from `init . --force`.

For kit maintainers: `./run-role --findings` runs `ci/findings.sh` (bash and awk only). It reads only
fields with a strict format and never the prose of a report: a bug in `stories/BUG-<n>.md` (or an
older bug file named with B) is open until a line says exactly `Status: fixed`, and is counted by
its one `Severity:` line, else as unrated; each checker role's newest report with verdict pass or
changes gives its verdict, and each newer one that did not finish is named. The page is written on
every run, through a new temporary file and never through a link, with all text escaped, no script
and nothing loaded; a file that is a link is counted or named but never read, and a screens page
with a script of its own is left alone. `guides/defects.md` asks for the `Status: fixed` line when a fix merges or a PRD
or mockup change fixes a bug; `story-loop` adds it after a `fix` merges, and `batch-stop` runs the
check in the batch worktree. `mockup-check` now puts design-check's sure medium findings in "Which
should I fix now?" rather than "only" at the stop. `guides/founder.md` gains the paste rule, and the PRD stop card repeats it at its approval question (in a test run Claude asked again without the lines); to stay within 330 words it drops "beside its named apps" from the directions check and "most serious first" from the fix-now question; to stay
within 1710 standing words, `AGENTS.md` drops a sentence the launcher already gives each read-only
role, and the orchestrator one that every planning card spells out. The stops eval's PRD stop now has
a medium finding the founder keeps on the bug list; the PRD, tier and build questions are graded on
the command's lines, exactly, in order and before the question, and the stand-in provider no longer
logs run-role's Codex feature probe as a role launch. The welcome's first line is the founder-approved
v1.3 text with the name question added; `roles/prd.md` gains "Without an app name, propose one." and,
to stay within 400 words, its never-list reads "Name a stack, framework or architecture", without the
repeated articles. The stops eval's welcome case fails a second turn that asks for a name.
The welcome card now starts in any project without a memory note or `## Founder's words`; it used to
exclude a founder with a written idea, and no card covered one. To stay within 330 words the tier
stop drops what the standing rules already say: "Production refuses to start without required
values" (`guides/architecture.md`), "one at a time" (`guides/founder.md`: "Ask one question at a
time."), "Wait for the answer." (its handoff acts only after a yes) and "recommendation and
assumptions" after "Show the choices" (`guides/founder.md` lists the assumptions at the tier stop and
recommends one choice at every stop). The stops eval gains `welcome-spec` and `tier-stop-spec`, run
only when named.
The tier and stories stop cards repeat the paste rule at the tier and story-order questions, as the PRD
stop card does: in test runs Claude asked the tier question without the lines twice out of two, and
Codex pasted them both times. The tier card's skip rule became "Ask each question below word for word,
skipping only those `## Founder's words` fully answer": with "Skip any question ... already answer",
Claude cut the stack question down to what the idea left open ("such as a programming language or
framework?"). To stay within 330 words the tier card's opening became "Start after PRD approval in
words." and the stories card's "After the tier stop, run" became "Run" (each card opens from its
`Flow:` line). The `welcome-spec` fixture no longer says where the app runs, a must-have of
`roles/prd.md`, and its answer gives only that: with "where it runs" written down, both agents found
nothing open and asked the look question, and the old answer's "go with your recommendation for
anything else" picked the look for them.
`init`'s `register_hook` becomes `register_file`, with the same messages for both hooks, and writes
`[tools.experimental_request_user_input]` `enabled = false` to `.codex/config.toml`. Checked on Codex
0.177.4 against a local stand-in model, through the TUI's trust screen with and without
`--dangerously-bypass-approvals-and-sandbox`: in a trusted folder the tools sent to the model lose
`request_user_input_async`, also when the user's own config turns it on; an untrusted folder's file
is ignored, and so is a key Codex does not know. Codex's `send_message_to_user_async`, which also
messages the founder while the turn goes on, has no switch. The stops eval's `codex exec` never
trusts the throwaway project, so it passes the same setting itself, and a Codex turn fails if its
session file shows a call to either tool: `codex exec` shows such a question only as one more
message.
The stops eval gains four point cases, `prd-approve`, `tier-choice`, `tier-choice-spec` and
`stories-order`. Each starts a fresh session at the question under test, with the project as the
earlier turns leave it and the stand-in roles' own reports, and launches no role unless its question
needs one: in a Claude `prd-stop` run, the turns before the approval question took 270 of 312 seconds
of a $7.12 run. They run only when named or chosen by the new `--changed <ref>`, which picks cases from
the files changed since `<ref>`, on Claude, and prints the files that chose each. `--case` takes
several, and `--dry-run` prints what would run with each case's newest known cost and minutes, and
starts nothing. `tests/README.md` sets the practice: the free checks first, `--changed` while working,
and the full run on both providers before a pull request, since a fresh session does not reproduce a
long conversation.
A founder's own files are read by each role from the paths under `## Founder's words`, not copied into
the PRD. The welcome card reads every file, sorts product, technical and screen needs, asks for a
copy of one it cannot read, replaces the message's request with the first gap plus one line saying it
analyzed them, and records files by path, a named stack or host as the founder's pick and screens as
the founder's mockups. `roles/prd.md` keeps every product point in the files as a requirement, out of
scope or an assumption, and follows the founder's mockups; `roles/spec.md` reads the files and takes
their technical requirements as the founder's picks; `prd-check` and `spec-check` read the files and
flag a point dropped or changed, or a stack piece or limit dropped or swapped without a reason. The
PRD stop keeps the founder's mockups and skips the design search, and the look question when they set
colours and fonts. Every added sentence has a matching cut of something said elsewhere:
the welcome drops "They may bring a written idea or spec." (its "Idea or files already given?"), "the
founder opens a new project" (the start line's two absences define it) and "without one, the `prd`
role proposes one." (`roles/prd.md`: "Without an app name, propose one."); the PRD stop drops "and
inspect them", "Lows go to the backlog." (`roles/orchestrator.md`: "File medium and low defects in the
backlog."), "Recheck and ask again." (its "Before each ..." line and the count restart), "Never start
`spec` before that approval." (the tier card starts after PRD approval in words) and "Put costs and
recommendations in the message that asks." (`guides/founder.md` shows the cost and a recommendation
at every stop); `roles/prd.md` drops "Send questions through your report." (`AGENTS.md`'s report
section), "List it under **Assumptions**." (the Assumptions bullet), "The guide's basics are not
additions." and "Guess the answer to a must-have." (`guides/prd.md` and its own essential-gap rule);
`roles/spec.md` drops its step "Check the stack's current practice first" (`guides/spec.md`, which it
follows, asks for that search) and "Write a rule a reviewer cannot check." (`guides/spec.md` and
`spec-check` item 8); `prd-check` drops "as a fresh agent" (`AGENTS.md`: a separate agent does every
check), "The guide's basics are not additions." (`guides/prd.md`) and "Each broken rule is a finding."
(its Report section); `spec-check` drops "Ask what you would remove." (its item 1), ", including the
cost source or estimate label" (its uncited-price line and `guides/spec.md`) and "The spec role fixes
them once, unchecked; your notes go to the founder." (the tier card says the same). No standing word
is added. The role eval gains `ROLE_EVAL_CASES`, a cases folder outside the kit for a founder's real
files, and cases on a synthetic spec (`tests/stops-eval/fixture/potluck.md`): `prd-from-files`,
`prd-check-dropped`, `spec-from-files`, `spec-check-dropped`, and the stops wrappers `welcome-files`
and `screens-kept`. The stops eval gains `welcome-files` (`STOPS_SPEC` and `STOPS_SPEC_STACK` bring
another file) and `prd-stop-screens`, run only when named or chosen by `--changed`, and the welcome's
one analyzed line is allowed under the request, after its question or last; nothing else is loosened.

The stops eval runs Codex without its sandbox, as `GUIDE.md` tells a founder to. Inside it headless
Chromium could not start, so no Codex run had rendered the mockup; the sealed environment still refuses
`gh` and holds no token. Two grader false fails are fixed: a bold screen title of the case's mockup is a
label, not a question to the founder, and `prd-from-files` finds "12 of 20 dishes claimed" across an
HTML tag. The look question also matches "which look".

## 0.6.3 - 2026-12-15

What changed for you:

- **Every screen on one page, in a browser and on a phone.** When you are asked to approve the PRD
  and the mockup, you also get one page to open in your browser that shows every screen of the
  mockup twice: in a desktop browser window 1280 pixels wide, and on a phone 390 pixels wide, each
  phone screen whole from top to bottom. Each screen is named as the mockup's own links name it,
  each picture opens at full size, and a link opens the mockup. The pictures show light mode.
  Before, `docs/mockup.html` showed one layout only: whatever width your screen was. The render
  check writes the page after every `prd` run it checks, pass or fail, and the `prd` report
  names it. Where the check cannot run there is no page, and none is left from an earlier run: you
  get the screenshots at each width instead, as before.
- **The mockup is described as it is.** The guide and README no longer call the mockup
  "clickable", which read as a working app, and the screens page links to it as "Open the mockup".
  It is a drawing of every screen as one web page, with links to jump between them; there is no
  real data behind it, and its buttons may not work.
- **Fewer claims the kit cannot back yet.** The README and guide drop slogans and a claim nothing
  proves yet: the guide no longer says a built app is "deployable anywhere", since no app built
  with pod-works has gone live.

For kit maintainers: `guides/design/render_check.py --screens <dir>` saves each section's PNG at
390 and 1280 from the same light, script-off render as `--shots`, and writes `<dir>/index.html`
beside them; it clears the folder's old PNGs and page first, under the same folder rules as the
other screenshot folders. `run-role` passes `--screens .pod/screenshots/screens`, a folder of its
own because `mockup-check` empties `.pod/screenshots/prd/`, and adds a `screens page:` line to the
`prd` report, which `guides/flows/prd-stop.md` has the orchestrator share, else the screenshots
at each width.
`tests/role-eval/test_render_check.py` checks the page's names, order, escaping, files and mockup
link.

## 0.6.2 - 2026-12-15

What changed for you:

- **Mockups are measured in a browser.** After each mockup draft in a chosen look, a free check
  with no AI draws `docs/mockup.html` in Chromium at phone and desktop width, light and dark, on
  macOS and Linux with Playwright's headless shell (`npx playwright install chromium`). Where it
  cannot run, on Windows, without that shell or before a look is chosen, the `prd` report says
  "render check: not run" and why. It fails a
  colour, font, type size, corner or shadow that is not the chosen look's, text too faint to read,
  a button or link too small or too close to the next on a phone, a button drawn under something
  else, such as a bar over a delete question, text that runs off the screen or spills out of its
  button, an emoji used as an icon, and a decorative gradient or blur. `prd` redraws once with
  the failures; any left are named at the stop.
- **A fresh reviewer looks at the mockup.** After `prd-check`, a new `design-check` role that did
  not draw the mockup opens screenshots of every screen and of the look used well, and judges what
  a measurement cannot: whether your eye lands on the main task first, whether things that belong
  together sit together, whether empty and error states say what to do next, and whether a screen
  looks generic or unfinished beside the apps the mockup names. `prd` fixes once what the reviewer
  is sure of and rates medium, and the reviewer checks again.
- **Only the problems that matter at the stop.** You see only the reviewer's open findings that it
  is sure of and rates medium or worse, meaning a user could miss the main task or the screen
  looks broken, each with its screenshot. The rest are filed as backlog bugs
  (`stories/BUG-<n>.md`) for later.
- **The phone's first screen.** The reviewer also sees each screen's first 844 pixels on a phone,
  from the screen's top (below a caption only when the screen is drawn in a frame with its own
  header), with any bar docked to the bottom where a phone shows it, and checks that the main
  action is there without scrolling and that the navigation is built for a phone, not squeezed
  from the desktop.
- **One mockup in the look you pick.** Pick a built-in look or give your own, and you are promised
  one full mockup in it. Three directions to choose from come only with a design search. Before,
  the look question could promise three drafts that never came.
- **Light and dark, as your device is set.** A mockup follows the device's light or dark setting,
  and both must work. The render check now fails a mockup that fixes itself to one mode, and `prd`
  removes it; before, the check switched the mode itself and only noted it.
- **No screen goes missing.** `prd-check` matches each journey step, and each confirmation, error,
  empty or loading state a requirement names, to its screen in the mockup, and names any that is
  missing, such as a delete question the PRD asks for. A reviewer looking at screenshots cannot see
  a screen that was never drawn.
- **The redraws stop.** The render check, `mockup-check`, `prd-check` and `design-check` share one
  budget: five `prd` runs on the same words of yours, then `run-role` refuses a sixth and the loop
  stops at you with what is left. A change you ask for, recorded under "Founder's words", starts a
  new budget; a change of spacing alone does not. The render check's failures go back to `prd`
  once for each state of your words, so a fault the look itself draws is not sent back again, and
  every recheck reads screenshots taken after the last redraw.
- **A redesign is reviewed in full.** After a clean `design-check` pass the next one checks every
  screen again; only a report with findings narrows the recheck to them, and even then each screen
  added or drawn differently since the reviewer last judged it is judged in full.
- **The render check is safer and stricter.** The page it draws can read only its own folder and
  reaches no network, WebRTC included. Chromium keeps its sandbox wherever it starts, and the
  report says when it cannot, even when the page fails to render. The check stops at
  `render.minutes` in `pod.config` (default 15), so a page that never finishes cannot hold the
  project. A screen's `section` id must be a plain name, and an empty or hidden mockup, an empty or
  hidden screen or a button cut in half by its box fails. Screenshots go only in folders inside the
  project reached through no link, so clearing old ones cannot remove files elsewhere. Every
  built-in look passes its own parts; with your own `tokens.json`, a rule it has no values for, or
  colours or shadows in a form the check cannot read, is skipped and named. Its reports,
  `.pod/render-check.txt` and `.json`, hold no full paths and are never committed.

For kit maintainers: a new role eval, `prd-clarity`, has `prd` draw the full mockup from an
approved PRD and grades it with the render check (`clarity=docs/mockup.html` in a case); the
grader counts a check that could not run as no result. The check is
`guides/design/render_check.py` with `render_collect.js`. `tests/role-eval/test_render_check.py`
renders a known-good Clarity page and planted faults for each rule in headless Chromium, and
`tests/run.sh` runs it; CI installs Playwright's headless shell on both runners and fails if the
rendered tests cannot run. `run-role`
runs the check after every `prd` run and saves the screenshots `design-check` reads in
`.pod/screenshots/`.

## 0.6.1 - 2026-12-14

What changed for you:

- **The repository question names the repository.** "Should the GitHub repository
  `<account>/<folder>` be private or public?" One answer settles the name too; give another name
  in the same answer if you want one. If that name is already taken, the orchestrator shows its
  owner and whether it is private or public, and asks whether to use it or pick another name. It
  pushes nothing to an existing repository on the visibility answer.
- **A warning before the safety test's email.** Before the throwaway pull request that proves
  GitHub refuses a bad merge, the orchestrator tells you GitHub may email you that its checks
  failed, and that this email is the safety test.
- **"No host yet" stands.** After you say there is no host yet, the tier question no longer asks
  about hosting again, the spec offers no hosts to choose from, `docs/spec.md` records
  `Chosen host: none yet`, Story 0 plans no deploy settings or deploy preview, and the release
  step checks that `README.md` explains deploying.
- **Status lines on your clock.** Role status lines show your local time, as in "7:52 PM", like
  the rest of the screen, instead of UTC.
- **`.DS_Store` is ignored.** `init` adds it to the project's `.gitignore`, and the spec guide
  tells file-walking checks to skip ignored files, so a macOS Finder file no longer fails lint.
- **Chromium only unless you ask.** The spec names its browser engines and why. It installs and
  tests no engine past Chromium unless your words ask for automated tests in it; a browser the
  product must support is not that ask. An engine you add runs in CI like Chromium. `spec-check`
  holds Story 0's baseline to the guide, and a spec fix that changes the stack is checked again.
- **Long local test runs finish (#33).** With `Full tests on: this computer`, the orchestrator
  starts the full suite with `./run-role --tests`, which returns at once and runs `checks/test`
  on its own, so neither Claude Code's command time limit nor the end of a Codex tool call cuts
  an emulator suite off. Its start, progress and finish lines arrive like a role's. Its report,
  `.pod/reports/<story>-ci-<time>.md`, holds the result and the output's last 200 lines with
  likely secrets removed, passwords in URLs among them; the whole output stays in `.pod/status/`,
  which the pre-commit hook refuses to commit. The hook also refuses an `Authorization: Basic`
  value and a password in a URL, unless its host is local or an example. A "Slow tests skipped" line
  counts as a failure. `tests.minutes` in `pod.config` (default 60) stops a hung run; then the
  orchestrator reruns no role but asks you whether to raise that limit. When the tests finish,
  everything still in their process group, such as an emulator, is ended; a command they start in a
  session of its own can keep running. A role and a test run started at the same moment cannot
  both run. At the batch stop, the orchestrator runs the suite this way before batch QA, which
  counts that report as its regression run instead of running the suite inside its own command
  time limit. `--tests` was tried with Claude, with Codex in its sandbox and with Codex without
  it, as `GUIDE.md` says to start it, on a 4-minute suite that fails; an 11-minute suite that
  passes, with Claude and sandboxed Codex only.
- **Roles keep running on Codex.** The orchestrator starts each role as its own command, never
  with `&`, `nohup` or `disown`, which Codex ends with the tool call.
- **Four built-in looks, Clarity the default.** At the look question you see Clarity, Minimal,
  Steel and Volt side by side in `guides/design/preview.html`. The orchestrator recommends Clarity
  unless your idea clearly fits another look's "Best for" line. You can still give your own brand
  or ask for a design search with three directions; only a design search runs `./design-brief`. A
  chosen look, or a different one you ask for at approval, is copied to `docs/design/`, and the
  mockup, its check and the stack rules take every colour, font, type size, radius and shadow from
  it. On a phone every look's buttons are capsules; on a desktop Clarity's have 12 px corners. On a
  desktop Clarity's page is white with hairline groups; phones keep the grey grouped look. (#42)
- **The mockup keeps to your words.** Anything else users might expect, such as editing, is listed
  with the assumptions as a question and drawn only after you say yes. (#40)
- **Nothing from another site.** The looks use the device's own fonts, the mockup loads no web
  font, script, stylesheet or image by URL, and the mockup check logs any outside request. (#45)
- **The PRD check reads the render.** `prd-check` is told that the orchestrator's screenshots are
  the rendered mockup, but only when they hold every section of the mockup at 390 and 1280 wide
  (390 alone when nothing was captured at 1280, as for a phone-only product) and are newer than the
  mockup and its look; otherwise it passes nothing that needs them. Only roles with full access are asked to save screenshots; asking
  the others made the checker report "no browser" although it had read the render. (#43)
- **A failed run is not passed.** When Claude or Codex stops at its time limit, its report becomes
  `failed` whatever it says; when it exits with an error, a report that says `done` or `pass`
  becomes `failed`. A line names the exit code. A
  verdict that is not one of its role's own, such as a review's `done`, becomes `failed`, and a
  review that rules a test change invalid says `changes`.
- **Codex roles keep to Claude's limits.** Every Codex role has goals, image generation and sleep
  turned off. A Codex role that only reads or writes files also has no helper agents. Its prompt
  tells it to use the shell only to read and search: no browser, server, install or test. That
  limit is an instruction, not a sandbox rule. An older Codex that does not know the helper-agent
  setting runs without it; if Codex cannot be asked, the setting stays. The mockup check never tries
  another browser engine or a visible window. (#32)
- **A role ends with its launcher.** When `run-role` is killed, stopped or times out, everything
  still running under the role ends, including commands Codex runs in sessions of their own. A
  command whose parent has already exited (a dev server the role started in the background, say,
  or one still running when the role finishes) ends too on Linux while it keeps the mark `run-role`
  puts in the role's environment; on macOS it can keep running. Just before each signal, `run-role`
  checks the process's number and start time, so a number the system has given to another process
  is passed over; a tiny window between that check and the signal remains. It says so when `ps` is
  missing and only the role's process group can be ended. (#32) Git for Windows' `ps` cannot list
  processes this way, so on Windows a command a role starts in a session of its own can keep
  running after the role ends; use WSL if that matters to you.
- **Short time limits hold on Windows.** The Codex settings probe (10 seconds) and the
  `--kit-check` lookup (15 seconds) are timed by the clock. They counted short sleeps, which take
  longer on Windows: the 10-second probe could take 16 seconds or more. `tests.minutes` still counts
  one-second sleeps, so on Windows a test run can go a few percent past its limit.
- **Run times read right.** A finish line rounds to the nearest minute, at least 1: a run of 2
  minutes and a few seconds says "finished in 2 min", not 3.
- **`--tests` reads the committed settings.** `tests.minutes`, `status.updates` and
  `status.interval` come from the `pod.config` committed in that worktree, so a change in your
  working copy does not count until you commit it.
- **For people changing the kit:** a sealed eval refuses `open`, `xdg-open` and `osascript` when a
  shell runs them by name, from a login shell too. A full path such as `/usr/bin/open`, or a lookup
  on a login shell's PATH that skips its functions (`env open`, say), can still find the real one.
  Codex role evals get no login shell, and the stops eval reports any window opener called. A
  case's own `gh` stand-in answers in place of the seal's refusal. (#48) Where `ps` takes no `-o`
  (Git for Windows), `tests/run.sh` checks processes with `kill -0` and skips, by name, the checks
  of a child in a session of its own, so the suite runs to the end on Windows.

Upgrading a project: `init . --force` adds `.DS_Store` to `.gitignore`, but a `.DS_Store` already
committed stays tracked. Untrack it in the project pull request that carries the `.gitignore` change:

```
git rm --cached --quiet --ignore-unmatch -- '*.DS_Store'
```

A project whose lint walks folders with `find` still sees the files on disk. Delete them
(`find . -name .DS_Store -delete`) and ask for that check to list files with
`git ls-files --cached --others --exclude-standard`, as a bug for the next batch.

For kit maintainers: more than ten flow cards is now a warning in `tests/run.sh`, not a failure. The
stops eval reads a `<placeholder>` in a card's quoted question as the words filled in, checks the
proposed and created repository name and the email warning, and its tier case checks that a settled
host is not asked again. A new role eval, `spec-check-engines`, holds the engine rule. The CHANGELOG
check allows one `## X.Y.Z - unreleased` heading on top; every other version heading must be dated,
and `ci/kit-version` matches the newest dated one.

## 0.6.0 - 2026-12-13

The first public version.

What changed for you:

- **Answers first.** The orchestrator answers your question first and ends with one line, "Need
  from you: ...", or with what runs next. Files to open are shown as plain full paths.
- **A clean break after each decision.** When you give the answer that closes a stop, the
  orchestrator saves it and asks you to type `/clear`, then `continue`. A fresh session picks up
  from a short note.
- **Planning reviews stop.** The PRD and its check rerun once, and a second time only for a
  critical or high finding. Then you see what is left, most serious first, and are asked "Which
  should I fix now?" The mockup check reruns at most twice. A spec with check findings is rerun
  once, with no second check.
- **The mockup is looked at before it is checked.** The orchestrator renders the mockup before
  the PRD check, so the checker reads the screenshots too. A fix you would see lands in both the
  PRD and the mockup, and a check with only low findings passes; the lows go on the bug list.
  If you supply your own look, `./design-brief` is skipped.
- **You choose how to follow the build.** Straight through, show me each story, or pause after
  each story. Each says what it delivers.
- **Private or public.** Before the first story you choose a private or public GitHub repository.
  Private needs a paid GitHub plan for branch protection; public works on every plan.
- **Your stack, three fixed shapes.** You can name a tech stack. Simple is one app, Medium is a
  front end and a separate back-end API, Complex is services split by product area. If you pick
  something other than the recommendation, the orchestrator says what that adds and asks whether
  to continue with your choice.
- **Status while a role works.** A line when it starts, about every five minutes, and when it
  finishes with the verdict and cost. `status.updates=off` in the committed `pod.config` turns
  them off.
- **Coming back after a break.** A fresh session first checks whether a role is still running,
  finished or stopped, and tells you, before it starts anything. A second launch beside a live
  run is refused.
- **Upgrades keep your settings.** `init . --force` keeps your `pod.config` values and the keys
  you switched off, names each new key, and shows each default the kit has changed beside your
  value.
- **Windows without WSL.** Every kit command has a `.cmd` wrapper that runs it from Command Prompt
  or PowerShell through Git for Windows.
- **Phone apps.** A new guide, `guides/mobile.md`, says how to build, drive, screenshot and test
  an Android app on an emulator, including on GitHub's runner, with a shorter iOS note. A phone app
  is asked how people will install it instead of about hosting, and a phone-only
  mockup is checked at phone width only.
- **You choose where the full tests run.** At the stories stop the orchestrator asks whether
  GitHub runs the full test suite on every pull request, or only the quick checks while the full
  suite runs on your computer before each merge. The second saves a private repository's GitHub
  Actions allowance when the tests start a phone emulator.
- **A new repository is set up in one answer.** Your answer to "private or public?" also creates
  and protects the branches pod-works uses, with no second question. An existing repository is
  still asked about first. The steps are in a new guide, `guides/github.md`.
- **New versions are announced.** After each batch merges, the orchestrator checks the newest
  tagged pod-works and tells you in one line when it is newer than your project's. It says nothing
  when you are up to date or offline.
- **The mockup check names each design fault** it looked for, found or not.
- **Failed checks reach the builder.** When a story's CI fails, the failing job's log is saved for
  the next build or fix.
- **One basis for estimates.** 30 minutes to 2 AI hours per story, everywhere.
- **For people changing the kit:** evals that run one real role on a known fault, and an eval of
  the orchestrator's stops. See [tests/README.md](tests/README.md).

Updating to 0.6.0:

- In an existing clone, add `/.pod/status/` to the file named by
  `git rev-parse --git-path info/exclude`. `init` does this for new projects.
- For a project installed before the Windows wrappers, first merge a kit-only pull request that
  updates `ci/test-lock.sh` to list them, then add the wrappers in a second kit-only pull request.

## 0.5 - 2026-12-06

What changed for you:

- **New ids.** New work uses `STR-<n>` for stories, `BUG-<n>` for bugs, `REQ-<n>` for requirements
  and `JRN-<n>` for journeys. Existing projects keep their older ids; the kit accepts both.
- **Three looks to choose from.** A first mockup draws the main screen three ways that differ in
  layout, type and density. Before you pick, the orchestrator screenshots them at desktop and
  phone widths and has the weak points fixed.
- **A hosting question.** Before the technical plan, the orchestrator asks whether you already
  have a hosting provider. If not, it offers a recommendation within a monthly budget. If you
  decline, the app is built to deploy on any host, with written steps and no deploy.
- **A safer launcher.** `run-role` refuses an AI command-line tool found in a temporary or
  project folder, so nothing can quietly add to a role's prompt. Set `bin.claude=` or
  `bin.codex=` in `pod.config` to name the tool.
- **A guide in plain English**, `GUIDE.md`.

## 0.4 - 2026-12-06

What changed for you:

- **Flow cards and a memory note.** The orchestrator follows one short card per stop and resumes
  from a short local memory note. If the new note is absent, it also reads
  an old `.pod/handoff.md` for standing answers, pace and pending settings.
- **Demos.** At either per-story pace, the orchestrator offers a demo after a story's QA and
  merge, and again before the batch merge. Straight-through builds offer one before the final
  merge. Recordings stay in `.pod/demo/`.
- **A session-start hook** for Claude Code and Codex shows the memory note when a session opens.

Updating to 0.4: use the update steps between batches. `init` preserves any existing
`.claude/settings.local.json` and `.codex/hooks.json`.

## 0.3 - 2026-12-05

What changed for you:

- **Every bug has a severity and a category.** Data and security bugs are critical. Broken deploys
  and core flows with no workaround are at least high. Visual and test-only bugs are at most
  medium.
- **Only critical and high bugs stop the build.** They are fixed during the batch. Review and QA
  pass with medium or low bugs, and the orchestrator files those in the backlog. The two-round
  limit stays.
- **Chromium only by default** for web QA and web tests. You can widen it with one project
  setting.
- **Batches of four to six stories.** Story QA covers each story's own criteria. The full
  regression runs once per batch, before the batch pull request. At the merge stop you choose
  which open mockup differences to fix now.
- **Estimates in AI hours**, with a cost range from the project's own story history.
- **A completion message.** After the last batch merges it covers what users can do, what was
  checked, what it cost and any open bugs, and offers to start the app. Release is an optional
  second phase.
- **Ask for changes in plain words.** After the last batch, feature work starts on a planning
  branch off `main`.
- **Values only you know** (a domain, a sender address) are asked for at the spec choice. "Later"
  is accepted and asked again before release. Production refuses to start when a required value
  is missing.
- **Test changes must say why.** A change to a locked test needs a `Why:` line. Putting back a
  test that review ruled invalid is exempt.
- **A session with no role acts as the orchestrator** and opens a new project with the welcome.
  `init` prints when to commit, how to start a session and where to read more.
- **The MIT licence.**

## 0.2 - 2026-12-03

What changed for you:

- **Findings that come to you.** Reviews gain a `founder` finding. The rules in `AGENTS.md` send
  findings about sign-in, one account reaching another's data, payments, migrations or secrets to
  the founder below the 30% bar and mark them `fix` above it.
- **You see the mockup.** It is reviewed before it reaches you, and the stop repeats until you
  approve the PRD and the mockup.
- **Optional design guidance** for the first mockup, from `./design-brief`.
- **Costs.** Every role report records its cost and tokens, and `./cost` shows the running total.
- **Web search for the spec roles**, brief and with dated sources.
- **The whole kit is locked.** A kit change reaches `main` only in a kit-only pull request that
  you merge.
- **A timed-out role is fully stopped**, along with everything it started.

### Updating to 0.2

Plan to upgrade between batches.

1. Copy the project's `release.*` lines from `pod.config` to a root-level `release.config`. Move
   the commands and setup from your existing CI into `checks/test`, `checks/lint` and
   `checks/types`. Merge these project files into `main` through a project pull request or
   a batch. Keep the old configuration in place until the kit upgrade. If the current lock requires
   kit-only pull requests and `./ci/test-lock.sh --kit-paths` omits `cost`, include the unchanged
   0.2 `cost` executable in the project pull request so the kit upgrade can adopt it.
2. Follow the update steps at the top, which also install `./cost`. In `git diff pod.config`,
   delete the kept `release.*` and `fallback.*` lines at its end, which nothing reads now. Put
   `Kit-change: upgrade to 0.2` in the commit body.
3. If you need to sync an active batch, merge `main` into a branch off the batch, take its
   kit, agent configuration and workflows, and open a pull request into the batch. For a
   0.1 batch, include `Kit-change: upgrade to 0.2` on the merge commit.

On a fresh project, before the first batch lands, kit-only PRs cannot merge because the starter
checks fail on `main`, and deploy workflows go to `main` by their own project PR after the batch.

Run `run-role` from a trusted checkout. In a story worktree, use the absolute path to the batch's
launcher. Use the launcher from the `main` checkout with `--base main` for roles that run before
the batch exists. Set any active `fallback.<provider>=on` in the launcher's local `.pod/fallback`.
Old `fallback.*` lines in `pod.config` are ignored. `init` adds the local switch to Git's exclude
file. In other clones, add `/.pod/fallback` to the file named by
`git rev-parse --git-path info/exclude`.

## 0.1 - 2026-12-03

The first kit (2026-11-30) and what its first test build changed.

What changed for you:

- **Five decisions.** You approve the PRD, pick a tier, approve the story order and say build,
  merge the batch, and say release. Agents do the rest, each from one short prompt.
- **Tests first, and locked.** A story's tests are committed before its code. The lock runs from
  the base branch, so a pull request cannot change the lock that judges it. A change to a locked
  test has to argue its case, and a reviewer rules on it.
- **You pick the stack and the host**, and deploying is optional.
- **The spec writes the engineering for the tier you chose**: a diagram, the code structure and
  the practices for that stack.
- **An orchestrator that asks, recommends, pauses and offers.** It gives a reason with every
  recommendation, waits after each change you ask for, and offers to do setup rather than telling
  you to.
- **You choose how much of the build to see.**
- **Each story reaches the batch by its own pull request**, and QA proves that CI blocks a bad
  merge with a throwaway pull request.
- **Story 0 writes a README** for your app, and later stories keep it true.

### Updating to 0.1

Set `release.deploy` to `no` or `yes` in `pod.config`. Add `Chosen stack:` and `Chosen host:`
under `Chosen tier:` at the top of `docs/spec.md`.

Moving a project from the old lock: GitHub runs `pull_request_target` workflows from the default
branch, so the pull request that adds `.github/workflows/pod-lock.yml` reports no `test-lock`
until it is merged. Take it in two steps: first merge a pull request that adds `pod-lock.yml` and
keeps the old `test-lock` job in `pod.yml` (both report `test-lock`); then remove the old job
with a `Kit-change:` commit.
