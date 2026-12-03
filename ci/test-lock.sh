#!/usr/bin/env bash
set -eu

# The tests-first lock. A commit whose body has `Tests: S-<n>` (or B-<n>) locks every file it adds
# or changes. A later commit in <base>..<head> that changes or deletes a locked file needs
# `Test-change: <id> <reason>` naming one of the stories that locked it. Locks are read from all
# of <head>'s history, so a story cannot change an earlier story's tests unannounced.
# A merge commit answers only for what it changes itself. When every side held the lock, a locked
# file must end as git's own merge of the two parents would leave it. When only some sides held
# it, the file must end exactly as one of those sides had it. Anything else (a conflict
# resolution, undoing a side's change, a mode change, any locked change in an octopus merge)
# needs its own Test-change line.
# The files that enforce the checks (this script and the CI workflows) are locked the same way from
# the commit that added them; a change to one needs `Kit-change: <reason>`, which the founder approves.

die() { printf "test-lock: %s\n" "$*" >&2; exit 1; }
[[ $# == 2 ]] || die "usage: ci/test-lock.sh <base> <head>"
base=$(git rev-parse --verify --end-of-options "$1^{commit}") || die "invalid base: $1"
head=$(git rev-parse --verify --end-of-options "$2^{commit}") || die "invalid head: $2"
paths=$(mktemp)
trap 'rm -f "$paths"' EXIT
count=0
status=0
tests_pattern="^Tests: ([SB]-[0-9]+)$"
change_pattern="^Test-change: ([SB]-[0-9]+)[[:blank:]]+[^[:space:]]"
kit_pattern="^Kit-change:[[:blank:]]+[^[:space:]]"
kit_files=(ci/test-lock.sh .github/workflows/pod.yml .github/workflows/pod-lock.yml)

is_ancestor() {
    local result=0
    git merge-base --is-ancestor "$1" "$2" || result=$?
    ((result < 2)) || die "cannot determine ancestry of $1 and $2"
    return "$result"
}

# Reads one commit's message into `locking` and `allowed`. Malformed lines are refused only in
# commits after base; older history is read as it is.
read_message() {
    local commit=$1 strict=$2 subject line
    locking=() allowed=()
    {
        IFS= read -r subject
        case $subject in
            *Tests:*|*Test-change:*|*Kit-change:*) ((strict == 0)) || die "$commit has Tests:, Test-change: or Kit-change: in the subject; use the commit body" ;;
        esac
        while IFS= read -r line; do
            if [[ $line =~ $tests_pattern ]]; then
                locking+=("${BASH_REMATCH[1]}")
            elif [[ $line == Tests:* ]]; then
                ((strict == 0)) || die "$commit has an invalid Tests: line: $line"
            elif [[ $line =~ $change_pattern ]]; then
                allowed+=("${BASH_REMATCH[1]}")
            elif [[ $line =~ $kit_pattern ]]; then
                allowed+=(kit)
            fi
        done
    } < <(git show -s --format="%s%n%b" "$commit")
}

# A file's mode and content in a commit or tree, or "none" when it is absent.
blob() {
    local entry
    entry=$(git ls-tree --full-tree "$1" -- "$2" | cut -f1)
    printf "%s" "${entry:-none}"
}

# 1. Every lock in head's history.
for commit in $(git rev-list --reverse --topo-order -E --grep="^Tests:" "$head"); do
    strict=1
    if is_ancestor "$commit" "$base"; then strict=0; fi
    read_message "$commit" "$strict"
    [[ -n ${locking[0]:-} ]] || continue
    if git rev-parse -q --verify "$commit^2" >/dev/null; then
        # A merge locks what it brings into its first parent.
        git diff --no-renames --diff-filter=ACMT --name-only -z "$commit^1" "$commit" -- >"$paths"
    else
        git diff-tree --root --no-commit-id --no-renames --diff-filter=ACMT --name-only -r -z "$commit" >"$paths"
    fi
    while IFS= read -r -d "" path; do
        for id in "${locking[@]}"; do
            locked_paths[count]=$path lock_ids[count]=$id lock_commits[count]=$commit
            ((strict == 0)) || printf "%s locks %q\n" "$id" "$path"
            count=$((count + 1))
        done
    done <"$paths"
done

# The enforcement files, locked from base whenever base has them. Base is trusted; the pull
# request's own history is not, so it never decides where these locks start.
for path in "${kit_files[@]}"; do
    [[ $(blob "$base" "$path") != none ]] || continue
    locked_paths[count]=$path lock_ids[count]=kit lock_commits[count]=$base
    count=$((count + 1))
done

# 2. Every commit after base: each locked file it changes from any parent.
check_paths() {
    local path index exception parent holders kept merged auto id
    local -a ids
    while IFS= read -r -d "" path; do
        merged=$(blob "$commit" "$path") auto=none
        [[ -z $auto_tree ]] || auto=$(blob "$auto_tree" "$path")
        ids=()
        for ((index=0; index<count; index++)); do
            [[ ${locked_paths[index]} == "$path" ]] || continue
            holders=0 kept=0
            for parent in "${parents[@]}"; do
                is_ancestor "${lock_commits[index]}" "$parent" || continue
                holders=$((holders + 1))
                [[ $(blob "$parent" "$path") != "$merged" ]] || kept=1
            done
            ((holders > 0)) || continue
            # Every side held the lock, so each side's commits answered for their own changes:
            # the merge must leave the file as git's own merge would. Otherwise the file must stay
            # exactly as a side that holds the lock had it.
            if ((holders == ${#parents[@]} && ${#parents[@]} > 1)); then
                [[ -z $auto_tree || $auto != "$merged" ]] || continue
            elif ((${#parents[@]} == 2 && kept == 1)); then
                continue
            fi
            ids+=("${lock_ids[index]}")
        done
        [[ -n ${ids[0]:-} ]] || continue
        for exception in "${allowed[@]+${allowed[@]}}"; do
            for id in "${ids[@]}"; do [[ $exception != "$id" ]] || continue 3; done
        done
        if [[ ${ids[0]} == kit ]]; then
            printf "test-lock: %s modified %q, a file that enforces the checks; requires Kit-change: <reason>\n" \
                "$commit" "$path" >&2
        else
            printf "test-lock: %s modified %q locked by %s; requires Test-change: <one of them> <reason>\n" \
                "$commit" "$path" "$(printf "%s\n" "${ids[@]}" | sort -u | paste -sd, - | sed 's/,/, /g')" >&2
        fi
        status=1
    done <"$paths"
}

for commit in $(git rev-list --reverse --topo-order "$base..$head"); do
    read_message "$commit" 1
    read -r -a parents <<<"$(git show -s --format=%P "$commit")"
    [[ -n ${parents[0]:-} ]] || continue
    auto_tree=""
    if (( ${#parents[@]} == 2 )); then
        result=0
        auto_tree=$(git merge-tree --write-tree --no-messages "${parents[0]}" "${parents[1]}" 2>/dev/null) || result=$?
        # Unrelated histories have no merge of their own; then every locked change needs a line.
        if ((result < 2)); then auto_tree=${auto_tree%%$'\n'*}; else auto_tree=""; fi
    fi
    for parent in "${parents[@]}"; do
        git diff --no-renames --name-only -z "$parent" "$commit" --
    done | sort -zu >"$paths"
    check_paths
done
exit "$status"
