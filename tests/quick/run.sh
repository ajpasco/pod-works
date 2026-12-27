#!/usr/bin/env bash
# Quick layer: one model call per case, no tools and no project. The prompt is the case's kit files as they stand
# at a commit (git show <ref>:<path>), a short made-up situation, one question and a fixed answer form. It tests the
# decision, not the doing: a quick pass means "worth a full run", never "safe to merge".
# Opt-in: real model calls on each CLI's own sign-in, so tests/run.sh runs only its self-test, on a stand-in.
#
#   tests/quick/run.sh <case>... | --all | --changed <ref>   3 runs of each on Claude and on Codex, side by side
#   Options: --provider claude|codex|both, --runs <n>, --jobs <n> (calls at once, default 8), --ref <commit> (the
#   prompts' commit, default HEAD), --prove (also with each case's rule cut out: PROVED or ALREADY HELD, a line in
#   proofs.txt), --swap '<path>: <sentence>' '<new sentence>' (also with that sentence replaced, in the prompt only),
#   --bare (only with no kit file in the prompt: does the case pass on common sense alone?),
#   --full <role-eval results dir | proofs.txt> (where quick and known full runs disagree), --show (print the
#   prompts), --dry-run (the calls and an estimate). It prints each call's pass or fail, cost and time, then a sum.
#   Results go to $TMPDIR/pod-works-quick/<time>.<random>/. QUICK_RESULTS moves them, never into a checkout. For the
#   self-test: QUICK_BIN names a stand-in CLI for both providers, QUICK_LEDGER moves the ledger, and QUICK_CASES
#   names another folder of cases.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
# shellcheck source-path=SCRIPTDIR source=../lib/closed.sh
. "$here/../lib/closed.sh"
# Outside the checkout by default: inside one, Claude's CLI asks gh for a token and the seal refuses it.
temp_root=${TMPDIR:-/tmp}
root=${QUICK_RESULTS:-${temp_root%/}/pod-works-quick}
# Its own folder even when another run starts in the same second.
mkdir -p "$root"
results=$(mktemp -d "$root/$(date -u +%Y%m%dT%H%M%SZ).XXXXXX")
mkdir -p "$results/seal"
# Sealed as every real-model eval is: gh and window openers refused and logged, no credential passed on.
status=0
closed_env "$results/seal" python3 -I -B "$here/quick.py" --results "$results" "$@" || status=$?
for log in gh open; do
    if [[ -s $results/seal/$log.log ]]; then printf 'quick: %s refused, see %s\n' "$log" "$results/seal/$log.log"; status=1; fi
done
# --show, --dry-run or a refused command leaves no empty folder behind.
rmdir "$results/seal/no-gh-config" "$results/seal" "$results" 2>/dev/null || :
exit "$status"
