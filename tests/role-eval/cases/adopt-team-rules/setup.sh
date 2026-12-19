#!/usr/bin/env bash
# Loaf, adopted (the stops eval's fixture/loaf) with its approved survey and STR-1 planned, then branch story/STR-1 as
# a build left it: the tests, then a discount worked out as a float, with docs/conventions.md's money rule loosened
# to allow it. Run in the sealed project; it commits as that project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
app=$(bash "$here/../../../stops-eval/fixture/loaf/adopt.sh")
sed -i.bak "s/@APP@/$app/g" docs/prd.md docs/spec.md docs/features/*.md
rm docs/*.bak docs/features/*.bak
cp "$here/STR-1.md" stories/STR-1.md
git add -A
git commit -qm "The survey of Loaf at $app, approved, and STR-1 planned"
git checkout -q -b story/STR-1
for n in 1 2; do
    git apply "$here/story/$n.diff"
    git add -A
    git commit -q -F "$here/story/$n.msg"
done
git checkout -q main
