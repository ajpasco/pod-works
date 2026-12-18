#!/usr/bin/env bash
set -eu

# The kit's secret scan, the one place its patterns live. Run it from a worktree's root. It prints
# the place and line of each possible secret, never the value. Exit 0 clean, 1 findings, 2 when the
# scan could not read everything: an incomplete scan never passes.
#   --staged            what pre-commit checks: the staged added, copied, modified and retyped paths
#   --commits <range>   every line the commits in <range> add, as on a pull request
#   --project           before adoption: tracked, staged and untracked files and all of Git history.
#                       Ignored files and nested repositories are named, never opened.
export LC_ALL=C
usage() { printf "usage: ci/secret-scan.sh --staged | --commits <range> | --project\n" >&2; exit 2; }
secret="-----BEGIN ([A-Z0-9]+ )*PRIVATE KEY-----|(^|[^[:alnum:]_])((AKIA|ASIA)[A-Z0-9]{16}|(sk-|[sr]k_live_|ghp_|github_pat_)[A-Za-z0-9_-]{16,})([^[:alnum:]_]|$)"
secret="$secret|[Aa]uthorization\"?[[:space:]]*[:=][[:space:]]*\"?[Bb]asic[[:space:]]+[A-Za-z0-9+/]{8,}"
url="[a-zA-Z][a-zA-Z0-9+.-]*://[^/[:space:]:@\"'<>]*:[^/[:space:]@\"'<>]+@[a-zA-Z0-9.-]+"
local_host='^(127[.]|0[.]0[.]0[.]0$)|(^|[.])(example[.](com|org|net)|example|test|invalid|localhost|local)$'

# A password in a URL, unless it is a placeholder or the host is local or an example: a dev database
# at postgres://app:app@localhost or @db (a compose service) is not a secret.
url_secret() {
    local rest=$1 match pass host leak=1
    shopt -s nocasematch
    while [[ $rest =~ $url ]]; do
        match=${BASH_REMATCH[0]}
        rest=${rest#*"$match"}
        match=${match#*://}
        match=${match#*:}
        pass=${match%%@*} host=${match#*@}
        if [[ $pass == ["\$%{*"]* || $host != *.* || $host =~ $local_host ]]; then continue; fi
        leak=0
        break
    done
    shopt -u nocasematch
    return "$leak"
}
# Reads "place<TAB>line<TAB>text" and prints the place and line of each text holding a secret.
check() {
    local place line text
    while IFS=$'\t' read -r place line text; do
        if [[ $text =~ $secret ]] || url_secret "$text"; then
            printf "secret-scan: possible secret at %s:%s, value hidden\n" "$place" "$line"
        fi
    done
}
# git grep -z -n prints path NUL line NUL text. The path goes on quoted, so no tab can split it.
from_grep() {
    local path line text
    while IFS= read -r -d "" path && IFS= read -r -d "" line && IFS= read -r text; do
        printf "%q\t%s\t%s\n" "$path" "$line" "$text"
    done
}
# Each line a patch adds, as "commit path<TAB>line<TAB>text". A merge's combined diff has a marker
# column per parent: a line is in the merge unless a column marks it removed.
added_lines() {
    awk '/^commit [0-9a-f]+$/ { commit = $2; header = 0; next }
        /^diff / { header = 1; path = ""; next }
        header && /^\+\+\+ / { path = substr($0, 5); sub(/^b\//, "", path); sub(/^"b\//, "\"", path); next }
        /^@@/ {
            header = 0; columns = 0
            while (substr($0, columns + 1, 1) == "@") columns++
            columns--
            for (i = 2; i <= NF; i++) if (substr($i, 1, 1) == "+") { line = substr($i, 2); sub(/,.*/, "", line); line += 0; break }
            next
        }
        header || commit == "" || /^\\/ { next }
        {
            marks = substr($0, 1, columns)
            if (index(marks, "-")) next
            if (index(marks, "+")) print commit " " path "\t" line "\t" substr($0, columns + 1)
            line++
        }'
}
# The added lines of every commit named, as a patch with no context; merges show what they add.
patches() {
    git -c core.quotePath=true -c log.showSignature=false log -p -U0 --cc --no-color --no-ext-diff --no-textconv \
        --no-renames --no-relative --src-prefix=a/ --dst-prefix=b/ --format="commit %h" "$@" --
}
grep_args=(-c grep.column=false -c grep.fullName=false -c color.grep=never --literal-pathspecs
    grep -I -n -z -E -e "$secret" -e "$url")

errors=$(mktemp)
findings=$(mktemp)
listed=$(mktemp)
trap 'rm -f "$errors" "$findings" "$listed"' EXIT
incomplete=""
case ${1:-} in
    --staged)
        [[ $# == 1 ]] || usage
        git diff --cached --no-renames --diff-filter=ACMT --name-only -z >"$listed"
        paths=()
        while IFS= read -r -d "" path; do paths+=("$path"); done <"$listed"
        if ((${#paths[@]})); then
            git "${grep_args[@]}" --cached -- "${paths[@]}" 2>>"$errors" | from_grep | check >>"$findings"
            [[ ${PIPESTATUS[0]} -le 1 ]] || incomplete=yes
        fi
        ;;
    --commits)
        [[ $# == 2 ]] || usage
        patches "$2" 2>>"$errors" | added_lines | grep -E -e "$secret" -e "$url" | check >>"$findings"
        [[ ${PIPESTATUS[0]} == 0 && ${PIPESTATUS[1]} == 0 && ${PIPESTATUS[2]} -le 1 ]] || incomplete=yes
        ;;
    --project)
        [[ $# == 1 ]] || usage
        for files in --untracked --cached; do
            git "${grep_args[@]}" "$files" 2>>"$errors" | from_grep | check >>"$findings"
            [[ ${PIPESTATUS[0]} -le 1 ]] || incomplete=yes
        done
        if [[ -n $(git for-each-ref --count=1) ]]; then
            patches --all 2>>"$errors" | added_lines | grep -E -e "$secret" -e "$url" | check >>"$findings"
            [[ ${PIPESTATUS[0]} == 0 && ${PIPESTATUS[1]} == 0 && ${PIPESTATUS[2]} -le 1 ]] || incomplete=yes
        fi
        # Ignored files and folders, and untracked nested repositories (Git lists one as a folder and
        # never looks inside), by name only.
        git -c core.quotePath=true ls-files --others --ignored --exclude-standard --directory >"$listed" 2>>"$errors" ||
            incomplete=yes
        git -c core.quotePath=true ls-files --others --exclude-standard 2>>"$errors" | grep '/$' >>"$listed" || :
        if [[ -s $listed ]]; then
            printf "secret-scan: not opened (ignored or a nested repository): %s\n" "$(sort -u "$listed" | paste -sd , - | sed 's/,/, /g')"
        fi
        ;;
    *) usage ;;
esac
[[ ! -s $errors ]] || incomplete=yes
if [[ -s $findings ]]; then sort -u "$findings"; fi
if [[ -n $incomplete ]]; then
    printf "secret-scan: the scan could not read everything, so it cannot pass:\n" >&2
    sed 's/^/  /' "$errors" >&2
    exit 2
fi
[[ ! -s $findings ]] || exit 1
