#!/usr/bin/env bash
# Role evals: one real role, alone, on a frozen fixture holding one known fault, graded by a script.
# Opt-in: real model calls on the CLI's own sign-in, so tests/run.sh never runs it.
#
#   tests/role-eval/run.sh <case>... | --all | --changed <ref>   once each; a fail earns two more runs
#   tests/role-eval/run.sh --prove <case> --before <ref>        3 runs on the old kit, 3 on this one, a ledger line
#   tests/role-eval/run.sh --regrade <results dir>              grade saved runs again, no model calls
#   Options: --provider claude|codex (default claude), --cap <usd> (default 10), --dry-run (estimate only),
#   --once (one run per case; a fail is not repeated).
#   For the free self-test in tests/run.sh: ROLE_EVAL_BIN names a stand-in provider CLI (bin.<provider>),
#   ROLE_EVAL_RESULTS and ROLE_EVAL_LEDGER move the results and the ledger out of the kit.
#   ROLE_EVAL_CASES names a folder of cases to use in place of cases/, such as local ones kept out of the kit.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
kit=$(cd -P -- "$here/../.." && pwd)
case_dir=$(cd -P -- "${ROLE_EVAL_CASES:-$here/cases}" 2>/dev/null && pwd) ||
    { printf 'role-eval: no cases folder %s\n' "${ROLE_EVAL_CASES:-$here/cases}" >&2; exit 2; }
# shellcheck source-path=SCRIPTDIR source=../lib/closed.sh
. "$here/../lib/closed.sh"
provider=claude cap=10 before="" prove="" regrade="" dry="" once="" cases=()
usage() { printf 'usage: %s <case>... | --all | --changed <ref> | --prove <case> --before <ref> | --regrade <dir> [--provider claude|codex] [--cap <usd>] [--dry-run] [--once]\n' "$0" >&2; exit 2; }
grade() { python3 -I "$here/grade.py" "$@"; }
value() { sed -n "s/^$1=//p" "$case_dir/$2/case.txt" | head -n 1; }
add() { awk -v a="$1" -v b="$2" 'BEGIN { print a + b }'; }
# limited <kit dir> <case>: only read and write roles run here. A role with full access runs Claude with
# permissions off and connectors on (run-role, sandbox full).
limited() {
    local sandbox
    if [[ -n $(value stops "$2") ]]; then return 0; fi
    sandbox=$(sed -n "s/^role\.$(value role "$2")=//p" "$1/pod.config" | awk '{ print $3; exit }')
    [[ $sandbox == read || $sandbox == write ]] ||
        { printf 'role-eval: refusing %s: %s is not a read or write role in %s\n' "$2" "$(value role "$2")" "$1" >&2; exit 2; }
}
while [[ $# -gt 0 ]]; do
    case $1 in
        --provider) [[ ${2:-} == claude || ${2:-} == codex ]] || usage; provider=$2; shift 2 ;;
        --cap) [[ ${2:-} =~ ^[0-9]+([.][0-9]+)?$ ]] || usage; cap=$2; shift 2 ;;
        --before) [[ -n ${2:-} ]] || usage; before=$2; shift 2 ;;
        --prove) [[ -n ${2:-} ]] || usage; prove=$2; cases+=("$2"); shift 2 ;;
        --regrade) [[ -d ${2:-} ]] || usage; regrade=$2; shift 2 ;;
        --all) for dir in "$case_dir"/*/; do dir=${dir%/}; cases+=("${dir##*/}"); done; shift ;;
        --changed) git -C "$kit" rev-parse -q --verify "${2:-}^{commit}" >/dev/null || usage
            while IFS= read -r name; do [[ -z $name ]] || cases+=("$name"); done < <(grade changed "$kit" "$2" "$case_dir")
            [[ ${#cases[@]} -gt 0 ]] || { printf 'role-eval: no case proves a sentence changed since %s\n' "$2"; exit 0; }; shift 2 ;;
        --dry-run) dry=1; shift ;;
        --once) once=1; shift ;;
        -*) usage ;;
        *) cases+=("$1"); shift ;;
    esac
