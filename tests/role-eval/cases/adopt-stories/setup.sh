#!/usr/bin/env bash
# Loaf, adopted (the stops eval's fixture/loaf) with its confirmed survey, baseline and harness (adopt-story0-review's
# documents), at the fit: no Story 0 yet, and the team's CLAUDE.md branches each story off a phase base. Run in the
# sealed project; it commits as that project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
app=$(bash "$here/../../../stops-eval/fixture/loaf/adopt.sh")
sed -i.bak "s/@APP@/$app/g" docs/prd.md docs/spec.md docs/features/*.md
rm docs/*.bak docs/features/*.bak stories/STR-0.md
# shellcheck disable=SC2016 # Markdown backticks.
printf '%s\n' '' 'Branches: build each story on `feat/story-NNN-<slug>` off the phase base `phase/<n>`, and open its pull' \
    'request into that phase base.' >>CLAUDE.md
git add -A
git commit -qm "The survey of Loaf at $app, confirmed, and the team's branch rule"
