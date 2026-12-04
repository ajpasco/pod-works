#!/usr/bin/env bash
set -eu

[[ ${0##*/} != claude || -z ${CLAUDECODE:-} ]] || exit 3
printf "%s\n" "${0##*/}" "$@" >"$CALL_LOG"
printf "%s\n" "$PWD" >"$CALL_LOG.cwd"
printf "CLAUDE_CODE_DISABLE_CLAUDE_MDS=%s\n" "${CLAUDE_CODE_DISABLE_CLAUDE_MDS:-}" >"$CALL_LOG.env"
cat >"$CALL_LOG.stdin"
[[ /dev/fd/0 -ef /dev/null ]] || exit 3
: >"$CALL_LOG.devnull"
final=
skip_git_check=0
while [[ $1 != -- ]]; do
    if [[ $1 == --output-last-message ]]; then final=$2; shift; fi
    if [[ $1 == --skip-git-repo-check ]]; then skip_git_check=1; fi
    shift
done
if [[ ${0##*/} == codex ]] && ((skip_git_check == 0)) && ! git rev-parse --git-dir >/dev/null 2>&1; then
    printf "Not inside a trusted directory and --skip-git-repo-check was not specified\n" >&2
    exit 3
fi
prompt=$2
[[ $final != .pod/* && $final != "$PWD"/.pod/* ]] || exit 3
policy_pattern='Read "([^"]+/AGENTS\.md)", then "([^"]+/roles/[^"]+)"[.] Use guides from "([^"]+/guides)"'
if [[ $prompt =~ $policy_pattern ]]; then
    cp "${BASH_REMATCH[1]}" "$CALL_LOG.agents"
    cp "${BASH_REMATCH[2]}" "$CALL_LOG.role"
    cp "${BASH_REMATCH[3]}/spec.md" "$CALL_LOG.guide"
fi
story_pattern='Your story is "([^"]+)"'
rules_pattern='Use stack rules from "([^"]+)"'
if [[ $prompt =~ $story_pattern ]]; then cp "${BASH_REMATCH[1]}" "$CALL_LOG.story"; fi
if [[ $prompt =~ $rules_pattern && -f ${BASH_REMATCH[1]}/stack.md ]]; then
    cp "${BASH_REMATCH[1]}/stack.md" "$CALL_LOG.rule"
fi
docs_pattern='Use trusted docs from "([^"]+)"'
if [[ $prompt =~ $docs_pattern ]]; then
    for doc in prd.md mockup.html; do
        if [[ -f ${BASH_REMATCH[1]}/$doc ]]; then cp "${BASH_REMATCH[1]}/$doc" "$CALL_LOG.${doc%.*}"; fi
    done
fi
diff_pattern='The change to review is in "([^"]+)"[.]'
if [[ $prompt =~ $diff_pattern ]]; then cp "${BASH_REMATCH[1]}" "$CALL_LOG.diff"; fi
report_pattern='Write your report to "([^"]+)" in the format'
[[ $prompt =~ $report_pattern ]] || exit 3
report=${BASH_REMATCH[1]}
write_report() {
    printf "role: incorrect\nstory: incorrect\nprovider: incorrect\nmodel: incorrect\neffort: incorrect\nsandbox: incorrect\nstarted: incorrect\nfinished: incorrect\nexit: 99\n"
    printf "verdict: %s\ncommits: abc123\ntests:\nscreenshots:\n---\nexit: body is unchanged\n" "$FAKE_VERDICT"
    [[ -z ${FAKE_EXTRA:-} ]] || printf "%s\n" "$FAKE_EXTRA"
}
case $FAKE_MODE in
    file) write_report >"$report" ;;
    final) if [[ -n $final ]]; then write_report >"$final"; else write_report; fi ;;
    silent) ;;
    sleeper)
        trap 'printf "TERM\n" >"$CALL_LOG.term"; exit 0' TERM
        (trap "" TERM; /bin/sleep 2; printf "survived\n" >"$CALL_LOG.survived") &
        printf "%s\n" "$!" >"$CALL_LOG.child"
        wait
        ;;
esac
exit "$FAKE_EXIT"
