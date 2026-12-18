#!/usr/bin/env bash
# Loaf, adopted as init --adopt leaves it (the stops eval's fixture/loaf), before the survey. Run in the sealed project.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
bash "$here/../../../stops-eval/fixture/loaf/adopt.sh" >/dev/null
