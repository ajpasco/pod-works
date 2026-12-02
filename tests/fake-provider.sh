#!/usr/bin/env bash
set -eu

[[ ${0##*/} != claude || -z ${CLAUDECODE:-} ]] || exit 3
printf "%s\n" "${0##*/}" "$@" >"$CALL_LOG"
cat >"$CALL_LOG.stdin"
[[ /dev/fd/0 -ef /dev/null ]] || exit 3
: >"$CALL_LOG.devnull"
final=
while [[ $1 != -- ]]; do
    if [[ $1 == --output-last-message ]]; then final=$2; shift; fi
    shift
done
prompt=$2
[[ $final != .pod/* && $final != "$PWD"/.pod/* ]] || exit 3
diff_pattern="The change to review is in ([^ ]+)\."
if [[ $prompt =~ $diff_pattern ]]; then cp "${BASH_REMATCH[1]}" "$CALL_LOG.diff"; fi
report_pattern="Write your report to ([^ ]+) in the format"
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
