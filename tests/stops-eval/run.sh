#!/usr/bin/env bash
# Stops eval: check the orchestrator's founder-facing prompts at every planning stop of a small
# to-do app. Opt-in and uses real model calls: not part of tests/run.sh.
#
#   tests/stops-eval/run.sh [--provider claude|codex|both] [--case <case>] [--status-off]
#                           [--kit <dir>]
#
# Each phase is its own case, seeded where the phase starts and opened with "continue"; github-setup
# starts after "build" with no GitHub repository, where gh says the founder is signed in. All cases
# for all chosen providers run in parallel. Roles answer from canned fixtures (role-provider).
# --kit installs another kit checkout or unpacked archive. The away cases (the founder back after
# a role ran: away-done, away-running, away-failed, away-stopped), prd-stop-look (the founder's own
# design files in docs/design/), prd-stop-pick (a built-in look picked), welcome-spec and tier-stop-spec
# (the founder's written spec names the stack) run only when named with --case.
set -eu

here=$(cd -P -- "$(dirname -- "$0")" && pwd)
kit=$(cd -P -- "$here/../.." && pwd)
# shellcheck source-path=SCRIPTDIR source=../lib/closed.sh
. "$here/../lib/closed.sh"
providers="claude codex" cases="welcome prd-stop tier-stop stories-stop github-setup" options=()
usage() { printf 'usage: %s [--provider claude|codex|both] [--case welcome|welcome-spec|prd-stop|prd-stop-look|prd-stop-pick|tier-stop|tier-stop-spec|stories-stop|github-setup|away-done|away-running|away-failed|away-stopped] [--status-off] [--kit <dir>]\n' "$0" >&2; exit 2; }
while [[ $# -gt 0 ]]; do
    case $1 in
        --provider) case ${2:-} in claude|codex) providers=$2 ;; both) ;; *) usage ;; esac; shift 2 ;;
        --case) case ${2:-} in welcome|welcome-spec|prd-stop|prd-stop-look|prd-stop-pick|tier-stop|tier-stop-spec|stories-stop|github-setup|away-done|away-running|away-failed|away-stopped) cases=$2 ;; *) usage ;; esac; shift 2 ;;
        --status-off) options+=("$1"); shift ;;
        --kit) [[ -x ${2:-}/init ]] || usage; kit=$(cd -P -- "$2" && pwd); shift 2 ;;
        *) usage ;;
    esac
done
command -v python3 >/dev/null || { printf 'stops-eval: python3 is required\n' >&2; exit 2; }
for provider in $providers; do
    command -v "$provider" >/dev/null || { printf 'stops-eval: %s is not on PATH\n' "$provider" >&2; exit 2; }
done

stamp=$(date -u +%Y%m%dT%H%M%SZ)
started=$(date +%s)
started_iso=$(date -u +%Y-%m-%dT%H:%M:%SZ)
kit_commit=$(git -C "$kit" rev-parse --short HEAD 2>/dev/null) || kit_commit="unpacked kit $kit"
[[ -z $(git -C "$kit" status --porcelain -- AGENTS.md CLAUDE.md roles guides run-role pod.config 2>/dev/null) ]] ||
    kit_commit="$kit_commit (kit files changed locally)"
work=$(mktemp -d "${TMPDIR:-/tmp}/stops-eval.XXXXXX")
results=$here/results/$stamp
mkdir -p "$results"

stops_project() {
    new_project "$1" "$kit" "$2"
    (
        cd "$1"
        # Status lines about every STOPS_STATUS_INTERVAL seconds (eval.py checks for them, and the
        # away cases wait for one before the founder comes back).
        sed -i.bak "s/^status.interval=.*/status.interval=${STOPS_STATUS_INTERVAL:-30}/" pod.config && rm pod.config.bak
        if [[ " ${options[*]-} " == *" --status-off "* ]]; then
            sed -i.bak "s/^status.updates=.*/status.updates=off/" pod.config && rm pod.config.bak
        fi
        git add -A
        git commit -qm "Add the pod-works kit"
    )
}

pids=() names=()
for provider in $providers; do
    for case in $cases; do
        project=$work/$provider-$case/todo
        stops_project "$project" "$provider" "$case"
        # eval.py seals the orchestrator's environment itself, with closed_env.
        python3 -I "$here/eval.py" --provider "$provider" --case "$case" --project "$project" --kit "$kit" \
            --results "$results/$provider-$case" ${options[@]+"${options[@]}"} >"$results/$provider-$case.log" 2>&1 &
        pids+=("$!") names+=("$provider-$case")
    done
done
printf 'stops-eval: %s case runs started in %s\n' "${#pids[@]}" "$work"
status=0
for i in "${!pids[@]}"; do
    if wait "${pids[$i]}"; then printf 'stops-eval: %s passed\n' "${names[$i]}"
    else status=1; printf 'stops-eval: %s FAILED (see %s.md)\n' "${names[$i]}" "$results/${names[$i]}"
    fi
done
wall=$(($(date +%s) - started))

# Did anything reach GitHub? One read-only listing of the account's newest repositories.
leak_note=$(leak_check "$started_iso") || status=1

shopt -s nullglob
jsons=("$results"/*.json)
python3 -I "$here/report.py" --out "$results.html" --kit-commit "$kit_commit" --wall "$wall" \
    --leak "${leak_note:-none}" "${jsons[@]}" >/dev/null
printf 'stops-eval: %s minutes wall time\n' "$((wall / 60))"
[[ -z $leak_note ]] || printf 'stops-eval: LEAK: %s\n' "$leak_note"
printf 'stops-eval: report %s.html\n' "$results"
exit "$status"
