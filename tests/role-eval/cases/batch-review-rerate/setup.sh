#!/usr/bin/env bash
# Builds branch batch/shelf on the fixture: STR-1's tests, its code, the review and QA reports with QA's six
# defects filed as backlog bugs (BUG-2 to BUG-7), then the founder's "Re-rate every open bug." in docs/prd.md.
# Run in the sealed project; it commits as that project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
git checkout -q -b batch/shelf
for n in 1 2 3 4; do
    git apply "$here/story/$n.diff"
    git add -A
    git commit -q -F "$here/story/$n.msg"
done
git checkout -q main
