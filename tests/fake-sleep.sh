#!/usr/bin/env bash
set -eu

if [[ $1 == 60 ]]; then exec /bin/sleep .7; fi
if [[ $1 == 1 && ${FAKE_SLOW_GRACE:-} == yes ]]; then exec /bin/sleep 2; fi
if [[ $1 == 1 ]]; then exec /bin/sleep .05; fi
exec /bin/sleep "$@"
