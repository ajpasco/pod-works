#!/usr/bin/env bash
# The founder's spec, the stops eval's fixture/potluck.md, in the project root and committed, where the welcome leaves
# it. Run in the sealed project.
set -eu
cp "$(dirname "$0")/../../../stops-eval/fixture/potluck.md" potluck.md
git add potluck.md
git commit -qm "The founder's spec"
