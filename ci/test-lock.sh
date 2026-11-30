#!/usr/bin/env bash
set -eu

die() { printf "test-lock: %s\n" "$*" >&2; exit 1; }
[[ $# == 2 ]] || die "usage: ci/test-lock.sh <base> <head>"
base=$(git rev-parse --verify --end-of-options "$1^{commit}") || die "invalid base: $1"
head=$(git rev-parse --verify --end-of-options "$2^{commit}") || die "invalid head: $2"
commits=$(git rev-list --reverse --topo-order "$base..$head")
paths=$(mktemp)
trap 'rm -f "$paths"' EXIT
count=0
status=0
tests_pattern="^Tests: ([SB]-[0-9]+)$"
change_pattern="^Test-change: ([SB]-[0-9]+)[[:blank:]]+[^[:space:]]"

check_paths() {
    local ancestor=$1 path index id exception
    while IFS= read -r -d "" path; do
        for ((index=0; index<count; index++)); do
            [[ ${locked_paths[index]} == "$path" ]] || continue
            if git merge-base --is-ancestor "${lock_commits[index]}" "$ancestor"; then
                id=${lock_ids[index]}
                for exception in "${allowed[@]+${allowed[@]}}"; do
                    [[ $exception != "$id" ]] || continue 2
                done
                printf "test-lock: %s modified %q locked by %s; requires Test-change: %s <reason>\n" \
                    "$commit" "$path" "$id" "$id" >&2
                status=1
            else
                [[ $? == 1 ]] || die "cannot determine lock ancestry for $ancestor"
            fi
        done
    done <"$paths"
}

for commit in $commits; do
    locking=() allowed=()
    message=$(git show -s --format="%s%n%b" "$commit")
    {
        IFS= read -r subject
        case $subject in
            *Tests:*|*Test-change:*) die "$commit has Tests: or Test-change: in the subject; use the commit body" ;;
        esac
        while IFS= read -r line; do
            if [[ $line =~ $tests_pattern ]]; then
                locking+=("${BASH_REMATCH[1]}")
            elif [[ $line == Tests:* ]]; then
                die "$commit has an invalid Tests: line: $line"
            elif [[ $line =~ $change_pattern ]]; then
                allowed+=("${BASH_REMATCH[1]}")
            fi
        done
    } < <(printf "%s\n" "$message")

    parents=$(git show -s --format=%P "$commit")
    if [[ $parents == *" "* ]]; then
        for parent in $parents; do
            git diff --no-renames --name-only -z "$parent" "$commit" -- >"$paths"
            check_paths "$parent"
        done
    else
        git diff-tree --root --no-commit-id --no-renames --name-only -r -z "$commit" >"$paths"
        check_paths "$commit"
    fi
    if [[ -n ${locking[0]:-} ]]; then
        git diff-tree --root --cc --no-commit-id --no-renames --diff-filter=ACMT --name-only -r -z "$commit" >"$paths"
        while IFS= read -r -d "" path; do
            for id in "${locking[@]}"; do
                locked_paths[count]=$path lock_ids[count]=$id lock_commits[count]=$commit
                printf "%s locks %q\n" "$id" "$path"
                count=$((count + 1))
            done
        done <"$paths"
    fi
done
exit "$status"
