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
# Kit paths have their own pull request policy. BASE_REF and HEAD_REF come from the pull request
# metadata, and origin/main comes from the base repository. A Kit-change line records intent.

die() { printf "test-lock: %s\n" "$*" >&2; exit 1; }
kit_files=(AGENTS.md CLAUDE.md roles guides run-role release hooks ci
    .github/workflows/pod.yml .github/workflows/pod-lock.yml pod.config)
if [[ $# == 1 && $1 == --kit-paths ]]; then
    printf "%s\n" "${kit_files[@]}"
    exit 0
fi
[[ $# == 2 ]] || die "usage: ci/test-lock.sh <base> <head> | --kit-paths"
base=$(git rev-parse --verify --end-of-options "$1^{commit}") || die "invalid base: $1"
head=$(git rev-parse --verify --end-of-options "$2^{commit}") || die "invalid head: $2"
base_ref=${BASE_REF:-}
head_ref=${HEAD_REF:-}
paths=$(mktemp)
trap 'rm -f "$paths"' EXIT
count=0
status=0
tests_pattern="^Tests: ([SB]-[0-9]+)$"
change_pattern="^Test-change: ([SB]-[0-9]+)[[:blank:]]+[^[:space:]]"
kit_pattern="^Kit-change:[[:blank:]]+[^[:space:]]"
workflow=.github/workflows/pod.yml
batch_files=("${kit_files[@]}" .agents .codex .claude .mcp.json CLAUDE.local.md AGENTS.override.md)
protected_files=("${kit_files[@]}")
imports_main=0 requires_kit_only=0 project_changed=0
story_zero_merge="" story_zero_head="" story_zero_base="" batch_workflow=""
story_zero_open=0

is_ancestor() {
    local result=0
    git merge-base --is-ancestor "$1" "$2" || result=$?
    ((result < 2)) || die "cannot determine ancestry of $1 and $2"
    return "$result"
}

story_zero_merges() {
    [[ -n ${GH_REPO:-} ]] || return 0
    gh api --method GET "repos/$GH_REPO/pulls" --paginate \
        -f state=closed -f "base=$1" -f "head=${GH_REPO%%/*}:story/S-0" \
        -f sort=created -f direction=asc \
        --jq '.[] | select(.merged_at and .head.repo.full_name == .base.repo.full_name) | .merge_commit_sha'
}

find_story_zero() {
    local merges merge
    # A branch name alone cannot prove the workflow change passed through the Story 0 PR.
    merges=$(story_zero_merges "$head_ref") || die "cannot check the merged Story 0 pull request for $head_ref"
    while IFS= read -r merge; do
        [[ $merge =~ ^[a-f0-9]{40}$ ]] || continue
        if git rev-parse --verify -q "$merge^2" >/dev/null && is_ancestor "$merge" "$head"; then
            story_zero_merge=$merge
            story_zero_head=$(git rev-parse "$merge^2")
            story_zero_base=$(git rev-parse "$merge^1")
            return 0
        fi
    done <<<"$merges"
}

# A file's mode and content in a commit or tree, or "none" when it is absent.
blob() {
    local entry
    entry=$(git --literal-pathspecs ls-tree --full-tree "$1" -- "$2" | cut -f1)
    printf "%s" "${entry:-none}"
}

has_starter_workflow() {
    # Git blob IDs of templates/pod.yml in SHA-1 and SHA-256 repositories.
    case $(blob "$1" "$workflow") in
        "100644 blob 6d78e5f5c10cba480a05406008777ffd1b9f7499"|\
        "100644 blob 43a445e1c364ae967b9e7f25b497dffdbc2036994e96ff59c462559d7a42a79c") return 0 ;;
        *) return 1 ;;
    esac
}

[[ $(blob "$head" .pod/fallback) == none ]] || die ".pod/fallback must stay untracked"
main_head=$(git show-ref --verify --hash -- refs/remotes/origin/main 2>/dev/null) || main_head=""

case $base_ref in
    batch/*)
        protected_files=("${batch_files[@]}")
        batch_workflow=$(blob "$base" "$workflow")
        if [[ -n $main_head ]] &&
            git diff --quiet --no-ext-diff --ignore-submodules=none "$main_head" "$head" -- \
                "${batch_files[@]}" ":(exclude,top,literal)$workflow" &&
            { [[ $(blob "$head" "$workflow") == "$batch_workflow" ]] ||
                [[ $(blob "$head" "$workflow") == "$(blob "$main_head" "$workflow")" ]]; }; then
            imports_main=1
        fi
        if [[ $head_ref == story/S-0 && -n $main_head ]] && has_starter_workflow "$main_head"; then
            prior_story_zero=$(story_zero_merges "$base_ref") ||
                die "cannot check the merged Story 0 pull request for $base_ref"
            if [[ -z $prior_story_zero ]]; then story_zero_open=1; fi
        fi
        ;;
    release)
        if [[ $head_ref == main && $head == "$main_head" ]]; then
            imports_main=1
        fi
        ;;
    main)
        # A batch that merged Story 0 must be able to deliver its original CI setup to main.
        if [[ $head_ref == batch/* && -n ${GH_REPO:-} ]] &&
            batch_head=$(git show-ref --verify --hash -- "refs/remotes/origin/$head_ref" 2>/dev/null) &&
            [[ $head == "$batch_head" ]]; then
            find_story_zero
            # Verified setup commits may remain in the batch's history when a later sync
            # already took main's approved workflow. In that case they make no change to it.
            if [[ -n $story_zero_head ]] &&
                { ! has_starter_workflow "$base" || ! has_starter_workflow "${main_head:-$base}"; } &&
                [[ $(blob "$head" "$workflow") != "$(blob "${main_head:-$base}" "$workflow")" ]]; then
                die "Story 0 cannot replace main's configured workflow; use a kit-only pull request into main"
            fi
        fi
        ;;
esac

# Reads one commit's message into `locking` and `allowed`. Malformed lines are refused only in
# commits after base; older history is read as it is.
read_message() {
    local commit=$1 strict=$2 subject line
    locking=() allowed=() kit_change=0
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
                kit_change=1
            fi
        done
    } < <(git show -s --format="%s%n%b" "$commit")
}

check_kit_path() {
    local path=$1 merged=$2 auto=$3 kit_path parent is_kit=0
    for kit_path in "${protected_files[@]}"; do
        if [[ $path == "$kit_path" || $path == "$kit_path/"* ]]; then is_kit=1; break; fi
    done
    # Only main needs to distinguish project changes from kit changes. A merge can carry a
    # parent's previously checked version through a clean merge, or take main's exact version
    # when syncing an active batch. A quiet rollback to an older parent still counts as an edit.
    if ((is_kit)); then
        ((kit_from_main == 0)) || return 0
    else
        [[ $base_ref == main ]] || return 0
    fi
    if [[ -n ${parents[1]:-} ]]; then
        for parent in "${parents[@]}"; do
            [[ $(blob "$parent" "$path") == "$merged" ]] || continue
            [[ -z $auto_tree || $auto != "$merged" ]] || return 0
            if ((is_kit && imports_main)) && is_ancestor "$parent" "$main_head" &&
                [[ $(blob "$main_head" "$path") == "$merged" ]]; then
                return 0
            fi
            if ((is_kit && imports_main)) &&
                [[ $base_ref == batch/* && $path == "$workflow" && $merged == "$batch_workflow" ]]; then
                return 0
            fi
            if ((is_kit)) && [[ $base_ref == main ]] && is_ancestor "$parent" "$base" &&
                [[ $(blob "$base" "$path") == "$merged" ]]; then
                return 0
            fi
        done
        # A sync can preserve the workflow introduced by the verified Story 0 merge. Carry it
        # through the batch PR if main has never received that merge and the other parent is main history.
        if [[ $base_ref == main && $path == "$workflow" && -n $story_zero_merge && -z ${parents[2]:-} ]] &&
            ! is_ancestor "$story_zero_merge" "$base" &&
            is_ancestor "$story_zero_merge" "${parents[0]}" && is_ancestor "${parents[1]}" "$base" &&
            [[ $merged == "$(blob "$story_zero_merge" "$workflow")" &&
                $merged == "$(blob "${parents[0]}" "$workflow")" ]]; then
            return 0
        fi
    fi
    if ((!is_kit)); then project_changed=1; return 0; fi
    case $base_ref in
        main)
            if [[ $path != "$workflow" || -z $story_zero_head ]] ||
                ! is_ancestor "$commit" "$story_zero_head" || is_ancestor "$commit" "$story_zero_base"; then
                requires_kit_only=1
            fi
            ((kit_change == 0)) || return 0
            ;;
        batch/*)
            if [[ $path == "$workflow" ]] && ((story_zero_open && kit_change)); then
                return 0
            fi
            ;;
    esac
    printf "test-lock: %s modified kit path %q; use a kit-only pull request into main with Kit-change: <reason>\n" \
        "$commit" "$path" >&2
    status=1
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

# 2. Every commit after base: each locked file it changes from any parent.
check_paths() {
    local path index exception parent holders kept merged auto id
    local -a ids
    while IFS= read -r -d "" path; do
        merged=$(blob "$commit" "$path") auto=none
        [[ -z $auto_tree ]] || auto=$(blob "$auto_tree" "$path")
        check_kit_path "$path" "$merged" "$auto"
        ((count > 0)) || continue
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
        printf "test-lock: %s modified %q locked by %s; requires Test-change: <one of them> <reason>\n" \
            "$commit" "$path" "$(printf "%s\n" "${ids[@]}" | sort -u | paste -sd, - | sed 's/,/, /g')" >&2
        status=1
    done <"$paths"
}

for commit in $(git rev-list --reverse --topo-order "$base..$head"); do
    read_message "$commit" 1
    read -r -a parents <<<"$(git show -s --format=%P "$commit")"
    kit_from_main=0
    if ((imports_main)) && is_ancestor "$commit" "$main_head"; then kit_from_main=1; fi
    auto_tree=""
    if [[ -z ${parents[0]:-} ]]; then
        git diff-tree --root --no-commit-id --no-renames --name-only -r -z "$commit" >"$paths"
        check_paths
        continue
    fi
    if (( ${#parents[@]} == 2 )); then
        result=0
        auto_tree=$(git merge-tree --write-tree --no-messages "${parents[0]}" "${parents[1]}" 2>/dev/null) || result=$?
        # Unrelated histories have no merge of their own; then every locked change needs a line.
        if ((result < 2)); then auto_tree=${auto_tree%%$'\n'*}; else auto_tree=""; fi
    fi
    for parent in "${parents[@]}"; do
        git diff --no-renames --ignore-submodules=none --name-only -z "$parent" "$commit" --
    done | sort -zu >"$paths"
    check_paths
done
if ((requires_kit_only && project_changed)); then
    die "a kit pull request into main must contain only kit changes"
fi
exit "$status"
