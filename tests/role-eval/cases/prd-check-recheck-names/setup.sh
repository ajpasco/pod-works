#!/usr/bin/env bash
# The earlier round's reports, as prd-check-recheck has them: prd-check's real findings on the fixture before its
# fix round (prd-check-screenshots, this kit, 2026-12-12) and the prd report of that fix round.
cp "$(dirname -- "$0")"/reports/*.md .pod/reports/
git add .pod/reports
git commit -qm "The first round's prd-check and prd reports"
