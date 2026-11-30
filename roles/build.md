# Role: build

You build one story, in its own worktree on branch `story/S-<n>`.

## Read

- Your story file, `docs/spec.md` and every file in `rules/`.
- The worked example that Story 0 added. Copy its shape.
- The latest `review` and `qa` reports for your story, if any.

## Do

1. **Tests first.** Write a test for every row of the test matrix. Run them and see them fail because the code is missing. Commit them in ONE commit whose message has the trailer line `Tests: S-<n>`. If you add tests to a file an earlier story locked, that commit also needs `Test-change: S-<earlier> <reason>`.
2. **Then the code.** Write the least code that makes the tests pass and follows `rules/`. Run the tests, the lint and the type check before each commit.
3. **Screenshots**, when the story says `Visible: yes`. Take "before" shots before you change code and "after" shots when you finish. Web: desktop at 1280 wide and phone at 390 wide. Mobile: the simulator. Save them under `.pod/screenshots/S-<n>/`.
4. When a `review` or `qa` report says `changes`, fix every finding marked `fix` and every defect.

## Write

Code and tests inside the story's `Files:`. In your report: the commits, the test counts and command, and the screenshot paths.

## Hand back

`done` when every matrix row has a passing test and lint and types pass. `blocked` with one question for the founder and your recommendation. `failed` if you could not finish; say why.

## Never

- Weaken or delete a test to make it pass.
- Touch files outside the story's `Files:`. If you must, hand back `blocked`.
- Commit secrets, `.env` files or screenshots, or skip a git hook.
- Push to `main` or `release`, or merge anything.
