# shellcheck shell=bash
# Fail closed: the one copy of the seal every eval that runs a real model uses. Source this file.
#   new_project <dir> <kit> <provider>   a project with the kit installed, not committed, no way out
#   closed_env <dir> <command> [args]    run a command with gh refused and no credentials
#   leak_check <start, ISO UTC>          list repositories the caller's gh account made since then
closed_lib=$(cd -P -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd)
# GitHub tokens, model API keys (runs use the CLI's own sign-in, never the API) and anything that
# could answer a Git or SSH prompt.
closed_tokens=(GH_TOKEN GITHUB_TOKEN GH_ENTERPRISE_TOKEN GITHUB_ENTERPRISE_TOKEN ANTHROPIC_API_KEY
    ANTHROPIC_AUTH_TOKEN CLAUDE_CODE_OAUTH_TOKEN OPENAI_API_KEY CODEX_API_KEY SSH_AUTH_SOCK GIT_ASKPASS SSH_ASKPASS)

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
    [[ -x $closed_lib/bin/gh ]] || { printf 'closed_env: no gh stand-in in %s; not running\n' "$closed_lib/bin" >&2; return 1; }
    mkdir -p "$dir/no-gh-config" || return
    for name in "${closed_tokens[@]}"; do unset+=(-u "$name"); done
    env "${unset[@]}" PATH="$closed_lib/bin:$PATH" GH_CONFIG_DIR="$dir/no-gh-config" CLOSED_GH_LOG="$dir/gh.log" \
        GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null GIT_TERMINAL_PROMPT=0 GIT_SSH_COMMAND=false "$@"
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
