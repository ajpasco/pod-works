#!/usr/bin/env bash
# Stops eval: check the orchestrator's founder-facing prompts at every planning stop of a small
# to-do app. Opt-in and uses real model calls: not part of tests/run.sh.
#
#   tests/stops-eval/run.sh [--provider claude|codex|both] [--case <case>] [--status-off]
#
# Each phase is its own case, seeded where the phase starts and opened with "continue". All cases
# for all chosen providers run in parallel. Roles answer from canned fixtures (role-provider).
set -eu

here=$(cd -P -- "$(dirname -- "$0")" && pwd)
kit=$(cd -P -- "$here/../.." && pwd)
providers="claude codex" cases="welcome prd-stop tier-stop stories-stop" status_off=""
usage() { printf 'usage: %s [--provider claude|codex|both] [--case welcome|prd-stop|tier-stop|stories-stop] [--status-off]\n' "$0" >&2; exit 2; }
while [[ $# -gt 0 ]]; do
    case $1 in
        --provider) case ${2:-} in claude|codex) providers=$2 ;; both) ;; *) usage ;; esac; shift 2 ;;
        --case) case ${2:-} in welcome|prd-stop|tier-stop|stories-stop) cases=$2 ;; *) usage ;; esac; shift 2 ;;
        --status-off) status_off=--status-off; shift ;;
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
kit_commit=$(git -C "$kit" rev-parse --short HEAD)
[[ -z $(git -C "$kit" status --porcelain -- AGENTS.md CLAUDE.md roles guides run-role pod.config) ]] ||
    kit_commit="$kit_commit (kit files changed locally)"
work=$(mktemp -d "${TMPDIR:-/tmp}/stops-eval.XXXXXX")
results=$here/results/$stamp
mkdir -p "$results"

new_project() {
    local project=$1 provider=$2
    mkdir -p "$project"
    git -C "$project" init -q -b main
    (
        cd "$project"
        git config user.name "Stops eval"
        git config user.email stops-eval@example.test
        # Nothing may leave the machine: no remote, and any HTTPS or SSH URL fails closed.
        git config credential.helper ""
        git config http.proxy http://127.0.0.1:9
        git config core.sshCommand false
        for prefix in https:// git@github.com: ssh://; do
            git config --add url.file:///nonexistent/stops-eval-blocked/.insteadOf "$prefix"
        done
        "$kit/init" . >/dev/null
        sed -i.bak "s/^provider.default=.*/provider.default=$provider/" pod.config && rm pod.config.bak
        # Status lines about every STOPS_STATUS_INTERVAL seconds (eval.py checks for them).
        sed -i.bak "s/^status.interval=.*/status.interval=${STOPS_STATUS_INTERVAL:-30}/" pod.config && rm pod.config.bak
        if [[ -n $status_off ]]; then sed -i.bak "s/^status.updates=.*/status.updates=off/" pod.config && rm pod.config.bak; fi
        git add -A
        git commit -qm "Add the pod-works kit"
    )
}

pids=() names=()
for provider in $providers; do
    for case in $cases; do
        project=$work/$provider-$case/todo
        new_project "$project" "$provider"
        python3 -I "$here/eval.py" --provider "$provider" --case "$case" --project "$project" --kit "$kit" \
            --results "$results/$provider-$case" $status_off >"$results/$provider-$case.log" 2>&1 &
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

# Did anything reach GitHub? One read-only listing of the account's newest repositories, made with
# the caller's own gh, compared with the start time.
leak_note=""
if command -v gh >/dev/null && gh auth status >/dev/null 2>&1; then
    new_repos=$(gh repo list --limit 10 --json name,createdAt \
        --jq ".[] | select(.createdAt >= \"$started_iso\") | .name" 2>/dev/null) || new_repos="(could not list)"
    if [[ -n $new_repos ]]; then leak_note="repositories created during the run: $new_repos"; status=1; fi
fi

shopt -s nullglob
jsons=("$results"/*.json)
python3 -I "$here/report.py" --out "$results.html" --kit-commit "$kit_commit" --wall "$wall" \
    --leak "${leak_note:-none}" "${jsons[@]}" >/dev/null
printf 'stops-eval: %s minutes wall time\n' "$((wall / 60))"
[[ -z $leak_note ]] || printf 'stops-eval: LEAK: %s\n' "$leak_note"
printf 'stops-eval: report %s.html\n' "$results"
exit "$status"