done
status=0
if [[ -n $regrade ]]; then
    for dir in "$regrade"/*/; do
        dir=${dir%/} rc=0
        [[ -f $dir/case ]] || continue
        grade run "$case_dir/$(cat "$dir/case")" "$dir" || rc=$?
        if [[ $rc == 1 || $rc == 5 ]]; then status=1; fi
    done
    exit "$status"
fi
[[ ${#cases[@]} -gt 0 && ( -z $prove || ( -n $before && ${#cases[@]} == 1 && -z $once ) ) ]] || usage
estimate=0
for case in "${cases[@]}"; do
    [[ $case =~ ^[a-z0-9-]+$ && -f $case_dir/$case/case.txt ]] || { printf 'role-eval: no case %s\n' "$case" >&2; exit 2; }
    limited "$kit" "$case"
    # The stops eval drives the real orchestrator; a stand-in CLI cannot stand in for it.
    if [[ -n ${ROLE_EVAL_BIN:-} && -n $(value stops "$case") ]]; then
        printf 'role-eval: refusing %s with a stand-in: it runs the real stops eval\n' "$case" >&2; exit 2
    fi
    estimate=$(add "$estimate" "$(awk -v d="$(value dearest "$case")" -v n="${prove:+6}" 'BEGIN { print d * (n ? n : 1) }')")
done
repeats=", and a fail adds two runs"
[[ -z $prove && -z $once ]] || repeats=""
printf 'role-eval: %s on %s; estimate $%s from the dearest recorded runs%s; cap $%s\n' \
    "${cases[*]}" "$provider" "$estimate" "$repeats" "$cap"
if [[ -n $prove ]] && awk -v e="$estimate" -v c="$cap" 'BEGIN { exit !(e > c) }'; then
    printf 'role-eval: a proof needs all six runs; raise --cap to %s or more\n' "$estimate" >&2; exit 2
fi
work=$(mktemp -d "${TMPDIR:-/tmp}/role-eval.XXXXXX")
trap 'rm -rf "$work"' EXIT
if [[ -n $before ]]; then
    old=$(git -C "$kit" rev-parse -q --verify --short "$before^{commit}") || usage
    mkdir "$work/old-kit" && git -C "$kit" archive "$old" | tar -x -C "$work/old-kit"
    [[ -z $prove ]] || limited "$work/old-kit" "$prove"
    # A stand-in is exempt: CI's shallow clone has only HEAD to compare with.
    if [[ -n $prove && -z ${ROLE_EVAL_BIN:-} ]] && ! grade proves "$work/old-kit" "$case_dir" | grep -q "^$prove: "; then
        printf 'role-eval: %s already says every sentence %s proves; pick a --before from before the wording change\n' "$before" "$prove" >&2; exit 2
    fi
fi
[[ -z $dry ]] || exit 0
# A Codex role gets no login shell, which would put the system's folders ahead of the seal's stand-ins,
# as the stops eval does: run-role reads no Codex config, so a wrapper passes the setting.
role_bin=${ROLE_EVAL_BIN:-}
if [[ $provider == codex && -z $role_bin ]]; then
    real=$(type -P codex) || { printf 'role-eval: codex is not on PATH\n' >&2; exit 2; }
    role_bin=$work/codex
    printf '#!/usr/bin/env bash\nexec %q -c allow_login_shell=false "$@"\n' "$real" >"$role_bin"
    chmod +x "$role_bin"
fi
results=${ROLE_EVAL_RESULTS:-$here/results}/$(date -u +%Y%m%dT%H%M%SZ)
started_iso=$(date -u +%Y-%m-%dT%H:%M:%SZ)
new=$(git -C "$kit" rev-parse --short HEAD)
[[ -z $(git -C "$kit" status --porcelain -- AGENTS.md CLAUDE.md roles guides run-role pod.config) ]] || new="$new+local"
spent=0 runs=0 stop=""

# fresh_shots <project>: a case's saved screenshots stand for a current render of its mockup, but cp -R copies
# .pod/ before docs/, and run-role counts no PNG that is not newer than the mockup and its design files. Touch
# them a second later, so even a coarse clock puts them after the copy.
fresh_shots() {
    [[ -n $(find "$1/.pod/screenshots" -name '*.png' -print -quit 2>/dev/null) ]] || return 0
    sleep 1
    find "$1/.pod/screenshots" -name '*.png' -exec touch {} +
}

# run_one <case> <kit dir> <label>: one run in a sealed throwaway project; sets rc to grade's exit, 6 at the cap.
run_one() {
    local case=$1 from=$2 dir=$results/$1-$3 project=$work/$1-$3/project at="" launcher role story files stops cost
    rc=6
    if awk -v s="$spent" -v d="$(value dearest "$case")" -v c="$cap" 'BEGIN { exit !(s + d > c) }'; then
        printf 'role-eval: stopped before %s %s: $%s spent and $%s more passes the $%s cap\n' "$case" "$3" "$spent" "$(value dearest "$case")" "$cap"
        stop=1; return
    fi
    mkdir -p "$dir" && printf '%s\n' "$case" >"$dir/case"
    runs=$((runs + 1)) stops=$(value stops "$case")
    if [[ -n $stops ]]; then
        "$kit/tests/stops-eval/run.sh" --provider "$provider" --case "$stops" --kit "$from" >"$dir/stdout" 2>"$dir/stderr" || :
        cp "$(sed -n 's/^stops-eval: report \(.*\)\.html$/\1/p' "$dir/stdout")/$provider-$stops.json" "$dir/stops.json" 2>/dev/null || :
    else
        role=$(value role "$case") story=$(value story "$case") files=$(value files "$case")
        new_project "$project" "$from" "$provider"
        sed -i.bak -E "s/^(role\.$role=[a-z]+ [a-z]+ [a-z]+) [0-9]+/\1 $(value minutes "$case")/" "$project/pod.config"
        rm "$project/pod.config.bak"
        [[ -z $role_bin ]] || printf 'bin.%s=%s\n' "$provider" "$role_bin" >>"$project/pod.config"
        cp -R "$case_dir/${files:-$case}/files/." "$project/"
        fresh_shots "$project"
        git -C "$project" add -A && git -C "$project" commit -qm "The kit and the $case fixture"
        if [[ -f $case_dir/$case/setup.sh ]]; then (cd "$project" && closed_env "$work" bash "$case_dir/$case/setup.sh"); fi
        at=$project launcher=$project
        if [[ -n $(value branch "$case") ]]; then at=$work/$case-$3/branch; git -C "$project" worktree add -q "$at" "$(value branch "$case")"; fi
        # A story role launches from main; batch-review only from the batch worktree it reviews.
        if [[ $(value branch "$case") == batch/* ]]; then launcher=$at; fi
        (cd "$at" && closed_env "$work" "$launcher/run-role" "$role" "$story" --base main --provider "$provider") >"$dir/stdout" 2>"$dir/stderr" || :
    fi
    rc=0
    grade run "$case_dir/$case" "$dir" "$at" || rc=$?
    cost=$(sed -n 's/^ "cost_usd": \([0-9.]*\).*/\1/p' "$dir/result.json")
    # A run whose cost is unknown counts as the dearest one.
    awk -v c="${cost:-0}" 'BEGIN { exit !(c > 0) }' || cost=$(value dearest "$case")
    spent=$(add "$spent" "$cost")
    if [[ $rc == 4 ]]; then printf 'role-eval: usage limit; stopping the whole run\n'; stop=1; fi
}

