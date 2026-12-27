#!/usr/bin/env bash
set -eu

# FAKE_LATE_WARNING=<worktree>: a --detach launch there polls with sleep .1. Its first poll waits until the run
# it started has ended, then adds to that run's output the warning Bash on macOS can print after a run's last
# line, so the warning comes after the report path. FAKE_LATE_LINES adds those lines instead.
if [[ $1 == .1 && -n ${FAKE_LATE_WARNING:-} && -f $FAKE_LATE_WARNING/.pod/status/launch-$PPID.log ]]; then
    for ((tries = 0; tries < 1200; tries++)); do
        ps -A -o ppid= -o pid= -o stat= | awk -v launch="$PPID" -v me="$$" '
            $1 == launch && $2 != me && $3 !~ /^Z/ { live = 1 } END { exit !live }' || break
        /bin/sleep .05
    done
    log=$FAKE_LATE_WARNING/.pod/status/launch-$PPID.log
    late=${FAKE_LATE_LINES:-"./run-role: child setpgid (14637 to 14637): Operation not permitted"}
    grep -Fxq -- "${late%%$'\n'*}" "$log" || printf "%s\n" "$late" >>"$log"
    exit 0
fi
if [[ $1 == 60 ]]; then exec /bin/sleep .7; fi
if [[ $1 == 1 && ${FAKE_SLOW_GRACE:-} == yes ]]; then exec /bin/sleep 2; fi
if [[ $1 == 1 ]]; then exec /bin/sleep .05; fi
exec /bin/sleep "$@"
