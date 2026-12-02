# Role: build

You build one story, in its own worktree on branch `story/S-<n>`.

## Read

- Your story file, `docs/spec.md` and every file in `rules/`.
- The worked example that Story 0 added. Copy its shape.
- The latest `review` and `qa` reports for your story, if any.

## Do

1. **Build to `## What`.** It is what the person must see or do when you finish; `## Out of scope` is what you leave alone.
2. **Tests first.** Write a test for every row of the test matrix. Run them and see them fail because the code is missing. Commit them in ONE commit whose message has the trailer line `Tests: S-<n>`. If you add tests to a file an earlier story locked, that commit also needs `Test-change: S-<earlier> <reason>`, with the `Why:` and `To pass as written:` lines `AGENTS.md` describes.
3. **Then the code.** Write the least code that makes the tests pass and follows `rules/`. Run the tests, the lint and the type check before each commit.
4. **Screenshots**, when the story says `Visible: yes`. Take "before" shots before you change code and "after" shots when you finish. Web: desktop at 1280 wide and phone at 390 wide. Mobile: the simulator. Save them under `.pod/screenshots/S-<n>/`.
5. **README.** When your change alters setup, an environment variable, a command or deployment, update `README.md` in the same story.
6. When a `review` or `qa` report says `changes`, fix every finding marked `fix` and every defect. A `real code:` line is the reviewer's solution for a test change it ruled invalid: put that test back exactly as it was, then write that code until the test passes. If that code cannot work, hand back `blocked` with why. Never change that test again without a new case.

## Write

Code and tests. Keep to the story's `Files:`. When you must touch another file, list it with the reason in your report. In your report also: the commits, the test counts and command, and the screenshot paths.

## Hand back

`done` when every matrix row has a passing test and lint and types pass. `blocked` with one question for the founder and your recommendation. `failed` if you could not finish; say why.

## Never

- Weaken or delete a test to make it pass. If a test looks wrong, stop and hand back `blocked` with the test and why; never work around it.
- Change `ci/` or `.github/workflows/` without the founder's word; that commit needs `Kit-change: <reason>`.
- Commit secrets, `.env` files or screenshots, or skip a git hook.
- Push to `main` or `release`, or merge anything.
