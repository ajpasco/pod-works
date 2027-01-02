#!/usr/bin/env bash
set -eu

[[ ${0##*/} != claude || -z ${CLAUDECODE:-} ]] || exit 3
# run-role asks Codex whether a setting loads (codex -c <key>=<value> features list) before the run.
# FAKE_FEATURES_HANG never answers; FAKE_FEATURES_ERR is what it says on a failure.
if [[ $# -ge 2 && ${*: -2} == "features list" ]]; then
    printf "%s\n" "CODEX_HOME=${CODEX_HOME:-}" "$@" >"$CALL_LOG.features"
    [[ -z ${FAKE_FEATURES_HANG:-} ]] || exec /bin/sleep 30
    [[ -z ${FAKE_FEATURES_ERR:-} ]] || printf "%s\n" "$FAKE_FEATURES_ERR" >&2
    exit "${FAKE_FEATURES_EXIT:-0}"
fi
printf "%s\n" "${0##*/}" "$@" >"$CALL_LOG"
printf "%s\n" "$PWD" >"$CALL_LOG.cwd"
printf "CLAUDE_CODE_DISABLE_CLAUDE_MDS=%s\n" "${CLAUDE_CODE_DISABLE_CLAUDE_MDS:-}" >"$CALL_LOG.env"
printf "POD_ROLE=%s\n" "${POD_ROLE:-}" >>"$CALL_LOG.env"
printf "POD_PORT=%s\nPOD_DATABASE=%s\n" "${POD_PORT:-}" "${POD_DATABASE:-}" >>"$CALL_LOG.env"
cat >"$CALL_LOG.stdin"
# Git Bash gives /dev/null a different identity through /dev/fd, so also accept the link.
[[ /dev/fd/0 -ef /dev/null || $(readlink /dev/fd/0 2>/dev/null) == /dev/null ]] || exit 3
: >"$CALL_LOG.devnull"
final=
format=text
skip_git_check=0
while [[ $1 != -- ]]; do
    if [[ $1 == --output-last-message ]]; then final=$2; shift; fi
    if [[ $1 == --output-format ]]; then format=$2; shift; fi
    if [[ $1 == --json ]]; then format=jsonl; fi
    if [[ $1 == --skip-git-repo-check ]]; then skip_git_check=1; fi
    shift
done
if [[ ${0##*/} == codex ]] && ((skip_git_check == 0)) && ! git rev-parse --git-dir >/dev/null 2>&1; then
    printf "Not inside a trusted directory and --skip-git-repo-check was not specified\n" >&2
    exit 3
fi
prompt=$2
[[ $final != .pod/* && $final != "$PWD"/.pod/* ]] || exit 3
policy_dir=
policy_pattern='Read "([^"]+/(AGENTS|guides/kit-rules)\.md)", then "([^"]+/roles/[^"]+)"[.] Use guides from "([^"]+/guides)"'
if [[ $prompt =~ $policy_pattern ]]; then
    policy_dir=${BASH_REMATCH[4]%/guides}
    cp "${BASH_REMATCH[1]}" "$CALL_LOG.agents"
    cp "${BASH_REMATCH[3]}" "$CALL_LOG.role"
    cp "${BASH_REMATCH[4]}/spec.md" "$CALL_LOG.guide"
fi
# An adopted project's own rule files, read in place: each one named, whole, into one log.
rm -f "$CALL_LOG.team"
if [[ $prompt == *"Read the project's own rules too"* ]]; then
    team=${prompt#*"within the kit's: "}
    team=${team%%". Report any conflict"*}
    while [[ $team =~ ^[^\"]*\"([^\"]+)\"(.*)$ ]]; do
        team=${BASH_REMATCH[2]}
        printf "== %s\n" "${BASH_REMATCH[1]}" >>"$CALL_LOG.team"
        cat "${BASH_REMATCH[1]}" >>"$CALL_LOG.team" 2>/dev/null || :
    done
fi
story_pattern='Your story is "([^"]+)"'
rules_pattern='Use stack rules from "([^"]+)"'
if [[ $prompt =~ $story_pattern ]]; then cp "${BASH_REMATCH[1]}" "$CALL_LOG.story"; fi
if [[ $prompt =~ $rules_pattern && -f ${BASH_REMATCH[1]}/stack.md ]]; then
    cp "${BASH_REMATCH[1]}/stack.md" "$CALL_LOG.rule"
fi
docs_pattern='Use trusted docs from "([^"]+)"'
if [[ $prompt =~ $docs_pattern ]]; then
    docs=${BASH_REMATCH[1]}
    for doc in prd.md mockup.html spec.md design/tokens.css design/fonts/face.css features/orders.md; do
        name=${doc##*/}
        if [[ -f $docs/$doc ]]; then cp "$docs/$doc" "$CALL_LOG.${name%.*}"; fi
    done
fi
diff_pattern='The change to review is in "([^"]+)"[.]'
if [[ $prompt =~ $diff_pattern ]]; then cp "${BASH_REMATCH[1]}" "$CALL_LOG.diff"; fi
report_pattern='Write your report to "([^"]+)" in the format'
[[ $prompt =~ $report_pattern ]] || exit 3
report=${BASH_REMATCH[1]}
# auto: the verdict a role of its kind hands back when all is well.
verdict=$FAKE_VERDICT
if [[ $verdict == auto ]]; then
    case ${POD_ROLE:-} in prd-check|spec-check|review|batch-review|qa) verdict=pass ;; *) verdict="done" ;; esac
fi
write_report() {
    [[ -z ${FAKE_LEAD:-} ]] || printf "%s\n" "$FAKE_LEAD"
    printf "role: incorrect\nstory: incorrect\nprovider: incorrect\nmodel: incorrect\neffort: incorrect\nsandbox: incorrect\nstarted: incorrect\nfinished: incorrect\nexit: 99\n"
    printf "tokens: incorrect\ncost_usd: incorrect\nturns: incorrect\n"
    printf "verdict: %s\ncommits: abc123\ntests:\nscreenshots:\n---\nexit: body is unchanged\n" "$verdict"
    [[ -z ${FAKE_EXTRA:-} ]] || printf "%s\n" "$FAKE_EXTRA"
}
# Images the role opens (FAKE_OPENED) and views that never reach it (FAKE_VIEWED), absolute paths, as each
# provider records them: Claude's stream has a Read of each, failed for a view, and a Read of each FAKE_UNANSWERED
# path that no tool result answers; Codex's session file under CODEX_HOME, if set, has a view of each, as code mode
# records one, and the bytes of each image opened, once for each time it is named.
fake_events() {
    python3 -I - "$1" "${policy_dir:-}" <<'PY'
import base64, json, os, sys, uuid
provider, policy_dir = sys.argv[1], sys.argv[2]
opened, viewed = os.environ.get("FAKE_OPENED", "").split(), os.environ.get("FAKE_VIEWED", "").split()
reads = [os.path.join(policy_dir, p) if policy_dir and not os.path.isabs(p) else p for p in os.environ.get("FAKE_READS", "").split()]
read_errors = [os.path.join(policy_dir, p) if policy_dir and not os.path.isabs(p) else p for p in os.environ.get("FAKE_READ_ERRORS", "").split()]


def image(path):
    try:
        with open(path, "rb") as source:
            return [{"type": "input_image", "image_url": "data:image/png;base64," + base64.b64encode(source.read()).decode()}]
    except OSError:
        return []


def text_of(path):
    try:
        with open(path, encoding="utf-8", errors="replace") as source:
            return [{"type": "input_text", "text": source.read()}]
    except OSError:
        return []


if provider == "claude":
    print(json.dumps({"type": "system", "subtype": "init"}))
    for n, path in enumerate(os.environ.get("FAKE_UNANSWERED", "").split()):
        print(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": f"toolu_unanswered_{n}", "name": "Read", "input": {"file_path": path}}]}}))
    for n, path in enumerate(opened + viewed):
        print(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": f"toolu_{n}", "name": "Read", "input": {"file_path": path}}]}}))
        failed = n >= len(opened)
        print(json.dumps({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": f"toolu_{n}", "is_error": failed,
             "content": "File could not be read" if failed else [{"type": "image", "source": {"type": "base64"}}]}]}}))
    for n, path in enumerate(reads + read_errors):
        print(json.dumps({"type": "assistant", "message": {"content": [
            {"type": "tool_use", "id": f"toolu_read_{n}", "name": "Read", "input": {"file_path": path}}]}}))
        failed = n >= len(reads)
        print(json.dumps({"type": "user", "message": {"content": [
            {"type": "tool_result", "tool_use_id": f"toolu_read_{n}", "is_error": failed,
             "content": "File could not be read" if failed else "ok"}]}}))
else:
    thread = str(uuid.uuid4())
    print(json.dumps({"type": "thread.started", "thread_id": thread}))
    if os.environ.get("CODEX_HOME"):
        folder = os.path.join(os.environ["CODEX_HOME"], "sessions", "2026", "12", "23")
        os.makedirs(folder, exist_ok=True)
        with open(os.path.join(folder, f"rollout-2026-12-23T00-00-00-{thread}.jsonl"), "w") as out:
            for path in opened + viewed:
                out.write(json.dumps({"type": "event_msg", "payload": {"type": "item_completed",
                          "item": {"type": "ImageView", "path": "file://" + path}}}) + "\n")
            for path in opened:
                out.write(json.dumps({"type": "response_item", "payload": {"type": "custom_tool_call_output",
                          "call_id": "call_1", "output": image(path)}}) + "\n")
            for path in reads:
                out.write(json.dumps({"type": "response_item", "payload": {"type": "custom_tool_call_output",
                          "call_id": "call_read", "output": text_of(path)}}) + "\n")
PY
}
# A child in a session of its own, as Codex starts each shell command, out of reach of a group kill.
# It ignores TERM, so only a kill ends it.
if [[ -n ${FAKE_SETSID:-} ]]; then
    perl -MPOSIX -e '$SIG{TERM} = "IGNORE"; POSIX::setsid() or exit 1;
        open(my $f, ">", $ARGV[0]) or exit 1; print $f "$$\n"; close $f; sleep 30' \
        "$CALL_LOG.setsid" </dev/null >/dev/null 2>&1 &
fi
# A command the role detaches: its parent exits at once, as with `npm run dev &` in one Codex call.
if [[ -n ${FAKE_DETACH:-} ]]; then
    perl -MPOSIX -e 'fork and exit; POSIX::setsid(); $SIG{TERM} = "IGNORE";
        open(my $f, ">", $ARGV[0]) or exit 1; print $f "$$\n"; close $f; sleep 30' \
        "$CALL_LOG.detached" </dev/null >/dev/null 2>&1
    for ((n = 0; n < 40; n++)); do [[ ! -s $CALL_LOG.detached ]] || break; /bin/sleep .05; done
fi
[[ -z ${FAKE_DELAY:-} ]] || /bin/sleep "$FAKE_DELAY"
# Run until the test creates this file (30 seconds at most): a launch's own start-up time varies.
if [[ -n ${FAKE_UNTIL:-} ]]; then
    for ((n = 0; n < 600; n++)); do [[ ! -e $FAKE_UNTIL ]] || break; /bin/sleep .05; done
fi
# A role that tidies up and deletes the launcher's report lock.
if [[ -n ${FAKE_DELETE_LOCKS:-} ]]; then rm -rf -- "$FAKE_DELETE_LOCKS"/.pod/locks/* "$FAKE_DELETE_LOCKS"/.pod/reports/*.lock; fi
case $FAKE_MODE in
    file)
        write_report >"$report"
        # A provider that writes its report, then runs on until its time limit.
        if [[ -n ${FAKE_HANG:-} ]]; then
            trap 'exit 0' TERM
            /bin/sleep 30 &
            wait
        fi
        ;;
    final)
        if [[ -n $final ]]; then write_report >"$final"
        elif [[ $format == text ]]; then write_report
        fi
        ;;
    silent) ;;
    sleeper)
        trap 'printf "TERM\n" >"$CALL_LOG.term"; exit 0' TERM
        (trap "" TERM; /bin/sleep 2; printf "survived\n" >"$CALL_LOG.survived") &
        printf "%s\n" "$!" >"$CALL_LOG.child"
        wait
        ;;
    stubborn)
        # A provider that ignores TERM and keeps starting commands in sessions of their own, as Codex
        # does, which ignore TERM too.
        trap "" TERM
        while :; do
            perl -MPOSIX -e '$SIG{TERM} = "IGNORE"; POSIX::setsid() or exit 1;
                open(my $f, ">>", $ARGV[0]) or exit 1; print $f "$$\n"; close $f; sleep 30' \
                "$CALL_LOG.stubborn" </dev/null >/dev/null 2>&1 &
            /bin/sleep 0.1 || :
        done
        ;;
esac
if [[ $FAKE_MODE == file || $FAKE_MODE == final ]]; then
    case $format in
        json | stream-json)
            if [[ ${FAKE_METERING:-} == plain ]]; then
                write_report
                exit "$FAKE_EXIT"
            fi
            if [[ ${FAKE_METERING:-} == malformed ]]; then
                printf '%s\n' '{"type":"unfinished'
                exit "$FAKE_EXIT"
            fi
            if [[ $format == stream-json ]]; then
                if [[ -n ${FAKE_OPENED:-}${FAKE_VIEWED:-}${FAKE_UNANSWERED:-}${FAKE_READS:-}${FAKE_READ_ERRORS:-} ]]; then
                    fake_events claude
                else
                    printf '%s\n' '{"type":"system","subtype":"init"}'
                fi
            fi
            write_report | python3 -I -c '
import json, os, sys
result = {"type": "result", "result": sys.stdin.read(), "num_turns": 4}
if os.environ.get("FAKE_METERING") != "missing":
    result.update(total_cost_usd=1.235, usage={"input_tokens": 1200,
        "cache_read_input_tokens": 480000, "cache_creation_input_tokens": 9000,
        "output_tokens": 3100})
print(json.dumps(result))'
            ;;
        jsonl)
            if [[ -n ${FAKE_OPENED:-}${FAKE_VIEWED:-}${FAKE_READS:-} ]]; then fake_events codex; else printf '%s\n' '{"type":"thread.started"}'; fi
            printf '%s\n' '{"type":"turn.started"}'
            case ${FAKE_METERING:-} in
                missing) ;;
                malformed) printf '%s\n' '{"type":"unfinished' ;;
                completed)
                    printf '%s\n' '{"type":"turn.completed","usage":{"input_tokens":2000000,"cached_input_tokens":1000000,"cache_write_input_tokens":500,"output_tokens":500000,"reasoning_output_tokens":100000}}'
                    ;;
                *)
                    printf '%s\n' \
                        '{"type":"token_count","total_token_usage":{"input_tokens":6,"cached_input_tokens":4,"output_tokens":1}}' \
                        '{"type":"token_count","total_token_usage":{"input_tokens":2000000,"cached_input_tokens":1000000,"output_tokens":500000}}' \
                        '{"type":"turn.completed","usage":{"input_tokens":6,"cached_input_tokens":4,"output_tokens":1}}'
                    printf '%s\n' '{"type":"unfinished'
                    ;;
            esac
            ;;
    esac
fi
exit "$FAKE_EXIT"
