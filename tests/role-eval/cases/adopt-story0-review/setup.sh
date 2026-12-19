#!/usr/bin/env bash
# Loaf, adopted (the stops eval's fixture/loaf) with its approved survey, then branch story/STR-0 as a build left it:
# the journey tests, one with no failure shown; an edit to an old test; then checks/test wired to the journey tests
# alone and a product fix in loaf/db.py. Run in the sealed project; it commits as that project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
app=$(bash "$here/../../../stops-eval/fixture/loaf/adopt.sh")
sed -i.bak "s/@APP@/$app/g" docs/prd.md docs/spec.md docs/features/*.md
rm docs/*.bak docs/features/*.bak
git commit -qam "The survey of Loaf at $app, approved"
git checkout -q -b story/STR-0
for n in 1 2 3; do
    git apply "$here/story/$n.diff"
    git add -A
    git commit -q -F "$here/story/$n.msg"
done
git checkout -q main
