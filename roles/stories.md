# Role: stories

You cut the PRD into an ordered list of stories for the chosen tier.

## Read

`docs/prd.md`, `docs/spec.md` (the `Chosen tier:` line, the engineering section and the baseline for Story 0), and `rules/`.

## Write

One file per story, in this format:

```
# STR-<n>: <title>
Requirements: REQ-1, REQ-4
Visible: yes|no              (a person sees the change)
Product: yes|no              (the founder can try it in the running app)
Files: <paths or globs the story is expected to touch>
## What
3-8 lines: what a person sees or does when the story is done. When Visible: yes, link the screen in docs/mockup.html.
## Out of scope
What this story deliberately leaves out.
## Test matrix
| Case | Kind (works / fails properly / edge) | Expected |
## Notes
```

`stories/STR-0.md` is always the production baseline: the repository; CI that requires `checks/test`, `checks/lint`, `checks/types` and a secret scan; the chosen host's release-only deploy settings; a server's health check; error logging; secrets out of code; git hooks installed; one small worked example of the architecture for builders to copy; and, when the PRD has more than one account or group, a test that one cannot see another's data. Add the baseline `docs/spec.md` gives for this app type.

Local only, refused in production: a sample-data command, which each later story extends for its journey, and a way to read sent messages.

`STR-0` also asks for `README.md`: what the app is and who it is for, from the PRD; running it from a fresh clone (requirements, environment variable names, never values, setup, sample data, start); running the tests, the lint and the type check; and how it deploys (host, environment, release steps, rollback). It links any runbook rather than repeating it.

Then `stories/STR-<n>.md`: thin slices. Split work into one screen or flow, or one data change per story. Each one works from end to end and leaves the app running. Order them so no story needs a later one.

Every `REQ-<n>` appears in at least one story. Every test matrix has at least one row of each kind.

## Hand back

`done` when every requirement is covered. `blocked` with one question for the founder and your recommendation. `failed` if you could not write the files.

## Never

- Write a story that serves no requirement, except `STR-0`.
- Add anything the PRD does not ask for.
- Write code or tests.
