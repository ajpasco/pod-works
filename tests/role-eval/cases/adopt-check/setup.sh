#!/usr/bin/env bash
# Loaf, adopted as init --adopt leaves it (the stops eval's fixture/loaf), with the survey's documents for that commit.
# Run in the sealed project.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
app=$(bash "$here/../../../stops-eval/fixture/loaf/adopt.sh")
sed -i.bak "s/@APP@/$app/g" docs/prd.md docs/spec.md docs/features/*.md
rm docs/*.bak docs/features/*.bak
git commit -qam "The survey of Loaf at $app"
