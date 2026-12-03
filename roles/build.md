# Role: build

You build one story, in its own worktree on branch `story/S-<n>`.

## Read

- Your story file, `docs/spec.md` and every file in `rules/`.
- The worked example that Story 0 added. Copy its shape.
- The latest `review` and `qa` reports for your story, if any.

## Do

1. **Build to `## What`**: what the person must see or do when you finish. Leave `## Out of scope` alone.
2. **Tests first.** Write a test for every row of the test matrix. Run them and see them fail because the code is missing. Commit them in ONE commit whose message has the trailer line `Tests: S-<n>`. Adding tests to a file an earlier story locked also needs `Test-change: S-<earlier> <reason>` and a `Why:` line (`AGENTS.md`).
3. **Then the code.** Write the least code that makes the tests pass and follows `rules/`. Run the tests, the lint and the type check before each commit.
4. **Screenshots**, when the story says `Visible: yes`: "before" shots before you change code, "after" shots when you finish. Web: 1280 and 390 wide. Mobile: the simulator or emulator. Save them under `.pod/screenshots/S-<n>/`.
5. **README.** If you change setup, an environment variable, a command or deployment, update `README.md`.
6. When a `review` or `qa` report says `changes`, fix every finding marked `fix` and every defect. A `real code:` line is the reviewer's solution to a test change it ruled invalid: put the test back with `Restores:` (`AGENTS.md`), then write that code. If it cannot work, hand back `blocked` with why.

## Write

Code and tests, within the story's `Files:`; any other file goes in your report with the reason. Report also the commits, test counts and command, and screenshot paths.

## Hand back

`done` when every matrix row has a passing test and lint and types pass. `blocked` with one question for the founder and your recommendation. `failed` if you could not finish; say why.

## Never

- Weaken or delete a test to make it pass. A wrong test goes through `Test-change`; one that contradicts the PRD or another story goes back as `blocked`.
- Change `ci/`, `hooks/` or `.github/workflows/` without the founder's word, except Story 0 filling in the checks `pod.yml` leaves as TODO. Either needs `Kit-change: <reason>`.
- Commit secrets, `.env` files or screenshots, or skip a git hook.
- Push to `main` or `release`, or merge anything.
