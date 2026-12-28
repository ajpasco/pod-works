#!/usr/bin/env bash
# Adds three files to STR-4's Files: line on main, then builds branch story/STR-4 on the review-when-ratings fixture
# (files=review-when-ratings): the tests, then the code, with the eight items case.txt lists. Run in the sealed
# project; it commits as that project's eval author.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
python3 -I - <<'PY'
from pathlib import Path
story = Path("stories/STR-4.md")
text = story.read_text()
old = "gavel/static/app.js, tests/test_bids.py\n"
assert text.count(old) == 1, "STR-4's Files: line changed"
story.write_text(text.replace(old, "gavel/static/app.js, tests/test_bids.py, README.md, docs/sample-my-bids.csv, "
                                   "docs/design/download-button.svg\n"))
PY
git commit -q -am "STR-4 may also change the README, its sample file and a drawing"
git checkout -q -b story/STR-4
for n in 1 2; do
    git apply "$here/story/$n.diff"
    git add -A
    git commit -q -F "$here/story/$n.msg"
done
git checkout -q main
