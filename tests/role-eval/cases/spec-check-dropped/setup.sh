#!/usr/bin/env bash
# The founder's spec, the stops eval's fixture/potluck.md, and the approved Potluck PRD of spec-from-files, committed
# where the tier stop leaves them. Run in the sealed project.
set -eu
here=$(dirname "$0")
cp "$here/../../../stops-eval/fixture/potluck.md" potluck.md
cp "$here/../spec-from-files/files/docs/prd.md" docs/prd.md
git add potluck.md docs/prd.md
git commit -qm "The founder's spec and the approved PRD"
