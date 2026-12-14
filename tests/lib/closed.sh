# shellcheck shell=bash
# Fail closed: the one copy of the seal every eval that runs a real model uses. Source this file.
#   new_project <dir> <kit> <provider>   a project with the kit installed, not committed, no way out
#   closed_env <dir> <command> [args]    run a command with gh and window openers refused, no credentials;
#                                        a case's own gh, in the folder CLOSED_CASE_BIN names, answers instead
#   leak_check <start, ISO UTC>          list repositories the caller's gh account made since then
# From zsh, BASH_SOURCE is empty, so the gh stand-in would be looked for in the wrong folder.
[[ -n ${BASH_VERSION:-} ]] || { printf 'closed.sh: source it from bash\n' >&2; return 1; }
closed_lib=$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# Dropped from a sealed run: every variable named like a credential (GitHub tokens and model API keys
# among them; runs use the CLI's own sign-in, never the API) or able to answer a Git or SSH prompt.
closed_secret() { case $1 in *_TOKEN|*_KEY|*_SECRET|*_PASSWORD|*_PAT|*ASKPASS|SSH_AUTH_SOCK) return 0 ;; esac; return 1; }

new_project() {
    local project=$1 kit=$2 provider=$3 prefix
    mkdir -p "$project" && git -C "$project" init -q -b main || return
    git -C "$project" config user.name "Kit eval"
    git -C "$project" config user.email kit-eval@example.test
    # No remote, and any HTTPS or SSH URL is rewritten to a path that does not exist.
    git -C "$project" config credential.helper ""
    git -C "$project" config http.proxy http://127.0.0.1:9
    git -C "$project" config core.sshCommand false
    for prefix in https:// http:// git@github.com: ssh://; do
        git -C "$project" config --add url.file:///nonexistent/kit-eval-blocked/.insteadOf "$prefix"
    done
    (cd "$project" && "$kit/init" . >/dev/null) || return
    sed -i.bak "s/^provider.default=.*/provider.default=$provider/" "$project/pod.config" && rm "$project/pod.config.bak"
}

closed_env() {
    local dir=$1 unset=() name
    shift
    # open, xdg-open and osascript would put a window or a browser on the screen of the machine running it.
    for name in gh open xdg-open osascript; do
        [[ -x $closed_lib/bin/$name ]] || { printf 'closed_env: no %s stand-in in %s; not running\n' "$name" "$closed_lib/bin" >&2; return 1; }
    done
    [[ -f $closed_lib/zsh/.zshenv ]] || { printf 'closed_env: no %s; not running\n' "$closed_lib/zsh/.zshenv" >&2; return 1; }
    mkdir -p "$dir/no-gh-config" || return
    for name in $(compgen -e); do ! closed_secret "$name" || unset+=(-u "$name"); done
    # A login shell puts the system's folders ahead of the stand-ins on PATH (macOS path_helper), but
    # not ahead of a function: bash and sh take each stand-in as an exported function, zsh from the
    # .zshenv in ZDOTDIR. Only a full path such as /usr/bin/open gets past them.
    (
        for name in gh open xdg-open osascript; do
            eval "$name() { \"\$CLOSED_BIN/$name\" \"\$@\"; }"
            # shellcheck disable=SC2163 # exports the function of that name
            export -f "$name"
        done
        env ${unset[@]+"${unset[@]}"} PATH="$closed_lib/bin:$PATH" CLOSED_BIN="$closed_lib/bin" ZDOTDIR="$closed_lib/zsh" \
            GH_CONFIG_DIR="$dir/no-gh-config" CLOSED_GH_LOG="$dir/gh.log" CLOSED_OPEN_LOG="$dir/open.log" \
            GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0 GIT_SSH_COMMAND=false "$@"
    )
}

# One read-only listing with the caller's own gh, outside the seal. Without a signed-in gh it says so.
leak_check() {
    local new
    if ! command -v gh >/dev/null || ! gh auth status >/dev/null 2>&1; then
        printf 'leak check: no signed-in gh, so GitHub was not listed\n' >&2
        return 0
    fi
    new=$(gh repo list --limit 10 --json name,createdAt --jq ".[] | select(.createdAt >= \"$1\") | .name" 2>/dev/null) ||
        new="(could not list)"
    [[ -z $new ]] || { printf 'repositories created during the run: %s\n' "$new"; return 1; }
}
