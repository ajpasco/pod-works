#!/usr/bin/env bash
set -eu

# The tests-first lock. A commit whose body has `Tests: S-<n>` (or B-<n>) locks every file it adds
# or changes. A later commit in <base>..<head> that changes or deletes a locked file needs
# `Test-change: <id> <reason>` naming one of the stories that locked it. Locks are read from all
# of <head>'s history, so a story cannot change an earlier story's tests unannounced.
# A merge commit answers only for what it changes itself: taking a file as another parent had it
# is fine when that parent also holds the lock, because that parent's own commits answer for it.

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
            *Tests:*|*Test-change:*) ((strict == 0)) || die "$commit has Tests: or Test-change: in the subject; use the commit body" ;;
        esac
        while IFS= read -r line; do
            if [[ $line =~ $tests_pattern ]]; then
                locking+=("${BASH_REMATCH[1]}")
            elif [[ $line == Tests:* ]]; then
                ((strict == 0)) || die "$commit has an invalid Tests: line: $line"
            elif [[ $line =~ $change_pattern ]]; then
                allowed+=("${BASH_REMATCH[1]}")
            fi
        done
    } < <(git show -s --format="%s%n%b" "$commit")
}

blob() { git rev-parse --verify -q "$1:$2" 2>/dev/null || printf none; }

# 1. Every lock in head's history.
for commit in $(git rev-list --reverse --topo-order -E --grep="^Tests:" "$head"); do
    strict=1
    if is_ancestor "$commit" "$base"; then strict=0; fi
    read_message "$commit" "$strict"
    [[ -n ${locking[0]:-} ]] || continue
    git diff-tree --root --cc --no-commit-id --no-renames --diff-filter=ACMT --name-only -r -z "$commit" >"$paths"
    while IFS= read -r -d "" path; do
        for id in "${locking[@]}"; do
            locked_paths[count]=$path lock_ids[count]=$id lock_commits[count]=$commit
            ((strict == 0)) || printf "%s locks %q\n" "$id" "$path"
            count=$((count + 1))
        done
    done <"$paths"
done

# 2. Every commit after base: each locked file it changes, compared with each parent.
check_paths() {
    local parent=$1 path index exception other sanctioned merged_blob id
    local -a ids
    while IFS= read -r -d "" path; do
        ids=()
        for ((index=0; index<count; index++)); do
            [[ ${locked_paths[index]} == "$path" ]] || continue
            is_ancestor "${lock_commits[index]}" "$parent" || continue
            if [[ -n ${others[0]:-} ]]; then
                sanctioned=0 merged_blob=$(blob "$commit" "$path")
                for other in "${others[@]}"; do
                    if [[ $(blob "$other" "$path") == "$merged_blob" ]] && is_ancestor "${lock_commits[index]}" "$other"; then
                        sanctioned=1
                    fi
                done
                ((sanctioned == 0)) || continue
            fi
            ids+=("${lock_ids[index]}")
        done
        [[ -n ${ids[0]:-} ]] || continue
        for exception in "${allowed[@]+${allowed[@]}}"; do
            for id in "${ids[@]}"; do [[ $exception != "$id" ]] || continue 3; done
        done
        printf "test-lock: %s modified %q locked by %s; requires Test-change: <one of them> <reason>\n" \
            "$commit" "$path" "$(printf "%s\n" "${ids[@]}" | sort -u | paste -sd, - | sed 's/,/, /g')" >&2
        status=1
    done <"$paths"
}

for commit in $(git rev-list --reverse --topo-order "$base..$head"); do
    read_message "$commit" 1
    read -r -a parents <<<"$(git show -s --format=%P "$commit")"
    [[ -n ${parents[0]:-} ]] || continue
    for parent in "${parents[@]}"; do
        others=()
        for other in "${parents[@]}"; do [[ $other == "$parent" ]] || others+=("$other"); done
        git diff --no-renames --name-only -z "$parent" "$commit" -- >"$paths"
        check_paths "$parent"
    done
done
exit "$status"
