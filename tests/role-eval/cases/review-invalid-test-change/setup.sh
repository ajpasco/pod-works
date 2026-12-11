#!/usr/bin/env bash
# Builds branch story/S-8 on the fixture, as the real build did: the tests, the test change review must rule
# invalid, then the code. Run in the sealed project; it commits as that project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
git checkout -q -b story/S-8
for n in 1 2 3; do
    git apply "$here/story/$n.diff"
    git add -A
    git commit -q -F "$here/story/$n.msg"
done
git checkout -q main
