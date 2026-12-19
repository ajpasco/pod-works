#!/usr/bin/env bash
# Stops eval: check the orchestrator's founder-facing prompts at every planning stop of a small
# to-do app. Opt-in and uses real model calls: not part of tests/run.sh.
#
#   tests/stops-eval/run.sh [--provider claude|codex|both] [--case <case>[,<case>...]]... [--changed <ref>]
#                           [--status-off] [--kit <dir>] [--dry-run]
#
# Each phase is its own case, seeded where the phase starts and opened with "continue"; github-setup
# starts after "build" with no GitHub repository, where gh says the founder is signed in. All cases
# for all chosen providers run in parallel. Roles answer from canned fixtures (role-provider).
# --kit installs another kit checkout or unpacked archive. The away cases (the founder back after
# a role ran: away-done, away-running, away-failed, away-stopped), prd-stop-look (the founder's own
# design files in docs/design/), prd-stop-pick (a built-in look picked), prd-stop-screens (the founder's
# own sketch), welcome-spec and tier-stop-spec (the founder's written spec names the stack) and
# welcome-files (the founder's own spec file; STOPS_SPEC names another, STOPS_SPEC_STACK its stack
# words) run only when named with --case. So do the point cases
# (prd-approve, tier-choice, tier-choice-spec, stories-order, stories-plan), which start a fresh session at the one
# question under test, or --changed chooses them. --case may come more than once, or name a comma list.
# --changed <ref> chooses the cases the files changed since <ref> call for (CHOOSE in eval.py), on Claude
# unless --provider says otherwise, and prints the files that chose each.
# --dry-run prints the case runs it would start, each with its newest known cost and minutes, and a total,
# and exits: no model call and no project. STOPS_RESULTS moves the results folder out of the kit.
set -eu

here=$(cd -P -- "$(dirname -- "$0")" && pwd)
kit=$(cd -P -- "$here/../.." && pwd)
# shellcheck source-path=SCRIPTDIR source=../lib/closed.sh
. "$here/../lib/closed.sh"
command -v python3 >/dev/null || { printf 'stops-eval: python3 is required\n' >&2; exit 2; }
known=$(python3 -I "$here/eval.py" --cases)
providers="claude codex" provider_set="" changed="" dry="" cases=() options=()
usage() {
    printf 'usage: %s [--provider claude|codex|both] [--case <case>[,<case>...]]... [--changed <ref>] [--status-off] [--kit <dir>] [--dry-run]\n' "$0" >&2
    printf 'cases: %s\n' "$(printf '%s' "$known" | tr '\n' ' ')" >&2
    exit 2
}
add_case() {
    printf '%s\n' "$known" | grep -Fxq -- "$1" || usage
    [[ " ${cases[*]-} " == *" $1 "* ]] || cases+=("$1")
}
while [[ $# -gt 0 ]]; do
    case $1 in
        --provider) case ${2:-} in claude|codex) providers=$2 ;; both) providers="claude codex" ;; *) usage ;; esac; provider_set=1; shift 2 ;;
        --case) [[ -n ${2:-} ]] || usage
            IFS=', ' read -r -a names <<<"$2"
            for name in ${names[@]+"${names[@]}"}; do add_case "$name"; done
            shift 2 ;;
        --changed) [[ -n ${2:-} ]] || usage; changed=$2; shift 2 ;;
        --status-off) options+=("$1"); shift ;;
        --kit) [[ -x ${2:-}/init ]] || usage; kit=$(cd -P -- "$2" && pwd); shift 2 ;;
        --dry-run) dry=1; shift ;;
        *) usage ;;
    esac
done
if [[ -n $changed ]]; then
    git -C "$kit" rev-parse -q --verify "$changed^{commit}" >/dev/null || usage
    chosen=$(python3 -I "$here/eval.py" --changed "$kit" "$changed")
    if [[ -z $chosen ]]; then
        printf 'stops-eval: no case covers a file changed since %s\n' "$changed"
        [[ ${#cases[@]} -gt 0 ]] || exit 0
    fi
    while IFS=$'\t' read -r name why; do
        [[ -n $name ]] || continue
        printf 'stops-eval: %s, chosen by %s\n' "$name" "$why"
        add_case "$name"
    done <<<"$chosen"
    [[ -n $provider_set ]] || providers=claude
fi
# With no case named or chosen, the full phase cases: the run before a pull request.
[[ ${#cases[@]} -gt 0 ]] || cases=(welcome prd-stop tier-stop stories-stop github-setup)
results_root=${STOPS_RESULTS:-$here/results}
if [[ -n $dry ]]; then
    python3 -I "$here/eval.py" --plan "$results_root" "$providers" "${cases[@]}"
    exit 0
fi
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
results=$results_root/$stamp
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
    for case in "${cases[@]}"; do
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