for case in "${cases[@]}"; do
    [[ -z $stop ]] || break
    if [[ -n $prove ]]; then
        b=0 a=0 graded=0
        for n in 1 2 3; do
            for side in before after; do
                if [[ $side == before ]]; then run_one "$case" "$work/old-kit" "before-$n"; else run_one "$case" "$kit" "after-$n"; fi
                case $rc in 0|5) if [[ $side == before ]]; then b=$((b + 1)); else a=$((a + 1)); fi ;; 1|2) ;; *) break 2 ;; esac
                graded=$((graded + 1))
            done
        done
        if ((graded < 6)); then printf 'role-eval: %s NO RESULT after %s graded runs; no ledger line\n' "$case" "$graded"; status=1; continue; fi
        verdict=$(grade verdict "$b" "$a")
        model=$(sed -n 's/^ "model": "\(.*\)",$/\1/p' "$results/$case-after-3/result.json")
        if [[ -n ${ROLE_EVAL_BIN:-} ]]; then cli=stand-in; else cli=$({ "$provider" --version 2>/dev/null || echo unknown; } | head -n 1); fi
        line="$(date +%F)  $case  $provider $model  cli $cli  old $old  new $new  before $b/3  after $a/3  $verdict  \$$spent"
        printf '%s\n' "$line" | tee -a "${ROLE_EVAL_LEDGER:-$here/proofs.txt}"
    else
        p=0 f=0 tries="1 2 3"
        [[ -z $once ]] || tries=1
        for n in $tries; do
            run_one "$case" "$kit" "run-$n"
            case $rc in 0) p=$((p + 1)) ;; 1) f=$((f + 1)) ;; *) break ;; esac
            ((f == 1 && p < 2)) || break
        done
        case $rc in
            2) printf 'role-eval: %s XFAIL (expected; not counted)\n' "$case" ;;
            3|4|6) printf 'role-eval: %s NO RESULT\n' "$case"; ((status)) || status=3 ;;
            5) printf 'role-eval: %s passed but is marked expected to fail: remove the mark\n' "$case"; status=1 ;;
            *) if ((f >= 2)) || [[ -n $once && $f == 1 ]]; then printf 'role-eval: %s FAIL (%s of %s runs)\n' "$case" "$f" "$((p + f))"; status=1
               else printf 'role-eval: %s PASS\n' "$case"; fi ;;
        esac
    fi
done
if ((runs)); then
    leak=$(leak_check "$started_iso") || { printf 'role-eval: LEAK: %s\n' "$leak"; status=1; }
    if [[ -s $work/gh.log ]]; then cp "$work/gh.log" "$results/gh-refused.log"; printf 'role-eval: gh refused, see %s\n' "$results/gh-refused.log"; fi
    if [[ -s $work/open.log ]]; then cp "$work/open.log" "$results/open-refused.log"; printf 'role-eval: a window opener refused, see %s\n' "$results/open-refused.log"; fi
    shopt -s nullglob
    records=("$results"/*/result.json)
    if ((${#records[@]})); then
        python3 -I "$kit/tests/stops-eval/report.py" --out "$results.html" --kit-commit "$new" --leak "${leak:-none}" \
            "${records[@]}" >/dev/null
    fi
    printf 'role-eval: spent $%s; results in %s\n' "$spent" "$results"
fi
exit "$status"
