#!/usr/bin/env bash
set -eu

if [[ $1 == api ]]; then
    [[ $* == *"repos/example/project/pulls"* && $* == *"state=closed"* &&
        $* == *"base=batch/"* && $* == *"head=example:story/S-0"* ]] || exit 3
    printf "%s\n" "$FAKE_STORY_ZERO_MERGE"
    exit 0
fi

[[ $GH_PROMPT_DISABLED == 1 ]] || exit 3
printf "%s\n" "$*" >>"$RELEASE_ROOT/gh.log"
base="$(git --git-dir="$RELEASE_ROOT/origin.git" rev-parse release)"
head="$(git --git-dir="$RELEASE_ROOT/origin.git" rev-parse main)"
url=https://example.test/pull/42
[[ $1 == pr ]] || exit 3
case $2 in
    list)
        [[ $* == *"--base release --head main --state open"* ]] || exit 3
        if [[ -e $RELEASE_ROOT/open ]]; then printf "42\t%s\t%s\n" "$head" "$url"; fi
        ;;
    create)
        [[ $* == *"--base release --head main"* && $7 == --title && $9 == --body ]] || exit 3
        printf "%s\n" "${10}" >"$RELEASE_ROOT/body"
        : >"$RELEASE_ROOT/open"
        printf "%s\n" "$url"
        ;;
    edit)
        [[ $3 == 42 && $4 == --body ]] || exit 3
        printf "%s\n" "$5" >"$RELEASE_ROOT/body"
        ;;
    view)
        [[ $3 == 42 && $4 == --json ]] || exit 3
        case $5 in
            body) cat "$RELEASE_ROOT/body" ;;
            mergeCommit) cat "$RELEASE_ROOT/merged" ;;
            *) exit 3 ;;
        esac
        ;;
    merge)
        [[ $3 == 42 && $4 == --merge && $5 == --match-head-commit && $6 == "$head" ]] || exit 3
        backups=0
        if [[ -f $RELEASE_ROOT/backup ]]; then backups=$(wc -l <"$RELEASE_ROOT/backup"); fi
        [[ $backups -eq $EXPECTED_BACKUPS ]] || exit 3
        merged=$(printf "Release\n" | git commit-tree "$head^{tree}" -p "$base" -p "$head")
        git push origin "$merged:refs/heads/release"
        printf "%s\n" "$merged" >"$RELEASE_ROOT/merged"
        rm "$RELEASE_ROOT/open"
        ;;
    *) exit 2 ;;
esac
