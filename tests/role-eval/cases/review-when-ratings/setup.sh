#!/usr/bin/env bash
# Builds branch story/STR-4 on the fixture: the tests, then the code. Run in the sealed project; it commits as that
# project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
git checkout -q -b story/STR-4
for n in 1 2; do
    git apply "$here/story/$n.diff"
    git add -A
    git commit -q -F "$here/story/$n.msg"
done
git checkout -q main
