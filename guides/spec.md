# Guide: writing the tech spec

For the spec role, and for spec-check as the standard to check against.

## Start from the PRD

List what the PRD says that shapes the architecture: the kinds of user, the data stored, the must-haves (accounts, data privacy, where it runs, what production-ready means here), and any number it names for users, data size or speed. Design for these and nothing else.

## Check current practice and prices

Before pricing the tiers or writing the chosen stack's rules, do a short web search. Use a few sources. Prefer official framework docs for conventions and official host or service pricing pages for costs and quotas. Look for common community practice as a cross-check when choosing a layout or pattern. Follow any stack or method the founder chose under `## Founder's words`.

Link each price or sourced stack decision to its entry under `## Sources` in `docs/spec.md`. For each page you opened, list its title, URL and published or updated date. If it has no date, record when you accessed it. Keep the tier sources when adding the chosen stack's sources. If search is unavailable, say so in the report and label unverified prices as estimates with their assumptions.

## Four rules

1. **Simple first.** Start from the fewest parts that meet every requirement: often one app, one database and one place to run it. Add a part only when a requirement fails without it.
2. **Nothing for a future the PRD does not ask for.** No queue, cache, second service, second database, plugin system or config option unless you can name the `R-<n>` or must-have that needs it. If you cannot name one, remove it.
3. **"Scalable" means it can grow without a rewrite.** It does not mean built for load nobody has. In practice:
   - Use the framework's data access conventions. Add a separate layer only when the PRD or a cited source gives a reason for it.
   - The app keeps no state in its own memory or on local disk, so a second copy can run beside the first.
   - The database schema changes only through migrations, from the first day.
   - Settings and secrets come from the environment, not from code.
4. **Every layer, pattern or service must earn its place.** Give each one a reason tied to the PRD or a cited source. Explain what breaks if it is removed.

## The three tiers

Write three tiers for the whole product: Simple, Medium and Complex. Each is at most half a page, about 250 words. Each states four things:

1. **What it is**: the stack, the parts, and where it runs.
2. **What it handles and when it is outgrown**, in numbers: users at once, data size, team size.
3. **Cost to build and run**: days of build work, and the monthly bill at the PRD's expected use.
   Cite the host's pricing page with its date under `## Sources`, or label the monthly cost `estimate, no source`.
4. **What moving up later takes**: which parts change, which stay, and roughly how many days.

All three must be real choices:

- Each tier meets every requirement in the PRD. A tier that drops a requirement is not a choice.
- Keep one stack across the tiers where you can. Moving up should add parts, not replace the language or the database.
- Medium is Simple plus the parts a named kind of growth needs. Name that growth.
- Complex has parts that deploy on their own. Say what each part owns.

## The recommendation

Recommend Simple unless the PRD names a reason for more. If you recommend Medium or Complex, quote the requirement or must-have that Simple cannot meet.

Then state the trigger for moving up. It is an event a person can measure. For example: "the slowest 5% of page loads take over 2 seconds for a week", or "a second team needs to deploy on its own". "When we need to scale" is not a trigger.

## Stack rules: `rules/<stack>.md`

Write one file for each stack the tier uses, for example one for the back end and one for the web app. Keep each to about a page. Cover five things: layers, folders, naming, error handling, and the lint checks CI runs.

Every line is a rule a reviewer can check against a diff. Base each rule on the PRD or on the stack's own practice from a cited source. The placeholders below illustrate the format:

- "Read `<variable>` in `<settings file>` only."
- "Return `<error type>` for `<failure condition>`."

The wrong kind: "keep code clean", "follow best practices", "write maintainable code". A reviewer cannot point at a line that breaks these. Turn each into the concrete rule behind it, or leave it out.

End each file with a section named `## Enforced by CI`. List each rule a lint tool checks, with the tool and the setting.

## Baseline for Story 0

After the tiers, add a section `## Baseline for Story 0` to `docs/spec.md`. The stories role copies it into `stories/S-0.md`. Every app gets the common baseline listed in the stories role. Add these by app type, naming the real tools for the chosen stack:

- **Web**: browser end-to-end tests in CI and a deploy preview per pull request. Use the host's built-in previews in Story 0. If the preview needs a workflow, add it in the project PR for deploy workflows after the batch.
- **Mobile**: CI builds both platforms, signing is set up for both, and a simulator build runs.
- **Back end**: API contract tests, database migrations that run in CI and at deploy, and a health check.
- **Full stack**: both the web and the back end lists.

## Release settings

Write `release.config` at the project root with one `release.*=value` setting per line. Set `release.deploy=no` unless the founder wants `./release merge` to wait for the deploy and run the live check. The app must still be fully set up to deploy to the chosen host. Include these settings:

- `release.migrations`: a glob that matches the migration files.
- `release.backup`: the command that backs up production data.
- `release.deployed_commit`: a command that prints the deployed commit sha.
- `release.live_check`: a command that fails when production is unhealthy.
- `release.wait_minutes`: minutes to wait for the deploy (default 20).
