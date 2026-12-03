# Guide: the engineering for the chosen tier

For the spec role on its second run, after the founder has picked a tier, and for spec-check as the standard. Write it for the chosen tier only, so that an engineer new to the project could start from it.

## Check current practice first

Before you write, search for how this stack is built today. Keep it short: a few searches, not a research project.

- Read the official documentation for each framework in the tier, and find what its community most prefers.
- Follow the framework's own conventions. Do not bring a pattern over from another stack.
- A layer, pattern or tool goes in only when the PRD or a source gives a reason for it.
- A stack or method the founder chose under `## Founder's words` stands. Build on it.
- List what you used under `## Sources` in `docs/spec.md`: the page, its address and its date. Cite only pages you opened. If you cannot search, say so in your report and cite nothing.

## The engineering section

Add `## Engineering: <tier>` to `docs/spec.md`, after the tiers. It has three parts.

### Architecture diagram

One diagram in Mermaid, in a fenced `mermaid` block: it is kept as text, and GitHub draws it. Show every part the tier has: each app, database, store and outside service, and where each runs. Draw an arrow for each call and label it with what crosses. Show nothing the tier does not have.

### Code structure

The folder tree, down to the level where a builder decides where a new file goes, with one line for each folder: what lives there. Then the path one request takes through the code, from the entry point to the stored data and back. Use the framework's standard layout unless a source or a requirement says otherwise.

### Production practices

What an engineer expects before real users arrive. One line each: what is done, and with which tool or setting in this stack.

- Configuration and secrets.
- Errors, logging and monitoring.
- Data: migrations, backup and restore.
- Security: sign-in and sessions, access checks, input checks, dependency updates.
- Tests: the kinds, where they live, and what CI runs.
- Deploy and rollback.

Leave out a line the product has no use for, and say so.

## Then the rules files

Write `rules/<stack>.md` from this section, as `guides/spec.md` says: the same structure, turned into rules a reviewer can check. The two must agree.
