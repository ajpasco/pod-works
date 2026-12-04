#!/usr/bin/env bash
# shellcheck disable=SC2016 # literal backticks in expected role text
set -eu

kit=$(cd -P -- "$(dirname -- "$0")/.." && pwd)
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME="Kit test" GIT_AUTHOR_EMAIL=kit@example.test
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"

fail() { printf "not ok - %s\n" "$*" >&2; exit 1; }
equal() { [[ $1 == "$2" ]] || fail "expected [$2], got [$1]"; }
contains() { grep -Fq -- "$2" "$1" || fail "$1 missing [$2]"; }
lacks() { if grep -Fq -- "$2" "$1"; then fail "$1 unexpectedly contains [$2]"; fi; }
exact() { grep -Fxq -- "$2" "$1" || fail "$1 missing line [$2]"; }
expect() {
    local expected=$1 actual=0
    shift
    "$@" >"$temp/output" 2>&1 || actual=$?
    if [[ $actual != "$expected" ]]; then cat "$temp/output" >&2; fail "expected exit $expected, got $actual: $*"; fi
}
new_repo() { mkdir "$1"; cd "$1"; git init -q -b main; git commit -qm baseline --allow-empty; }
ok() { printf "ok - %s\n" "$*"; }

new_repo "$temp/test-lock"
base=$(git rev-parse HEAD)
locked_file="test file.txt"
printf "test\n" >"$locked_file"
git add -- "$locked_file"
git commit -qm "Add tests" -m "Tests: S-7"
lock=$(git rev-parse HEAD)
printf "implementation\n" >app
git add app
git commit -qm "Build without editing tests"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
exact "$temp/output" "S-7 locks test\ file.txt"
ok "test lock passes with unchanged tests"
git rm -q -- "$locked_file"
git commit -qm "Delete tests" -m "Test-change: S-8 Wrong story"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "$(git rev-parse HEAD)"
contains "$temp/output" "test\\ file.txt"
contains "$temp/output" "S-7"
ok "test lock rejects deletion with the wrong story id"
git commit --amend -qm "Delete tests" -m "Test-change: S-7"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
git commit --amend -qm "Test-change: S-7 Replace obsolete coverage"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "in the subject; use the commit body"
git commit --amend -qm "Delete tests" -m "Test-change: S-7 Replace obsolete coverage" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
ok "test lock requires a reason and allows matching Test-change in any body paragraph"
git switch -qc bug-check "$lock"
printf "regression\n" >bug-test
git add bug-test
git commit -qm "Test a bug" -m "Tests: B-2"
printf "mutated\n" >bug-test
git commit -qam "Modify a locked bug test"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "B-2"
ok "test lock applies to bug ids"
git switch -qc deleted-tests "$lock"
printf "legacy test\n" >legacy-test
git add legacy-test
git commit -qm "Add legacy test"
git rm -q legacy-test
git commit -qm "Remove a legacy test" -m "Tests: B-3"
printf "new test\n" >legacy-test
git add legacy-test
git commit -qm "Restore the legacy test path"
expect 0 "$kit/ci/test-lock.sh" "$lock" HEAD
ok "test lock does not lock files deleted in a tests commit"

new_repo "$temp/merge-lock"
printf "shared test\n" >shared-test
git add shared-test
git commit -qm "Add common test"
base=$(git rev-parse HEAD)
git switch -qc story-3
printf "story 3 test\n" >shared-test
git commit -qam "Test story 3" -m "Tests: S-3"
git switch -q main
printf "story 2 test\n" >shared-test
git commit -qam "Test story 2" -m "Tests: S-2"
expect 1 git merge story-3
git checkout --ours -- shared-test
git add shared-test
git commit -qm "Merge story 3 taking our test"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
exact "$temp/output" "S-3 locks shared-test"
contains "$temp/output" "$(git rev-parse HEAD) modified shared-test locked by S-3"
lacks "$temp/output" "locked by S-2"
git commit --amend -qm "Merge story 3 taking our test" -m "Test-change: S-3 Replace conflicting coverage"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
ok "test lock checks both merge parents and honors the matching exception"

new_repo "$temp/history-lock"
printf "story 1 test\n" >s1-test
git add s1-test
git commit -qm "Test story 1" -m "Tests: S-1"
batch=$(git rev-parse HEAD)
git switch -qc story-2
printf "loosened\n" >s1-test
git commit -qam "Loosen story 1's test"
expect 1 "$kit/ci/test-lock.sh" "$batch" HEAD
contains "$temp/output" "modified s1-test locked by S-1"
lacks "$temp/output" "S-1 locks s1-test"
git rm -q s1-test
git commit -qm "Drop story 1's test"
expect 1 "$kit/ci/test-lock.sh" "$batch" HEAD
ok "test lock reads locks from history before base"
git reset -q --hard "$batch"
printf "story 1 test, extended\n" >s1-test
git commit -qam "Extend story 1's test" -m "Test-change: S-1 the new route joins the list"
printf "story 2 test\n" >s2-test
git add s2-test
git commit -qm "Test story 2" -m "Tests: S-2"
git switch -q main
git merge -q --no-ff --no-edit story-2
expect 0 "$kit/ci/test-lock.sh" "$batch" HEAD
expect 0 "$kit/ci/test-lock.sh" "$(git rev-list --max-parents=0 HEAD)" HEAD
ok "test lock passes a merge that brings in announced test changes"
git switch -qc story-3
printf "story 3 extends it again\n" >s1-test
git commit -qam "Extend story 1's test for story 3" -m "Tests: S-3" -m "Test-change: S-1 story 3 adds a case"
git switch -qc story-4
printf "story 4 changes it\n" >s1-test
git commit -qam "Change the shared test for story 4" -m "Test-change: S-1 story 4 renames the route"
expect 0 "$kit/ci/test-lock.sh" "$batch" HEAD
git commit --amend -qm "Change the shared test for story 4"
expect 1 "$kit/ci/test-lock.sh" "$batch" HEAD
contains "$temp/output" "locked by S-1, S-3"
ok "test lock accepts any story that locked a file and names them all when none is given"

new_repo "$temp/merge-sides"
printf "a\nb\nc\nd\ne\nf\ng\n" >"two sides test"
git add -- "two sides test"
git commit -qm "Lock the test" -m "Tests: S-1"
base=$(git rev-parse HEAD)
git switch -qc side
printf "A\nb\nc\nd\ne\nf\ng\n" >"two sides test"
git commit -qam "Change the top" -m "Test-change: S-1 top case"
git switch -q main
printf "a\nb\nc\nd\ne\nf\nG\n" >"two sides test"
git commit -qam "Change the bottom" -m "Test-change: S-1 bottom case"
git merge -q --no-ff --no-edit side
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
ok "test lock passes a clean merge of two announced changes to one test"
git reset -q --hard HEAD^
git merge -q --no-ff --no-commit side || true
printf "a\nb\nc\nd\ne\nf\ng\n" >"two sides test"
git add -- "two sides test"
git commit -qm "Merge, undoing both changes"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
equal "$(grep -c "modified" "$temp/output")" 1
git commit --amend -qm "Merge, undoing both changes" -m "Test-change: S-1 both cases moved to another file"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
ok "test lock refuses a merge that undoes an announced test change, once, unless it is announced"

new_repo "$temp/late-lock"
printf "a\nb\nc\nd\ne\nf\ng\n" >t
git add t
git commit -qm "Add a test file"
base=$(git rev-parse HEAD)
git switch -qc story-2
printf "WEAKENED\nb\nc\nd\ne\nf\ng\n" >t
git commit -qam "Edit before the lock"
git switch -q main
printf "a\nb\nc\nd\ne\nf\nG\n" >t
git commit -qam "Lock the test" -m "Tests: S-1"
git merge -q --no-ff --no-edit story-2
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "modified t locked by S-1"
git reset -q --hard HEAD^
git switch -q story-2
git reset -q --hard "$base"
git mv t u
git commit -qm "Rename before the lock"
git switch -q main
git merge -q --no-ff --no-edit story-2
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "modified t locked by S-1"
ok "test lock refuses a merge that carries an unlocked side's edit or rename into a locked test"

new_repo "$temp/unrelated"
base=$(git rev-parse HEAD)
printf "test\n" >t
git add t
git commit -qm "Lock" -m "Tests: S-1"
git switch -q --orphan other
git rm -rqf . 2>/dev/null || true
printf "other\n" >o
git add o
git commit -qm "Other history"
git switch -q main
git merge -q --no-edit --allow-unrelated-histories other
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
ok "test lock handles a merge of unrelated histories"

new_repo "$temp/octopus"
git switch -qc old
printf "old\n" >o
git add o
git commit -qm "Old side"
git switch -q main
printf "x\n" >t
git add t
git commit -qm "Lock" -m "Tests: S-1"
base=$(git rev-parse HEAD)
git switch -qc story
printf "y\n" >t
git commit -qam "Change it" -m "Test-change: S-1 stronger case"
git switch -q main
git merge -q --no-ff --no-edit -s ours story old
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "modified t locked by S-1"
ok "test lock refuses an octopus merge that undoes an announced change"

new_repo "$temp/mode"
printf "test\n" >t
chmod +x t
git add t
git commit -qm "Lock" -m "Tests: S-1"
base=$(git rev-parse HEAD)
git switch -qc side
printf "app\n" >app
git add app
git commit -qm "Unrelated"
git switch -q main
git merge -q --no-ff --no-commit side
chmod -x t
git add t
git commit -qm "Merge and drop the executable bit"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "modified t locked by S-1"
ok "test lock refuses a mode change made in a merge"

new_repo "$temp/merge-locks"
base=$(git rev-parse HEAD)
git switch -qc story
printf "test\n" >t
git add t
git commit -qm "Add a test"
git switch -q main
git merge -q --no-ff story -m "Merge story" -m "Tests: S-5"
printf "loosened\n" >t
git commit -qam "Loosen it"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
exact "$temp/output" "S-5 locks t"
ok "test lock locks what a merge with a Tests line brings in"

new_repo "$temp/kit-files"
mkdir -p ci .github/workflows
cp "$kit/ci/test-lock.sh" ci/
cp "$kit/templates/pod-lock.yml" .github/workflows/pod-lock.yml
git add -A
git commit -qm "Add the kit"
base=$(git rev-parse HEAD)
printf "exit 0\n" >ci/test-lock.sh
git commit -qam "Make the lock pass"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "a file that enforces the checks; requires Kit-change: <reason>"
git commit --amend -qm "Make the lock pass" -m "Test-change: S-1 not the right line"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
git commit --amend -qm "Update the lock" -m "Kit-change: take the kit's newer lock, approved by the founder"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
git reset -q --hard "$base"
git rm -q .github/workflows/pod-lock.yml
git commit -qm "Drop the lock workflow"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "pod-lock.yml, a file that enforces the checks"
git commit --amend -qm "Kit-change: in the subject"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "in the subject; use the commit body"
git reset -q --hard "$base"
printf "exit 0\n" >ci/test-lock.sh
git commit -qam "Neuter the lock"
neutered=$(git rev-parse HEAD)
git checkout -q --orphan unrelated
git rm -rqf .
mkdir -p ci && printf "exit 0\n" >ci/test-lock.sh && chmod 755 ci/test-lock.sh
git add ci/test-lock.sh && git commit -qm "Unrelated root holding the same file"
root=$(git rev-parse HEAD)
git checkout -q --detach "$root"
git merge -q --allow-unrelated-histories --no-commit -s ours "$neutered" >/dev/null 2>&1 || :
git read-tree -m -u "$neutered"
git commit -qm "Merge with the unrelated root first"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "a file that enforces the checks; requires Kit-change: <reason>"
git checkout -q --detach "$root"
git merge -q --allow-unrelated-histories --no-commit -s ours "$base" >/dev/null 2>&1 || :
git commit -qm "Keep the unrelated root's script over base's"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "a file that enforces the checks; requires Kit-change: <reason>"
git checkout -q -f main
ok "test lock guards its own script and workflows with Kit-change"

new_repo "$temp/claude-tests"
base=$(git rev-parse HEAD)
printf "count words test\n" >count-words-test
git add count-words-test
git commit -qm "S-1: tests for count_words" -m "Tests: S-1" -m "Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
exact "$temp/output" "S-1 locks count-words-test"
printf "modified test\n" >count-words-test
git commit -qam "Modify count words test"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "count-words-test locked by S-1"
ok "test lock honors Tests in a separate paragraph before Claude co-authorship"

new_repo "$temp/bad-trailer"
base=$(git rev-parse HEAD)
printf "new test\n" >new-test
git add new-test
git commit -qm "New tests" -m "Tests: S-3, S-4"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "invalid Tests: line: Tests: S-3, S-4"
git commit --amend -qm "New tests" -m "Tests: S-3 (login)"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "invalid Tests: line: Tests: S-3 (login)"
git commit --amend -qm "New tests" -m "Tests:S-3"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "invalid Tests: line: Tests:S-3"
git commit --amend -qm "Tests: S-3"
expect 1 "$kit/ci/test-lock.sh" "$base" HEAD
contains "$temp/output" "in the subject; use the commit body"
git commit --amend -qm "New tests" -m "Tests: S-3" -m "Text after the Tests line"
expect 0 "$kit/ci/test-lock.sh" "$base" HEAD
exact "$temp/output" "S-3 locks new-test"
ok "test lock rejects malformed Tests lines and accepts exact declarations anywhere in the body"

new_repo "$temp/hooks"
mkdir -p .pod/screenshots/S-1 config
printf "example\n" >config/.env.example
git add config/.env.example
expect 0 "$kit/hooks/pre-commit"
printf "staged harmless text\n" >safe
git add safe
printf "%s%s\n" ghp_ 01234567890123456789 >safe
expect 0 "$kit/hooks/pre-commit"
ok "pre-commit allows .env.example and inspects the index, not the worktree"
printf "local settings\n" >config/.env.local
git add config/.env.local
expect 1 "$kit/hooks/pre-commit"
contains "$temp/output" "env file"
git reset -q -- config/.env.local
printf "screen\n" >.pod/screenshots/S-1/after.png
git add .pod/screenshots/S-1/after.png
expect 1 "$kit/hooks/pre-commit"
contains "$temp/output" "screenshots"
git reset -q -- .pod/screenshots/S-1/after.png
ok "pre-commit rejects env files and screenshots"
for prefix in "-----BEGIN OPENSSH PRIVATE " AKIA ASIA sk- sk_live_ rk_live_ ghp_ github_pat_; do
    case $prefix in
        -----*) suffix=KEY----- ;;
        AKIA|ASIA) suffix=0123456789ABCDEF ;;
        *) suffix=0123456789ABCDefghij ;;
    esac
    printf "%s%s\n" "$prefix" "$suffix" >safe
    git add safe
    printf "working copy scrubbed after staging\n" >safe
    expect 1 "$kit/hooks/pre-commit"
    contains "$temp/output" "possible secret"
done
git add safe
expect 0 "$kit/hooks/pre-commit"
ok "pre-commit rejects common staged secret types and allows clean content"
printf "refs/heads/topic 123 refs/heads/topic 456\nrefs/tags/v1 123 refs/tags/v1 000\n" >push-input
expect 0 "$kit/hooks/pre-push" <push-input
zero=0000000000000000000000000000000000000000
tip=$(git rev-parse HEAD)
for branch in main release; do
    printf "refs/heads/topic %s refs/heads/%s %s\n" "$tip" "$branch" "$zero" >push-input
    expect 0 "$kit/hooks/pre-push" <push-input
    printf "refs/heads/topic %s refs/heads/%s %s\n" "$tip" "$branch" "$tip" >push-input
    expect 1 "$kit/hooks/pre-push" <push-input
    contains "$temp/output" "direct pushes to $branch"
    printf "(delete) %s refs/heads/%s %s\n" "$zero" "$branch" "$tip" >push-input
    expect 1 "$kit/hooks/pre-push" <push-input
    contains "$temp/output" "direct pushes to $branch"
done
ok "pre-push allows branch creation and tags, but rejects main and release updates and deletions"

new_repo "$temp/roles"
mkdir bin stories
cp "$kit/tests/fake-provider.sh" bin/claude
cp "$kit/tests/fake-provider.sh" bin/codex
cp "$kit/tests/fake-sleep.sh" bin/sleep
chmod +x bin/*
export PATH="$PWD/bin:$PATH" CALL_LOG="$PWD/provider.log"
export FAKE_MODE="file" FAKE_VERDICT="done" FAKE_EXIT=0
export CLAUDECODE=1
grep -v -e "^tier\.codex\." -e "^effort\." "$kit/pod.config" >pod.config
printf "tier.codex.top=\ntier.codex.strong=\ntier.codex.light=\n" >>pod.config
run_number=0
run_role() {
    local expected=$1 role_name=$2
    shift 2
    run_number=$((run_number + 1))
    story_id=S-$run_number
    printf "story fixture\n" >"stories/$story_id.md"
    rm -f "$CALL_LOG.devnull"
    printf "stdin must not reach provider\n" >run-input
    expect "$expected" "$kit/run-role" "$role_name" "$story_id" "$@" <run-input
    if [[ $expected != 2 ]]; then
        report_path=$(tail -n 1 "$temp/output")
        [[ $report_path =~ ^\.pod/reports/$story_id-$role_name-[0-9]{8}T[0-9]{6}Z\.md$ && -f $report_path ]] || fail "invalid report path: $report_path"
        [[ ! -s $CALL_LOG.stdin && -f $CALL_LOG.devnull ]] || fail "provider stdin was not /dev/null"
        contains "$CALL_LOG" "Read AGENTS.md, then roles/$role_name.md. Your story is stories/$story_id.md."
        contains "$CALL_LOG" "Write your report to $report_path"
    fi
}
run_role 0 build
equal "$(head -n 1 "$CALL_LOG")" claude
exact "$CALL_LOG" claude-opus-5-5
exact "$CALL_LOG" -p
exact "$CALL_LOG" --dangerously-skip-permissions
printf "provider.build=codex  # override build provider\n" >>pod.config
run_role 2 build
contains "$temp/output" "set tier.codex.strong"
run_role 2 spec --provider codex
contains "$temp/output" "set tier.codex.top"
printf "tier.codex.top=codex-top\ntier.codex.strong=codex-strong\ntier.codex.light=codex-light\n" >>pod.config
run_role 0 build
equal "$(head -n 1 "$CALL_LOG")" codex
exact "$CALL_LOG" codex-strong
exact "$CALL_LOG" exec
exact "$CALL_LOG" danger-full-access
run_role 0 build --provider claude
exact "$CALL_LOG" claude-opus-5-5
run_role 0 spec --provider codex
exact "$CALL_LOG" codex-top
exact "$CALL_LOG" workspace-write
ok "run-role respects explicit provider, role override, default, model tier, and empty models"
printf "effort.codex.strong=high\n" >>pod.config
run_role 0 review --provider codex
exact "$CALL_LOG" "model_reasoning_effort=high"
exact "$report_path" "effort: high"
run_role 0 review --provider claude
exact "$report_path" "effort: xhigh"
printf "effort.codex.strong=extreme\n" >>pod.config
run_role 2 review --provider codex
contains "$temp/output" "invalid effort.codex.strong"
printf "effort.codex.strong=\n" >>pod.config
ok "run-role applies a provider's tier effort in place of the role's"

printf "fallback.claude=on\nfallback.codex=on\n" >>pod.config
run_role 0 build
exact "$CALL_LOG" codex-light
run_role 0 build --provider claude
exact "$CALL_LOG" claude-sonnet-5-5
run_role 0 review --provider claude
exact "$CALL_LOG" claude-opus-5-5
run_role 0 review --provider codex
exact "$CALL_LOG" codex-strong
run_role 0 batch-review --provider codex
exact "$CALL_LOG" codex-top
printf "role.batch-review=strong high read 60\n" >>pod.config
run_role 0 batch-review --provider codex
exact "$CALL_LOG" codex-strong
ok "run-role fallback uses light only for eligible strong-tier roles"

for provider in claude codex; do
    for level in low medium high xhigh max; do
        for sandbox in read write full; do
            printf "role.build=strong %s %s 240\n" "$level" "$sandbox" >>pod.config
            FAKE_MODE="file"
            if [[ $sandbox == read ]]; then FAKE_MODE=final; fi
            run_role 0 build --provider "$provider"
            if [[ $provider == claude ]]; then
                exact "$CALL_LOG" --effort
                exact "$CALL_LOG" "$level"
                exact "$CALL_LOG" --permission-prompts
                if [[ $sandbox != full ]]; then
                    exact "$CALL_LOG" --strict-mcp-config
                    exact "$CALL_LOG" --restricted
                    exact "$CALL_LOG" --no-chrome
                    exact "$CALL_LOG" "mcp__*"
                    contains "$CALL_LOG" "\"disableClaudeAiConnectors\":true"
                    lacks "$CALL_LOG" --dangerously-skip-permissions
                fi
                case $sandbox in
                    read) exact "$CALL_LOG" Read,Glob,Grep; exact "$CALL_LOG" plan ;;
                    write) exact "$CALL_LOG" Read,Glob,Grep,Edit,Write; exact "$CALL_LOG" acceptEdits ;;
                    full) exact "$CALL_LOG" --dangerously-skip-permissions; exact "$CALL_LOG" '{"sandbox":{"enabled":false}}' ;;
                esac
            else
                exact "$CALL_LOG" --ignore-user-config
                exact "$CALL_LOG" "model_reasoning_effort=$level"
                exact "$CALL_LOG" approval_policy=never
                if [[ $sandbox != full ]]; then
                    exact "$CALL_LOG" 'web_search="disabled"'
                    exact "$CALL_LOG" "mcp_servers={}"
                    for feature in apps browser_use computer_use plugins hooks; do exact "$CALL_LOG" "$feature"; done
                fi
                case $sandbox in
                    read) exact "$CALL_LOG" read-only; exact "$CALL_LOG" --output-last-message ;;
                    write)
                        exact "$CALL_LOG" workspace-write
                        exact "$CALL_LOG" sandbox_workspace_write.exclude_slash_tmp=true
                        exact "$CALL_LOG" sandbox_workspace_write.exclude_tmpdir_env_var=true
                        ;;
                    full) exact "$CALL_LOG" danger-full-access ;;
                esac
            fi
            exact "$report_path" "effort: $level"
            exact "$report_path" "sandbox: $sandbox"
        done
    done
done
ok "run-role maps all 30 provider/effort/sandbox combinations and uses /dev/null"

FAKE_MODE=final FAKE_VERDICT=pass
run_role 0 review --provider codex
equal "$(sed -n '1,6p' "$report_path")" "$(printf "role: review\nstory: %s\nprovider: codex\nmodel: codex-strong\neffort: xhigh\nsandbox: read\n" "$story_id")"
grep -Eq "^started: [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$" "$report_path" || fail "missing UTC start"
grep -Eq "^finished: [0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z$" "$report_path" || fail "missing UTC finish"
exact "$report_path" "exit: 0"
exact "$report_path" "verdict: pass"
exact "$report_path" "commits: abc123"
exact "$report_path" "exit: body is unchanged"
lacks "$report_path" incorrect
[[ ! -e ${report_path%.md}.diff ]] || fail "diff written without --base"
git switch -qc review-base
printf "only on base\n" >base-note
git add base-note
git commit -qm "Advance base separately"
git switch -q main
printf "test first\n" >feature-test
git add feature-test
git commit -qm "Test reviewed change" -m "Tests: S-3"
printf "reviewed change\n" >feature-note
git add feature-note
git commit -qm "Add reviewed change"
printf "previous reports should not be in the diff\n" >.pod/reports/old.md
printf "nested review diff should not be in the diff\n" >.pod/reports/old.diff
git add .pod/reports/old.md .pod/reports/old.diff
git commit -qm "Save past reports"
for provider in claude codex; do
    if [[ $provider == claude ]]; then
        run_role 0 review --base review-base --provider claude
    else
        run_role 0 review --provider codex --base review-base
    fi
    diff_path=${report_path%.md}.diff
    {
        git log --reverse --format="%h %s%n%b" review-base..HEAD
        printf "\n"
        git diff --no-ext-diff --no-textconv review-base...HEAD -- . ':(exclude).pod'
    } >"$temp/expected-diff"
    cmp "$temp/expected-diff" "$diff_path" || fail "saved diff does not match history and filtered three-dot diff"
    contains "$diff_path" "Tests: S-3"
    lacks "$diff_path" ".pod/reports/old"
    cmp "$CALL_LOG.diff" "$diff_path" || fail "provider did not receive the saved diff before launch"
    contains "$CALL_LOG" "The change to review is in $diff_path."
    lacks "$report_path" "diff:"
done
ok "run-role gives both read-only providers commit messages and the three-dot diff without .pod"
printf "test first, corrected\n" >feature-test
git commit -qam "Correct the reviewed test" -m "Why: the test read the wrong line; no check is removed" \
    -m "To pass as written: the code would print the line twice, which the story forbids" -m "Test-change: S-3 it read the wrong line"
justified=$(git rev-parse HEAD)
printf "test first, loosened\n" >feature-test
git commit -qam "Loosen the reviewed test" -m "Test-change: S-3 nothing is weakened"
bare=$(git rev-parse HEAD)
run_role 1 review --base review-base --provider claude
diff_path=${report_path%.md}.diff
equal "$(head -n 1 "$diff_path")" "## Test changes: rule on each one (AGENTS.md, Test changes)"
contains "$diff_path" "MISSING: no Why: line. Rule this change invalid."
contains "$diff_path" "MISSING: no To pass as written: line. Rule this change invalid."
equal "$(grep -c "^MISSING:" "$diff_path")" 2
contains "$diff_path" "+test first, loosened"
exact "$report_path" "verdict: failed"
exact "$report_path" "run-role: no test-change ruling for $(git rev-parse --short "$justified")"
exact "$report_path" "run-role: no test-change ruling for $(git rev-parse --short "$bare")"
export FAKE_EXTRA="test-change: ${justified:0:9} valid both lines hold"
run_role 1 review --base review-base --provider codex
exact "$report_path" "verdict: failed"
exact "$report_path" "run-role: no test-change ruling for $(git rev-parse --short "$bare")"
FAKE_EXTRA=$(printf "test-change: %s valid. both lines hold\ntest-change: %s invalid: no Why: line; put the test back" "${justified:0:9}" "${bare:0:7}")
run_role 1 review --base review-base --provider claude
exact "$report_path" "verdict: failed"
exact "$report_path" "run-role: no why for the $(git rev-parse --short "$justified") ruling"
exact "$report_path" "run-role: no real code line for invalid $(git rev-parse --short "$bare")"
FAKE_EXTRA=$(printf "test-change: %s valid. the Why holds and correct code cannot pass it\ntest-change: %s invalid: no Why: line; put the test back\nreal code: %s. print the line once, as the story says" "${justified:0:9}" "${bare:0:7}" "${bare:0:8}")
run_role 1 review --base review-base --provider claude
exact "$report_path" "verdict: changes"
lacks "$report_path" "run-role:"
FAKE_EXTRA=$(printf "test-change: %s valid the Why holds and correct code cannot pass it\ntest-change: %s valid the reason holds against the changed lines" "$justified" "${bare:0:7}")
run_role 0 review --base review-base --provider codex
exact "$report_path" "verdict: pass"
FAKE_EXTRA="test-change: ${justified:0:6} valid too short"
run_role 1 review --base review-base --provider claude
exact "$report_path" "verdict: failed"
FAKE_EXTRA=""
FAKE_VERDICT=pass
run_role 0 batch-review --base review-base --provider codex
git reset -q --hard "$justified^"
ok "run-role lists test changes first and fails a review that does not rule on each one"
FAKE_VERDICT="done" FAKE_MODE=file
run_role 0 build --provider claude
lacks "$CALL_LOG" "real code: lines are your solution"
next_story=S-$((run_number + 1))
printf "verdict: changes\n---\nreal code: abc1234 print the line once\n" >".pod/reports/$next_story-review-20000101T000000Z.md"
printf "verdict: pass\n---\nno rulings\n" >".pod/reports/$next_story-review-20000101T000001Z.md"
run_role 0 build --provider claude
lacks "$CALL_LOG" "real code: lines are your solution"
for role in build fix; do
    next_story=S-$((run_number + 1))
    printf "verdict: pass\n---\nno rulings\n" >".pod/reports/$next_story-review-20000101T000001Z.md"
    printf "verdict: changes\n---\nreal code: abc1234 print the line once\n" >".pod/reports/$next_story-review-20000101T000002Z.md"
    run_role 0 "$role" --provider codex
    contains "$CALL_LOG" "The latest review, .pod/reports/$story_id-review-20000101T000002Z.md, ruled test changes invalid. Its real code: lines are your solution"
done
run_role 0 prd --provider claude
lacks "$CALL_LOG" "real code: lines are your solution"
rm .pod/reports/S-*-review-2000*.md
ok "run-role hands the latest review's real code lines to build and fix"
FAKE_VERDICT=pass FAKE_MODE=final
printf "test first, loosened again\n" >feature-test
git commit -qam "Loosen the test" -m "Why: it misread the page" -m "To pass as written: nothing could" -m "Test-change: S-3 misread"
loosened=$(git rev-parse HEAD)
printf "test first\n" >feature-test
git commit -qam "Put back the test" -m "Restores: ${loosened:0:9}" -m "Test-change: S-3 put back ${loosened:0:9}"
printf "test first\nand a second check\n" >feature-test
git commit -qam "Add a check to the test" -m "Why: the story adds a second line to check" -m "Test-change: S-3 add a check"
added=$(git rev-parse HEAD)
FAKE_EXTRA=$(printf -- "- \`test-change: %s valid the new check is right and nothing is removed\`\r" "${added:0:8}")
export FAKE_EXTRA
run_role 0 review --base review-base --provider claude
diff_path=${report_path%.md}.diff
contains "$diff_path" "ADDITIONS ONLY: no line removed or changed. Check that nothing added skips"
contains "$diff_path" "## Test changes put back exactly (checked by run-role; no ruling needed)"
contains "$diff_path" "put back by"
equal "$(grep -c "^MISSING:" "$diff_path")" 0
exact "$report_path" "verdict: pass"
git reset -q --hard "$loosened"
printf "test first, nearly\n" >feature-test
git commit -qam "Put back most of the test" -m "Restores: ${loosened:0:9}" -m "Test-change: S-3 put back ${loosened:0:9}"
run_role 1 review --base review-base --provider codex
exact "$report_path" "verdict: failed"
exact "$report_path" "run-role: no test-change ruling for $(git rev-parse --short "$loosened")"
exact "$report_path" "run-role: no test-change ruling for $(git rev-parse --short HEAD)"
lacks "${report_path%.md}.diff" "put back by"
FAKE_EXTRA=""
git reset -q --hard "$loosened^"
ok "run-role skips exact put-backs, marks additions, and reads bulleted rulings"
FAKE_VERDICT=pass FAKE_MODE=final FAKE_EXTRA=""
printf "other check\n" >"other test.txt"
git add "other test.txt"
git commit -qm "Add another test" -m "Tests: S-3"
start=$(git rev-parse HEAD)
expect_listed() {
    run_role 1 review --base review-base --provider claude
    local hash
    for hash in "$@"; do exact "$report_path" "run-role: no test-change ruling for $(git rev-parse --short "$hash")"; done
}
printf "test first, weak\n" >feature-test
git commit -qam "Weaken" -m "Why: w" -m "To pass as written: w" -m "Test-change: S-3 w"
weak=$(git rev-parse HEAD)
printf "test first\n" >feature-test
printf "pass\n" >"other test.txt"
git commit -qam "Put back and gut another" -m "Restores: ${weak:0:9}" -m "Test-change: S-3 put back"
expect_listed "$weak" HEAD
git reset -q --hard "$weak"
printf "test first\n" >feature-test
git commit -qam "Put back" -m "Restores: ${weak:0:9}" -m "Test-change: S-3 put back"
first_restore=$(git rev-parse HEAD)
printf "test first, weak\n" >feature-test
git commit -qam "Put back the put-back" -m "Restores: ${first_restore:0:9}" -m "Test-change: S-3 put back"
expect_listed HEAD
lacks "$report_path" "no test-change ruling for $(git rev-parse --short "$weak")"
git reset -q --hard "$start"
printf "pass\n" >"other test.txt"
git commit -qam "Weaken the spaced file" -m "Why: w" -m "To pass as written: w" -m "Test-change: S-3 w"
spaced=$(git rev-parse HEAD)
git commit -q --allow-empty -m "Pretend to put it back" -m "Restores: ${spaced:0:9}" -m "Test-change: S-3 put back"
expect_listed "$spaced" HEAD
git reset -q --hard "$start"
git mv "other test.txt" "other test.disabled"
git commit -qm "Move a test out of collection" -m "Why: w" -m "Test-change: S-3 w"
run_role 1 review --base review-base --provider claude
lacks "${report_path%.md}.diff" "ADDITIONS ONLY"
contains "${report_path%.md}.diff" "MISSING: no To pass as written: line."
git reset -q --hard "$start^"
ok "run-role refuses put-backs that carry other changes, undo a put-back, or miss spaced names"
FAKE_VERDICT=changes
run_role 1 review --provider claude
exact "$report_path" "verdict: changes"
FAKE_VERDICT="changes (2 findings to fix)"
for provider in claude codex; do
    run_role 1 review --provider "$provider"
    exact "$report_path" "verdict: $FAKE_VERDICT"
    exact "$report_path" "exit: 0"
    exact "$report_path" "exit: body is unchanged"
    lacks "$report_path" "No report written"
done
ok "run-role preserves nonempty read-only responses with malformed verdicts"
FAKE_MODE=silent FAKE_EXIT=17
run_role 1 review --provider codex
exact "$report_path" "verdict: failed"
exact "$report_path" "exit: 17"
expect 2 "$kit/run-role" build
expect 2 "$kit/run-role" build ../escape
expect 2 "$kit/run-role" missing S-1
expect 2 "$kit/run-role" build S-1 --provider invalid
rm "$CALL_LOG"
run_role 2 review --base no-such-ref
contains "$temp/output" "invalid base ref: no-such-ref"
run_role 2 review --base
run_role 2 review --base HEAD --base HEAD
lacks pod.config role.orchestrator=
printf "role.orchestrator=strong medium full 600\n" >>pod.config
run_role 2 orchestrator
contains "$temp/output" "orchestrator runs in the founder session"
[[ ! -e $CALL_LOG ]] || fail "run-role started a provider for an invalid invocation"
ok "run-role normalizes all owned fields and returns exit codes 0, 1 and 2"

printf "role.build=strong medium full 1  # use the short test timeout\n" >>pod.config
FAKE_MODE=sleeper FAKE_EXIT=0
run_role 1 build
exact "$report_path" "exit: 124"
exact "$report_path" "verdict: failed"
[[ -s $CALL_LOG.child ]] || fail "fake did not start its child"
exact "$CALL_LOG.term" TERM
/bin/sleep 2
[[ ! -e $CALL_LOG.survived ]] || fail "timeout did not kill the provider child group"
ok "run-role sends TERM on timeout, then kills a child that ignores TERM"

new_repo "$temp/target repo"
target=$PWD
fixture=$temp/kit
mkdir -p "$fixture/roles" "$fixture/guides" "$fixture/templates"
cp -p "$kit/init" "$kit/run-role" "$kit/release" "$kit/pod.config" "$fixture"
cp -pR "$kit/ci" "$kit/hooks" "$fixture"
cp "$kit/templates/pod.yml" "$kit/templates/pod-lock.yml" "$fixture/templates"
printf "process fixture\n" >"$fixture/AGENTS.md"
printf "read AGENTS.md\n" >"$fixture/CLAUDE.md"
printf "role fixture\n" >"$fixture/roles/build.md"
printf "guide fixture\n" >"$fixture/guides/spec.md"
printf "guide fixture\n" >"$fixture/guides/prd.md"
printf "keep me" >AGENTS.md
printf "existing-rule" >.gitignore
expect 0 "$fixture/init" "$target"
equal "$(cat AGENTS.md)" "keep me"
exact .gitignore existing-rule
exact .gitignore .pod/screenshots/
for file in CLAUDE.md roles/build.md guides/spec.md guides/prd.md run-role pod.config hooks/pre-commit hooks/pre-push ci/test-lock.sh release .github/workflows/pod.yml .github/workflows/pod-lock.yml; do
    [[ -f $file ]] || fail "init missed $file"
done
for file in run-role release hooks/pre-commit hooks/pre-push ci/test-lock.sh; do [[ -x $file ]] || fail "not executable: $file"; done
for dir in docs rules stories .pod/reports; do [[ -d $dir ]] || fail "init missed $dir"; done
equal "$(git config --local core.hooksPath)" hooks
expect 0 "$fixture/init" "$target" --force
exact AGENTS.md "process fixture"
equal "$(grep -Fxc -- .pod/screenshots/ .gitignore)" 1
ok "init copies a partial set of roles, preserves files by default, and installs hooks"

new_repo "$temp/release"
export RELEASE_ROOT=$PWD EXPECTED_BACKUPS=1
git init -q --bare "$RELEASE_ROOT/origin.git"
git remote add origin "$RELEASE_ROOT/origin.git"
git branch release
git push -q origin main release
mkdir migrations
printf "first migration\n" >migrations/001.sql
git add migrations
git commit -qm migration
git push -q origin main
cp "$kit/tests/fake-gh.sh" "$temp/roles/bin/gh"
chmod +x "$temp/roles/bin/gh"
cp "$kit/pod.config" .
printf "%s\n" 'release.deploy=yes' 'release.migrations=migrations/*.sql  # SQL migrations' \
    "release.backup=printf \"backed up\\n\" >>\"\$RELEASE_ROOT/backup\"" \
    "release.deployed_commit=cat \"\$RELEASE_ROOT/merged\"" \
    "release.live_check=printf \"healthy\\n\" >\"\$RELEASE_ROOT/live\"" \
    "release.wait_minutes=1  # short deployment timeout" >>pod.config
expect 1 "$kit/release" merge
contains "$temp/output" "run ./release prepare first"
original_config=$(cat pod.config)
printf "release.backup=false\n" >>pod.config
expect 0 "$kit/release" prepare
equal "$(tail -n 1 "$temp/output")" https://example.test/pull/42
[[ ! -e backup ]] || fail "release prepare ran a backup"
expect 1 "$kit/release" merge
contains "$temp/output" "backup failed"
[[ -e open && ! -e merged ]] || fail "release did not leave the PR open after a failed backup"
lacks gh.log "pr merge"
printf "%s\n" "$original_config" >pod.config
expect 0 "$kit/release" prepare
equal "$(tail -n 1 "$temp/output")" https://example.test/pull/42
[[ ! -e backup ]] || fail "repeat prepare ran a backup"
git commit -qm "Advance main" --allow-empty
git push -q origin main
expect 1 "$kit/release" merge
contains "$temp/output" "main has changed"
[[ ! -e backup ]] || fail "stale-head release ran a backup"
expect 0 "$kit/release" prepare
[[ ! -e backup ]] || fail "refresh prepare ran a backup"
expect 0 "$kit/release" merge
exact backup "backed up"
equal "$(wc -l <backup | tr -d " ")" 1
exact live healthy
merged=$(cat merged)
tag=release-$(date -u +%F)-1
equal "$(git rev-parse "$tag")" "$merged"
equal "$(git --git-dir=origin.git rev-parse "$tag")" "$merged"
[[ ! -e RELEASES.md ]] || fail "release created a redundant log"
ok "release rejects stale main and requires migration backup at merge time before tagging the live SHA"
printf "documentation\n" >README.md
git add README.md
git commit -qm docs
git push -q origin main
expect 0 "$kit/release" prepare
equal "$(wc -l <backup | tr -d " ")" 1
expect 0 "$kit/release" merge
tag=release-$(date -u +%F)-2
equal "$(git --git-dir=origin.git rev-parse "$tag")" "$(cat merged)"
ok "release skips backup when migrations have not changed since the last tag"
git commit -qm "Another change" --allow-empty
git push -q origin main
expect 0 "$kit/release" prepare
printf "release.live_check=false\n" >>pod.config
expect 1 "$kit/release" merge
contains "$temp/output" "live check failed"
[[ ! -e RELEASES.md ]] || fail "release created a redundant log"
equal "$(git tag --list "release-$(date -u +%F)-*" | wc -l | tr -d " ")" 2
ok "release does not tag a deployment whose live check fails"
git commit -qm "One more change" --allow-empty
git push -q origin main
expect 0 "$kit/release" prepare
printf "release.deploy=maybe\n" >>pod.config
expect 1 "$kit/release" merge
contains "$temp/output" "set release.deploy to yes or no"
printf "release.deploy=no\nrelease.deployed_commit=\nrelease.live_check=\n" >>pod.config
rm -f live
expect 0 "$kit/release" merge
[[ ! -e live ]] || fail "release ran the live check with release.deploy=no"
equal "$(git tag --list "release-$(date -u +%F)-*" | wc -l | tr -d " ")" 3
ok "release with deploy=no merges and tags without waiting for a deploy"

for role in "$kit"/roles/*.md; do
    words=$(wc -w <"$role" | tr -d " ")
    (( words <= 400 )) || fail "$role has $words words, over 400"
done
ok "every role file is 400 words or fewer"

contains "$kit/AGENTS.md" "sign-in, one account reaching another's data, payments, migrations or secrets is \`fix\` when more than 30% likely"
contains "$kit/AGENTS.md" "never \`set aside\`"
for role in review batch-review; do
    contains "$kit/roles/$role.md" "the 70% rule in AGENTS.md"
    lacks "$kit/roles/$role.md" "more than 70% likely"
    contains "$kit/roles/$role.md" "\`fix\`, \`founder\` or \`set aside\`"
done
ok "the 70% rule has one home, with a 30% bar for high-risk findings"

contains "$kit/guides/prd.md" "every role that uses it"
contains "$kit/guides/prd.md" "a role switch"
contains "$kit/guides/prd.md" "each email the product sends"
contains "$kit/guides/prd.md" 'each screen and state in its own `<section>` with a unique `id`'
contains "$kit/guides/prd.md" "visible without script"
contains "$kit/guides/prd.md" "links to each section"
contains "$kit/roles/prd-check.md" "for every role that reaches it"
contains "$kit/roles/prd-check.md" "and no screen the journeys do not name"
lacks "$kit/roles/prd-check.md" "and nothing else"
ok "the mockup covers every screen for every role, and the check names each gap"
contains "$kit/guides/prd.md" "a product consumers would pay for"
contains "$kit/guides/prd.md" "at most four sizes"
contains "$kit/guides/prd.md" "spacing on a 4/8-pixel scale"
contains "$kit/guides/prd.md" "where those states apply"
contains "$kit/guides/prd.md" "without links"
contains "$kit/roles/prd-check.md" "the guide's mockup rules from the source"
contains "$kit/roles/prd-check.md" "each rule you could not check"
lacks "$kit/roles/prd-check.md" '`fix`'
ok "the mockup guide sets a consumer bar with checkable rules"
contains "$kit/guides/founder.md" "headless Chromium through Playwright"
contains "$kit/guides/founder.md" "1280 and 390 pixels wide"
contains "$kit/guides/founder.md" "Inspect every screenshot"
contains "$kit/guides/founder.md" 'record the findings in `.pod/handoff.md`'
contains "$kit/roles/prd.md" 'mockup findings in `.pod/handoff.md`'
ok "the orchestrator captures and checks each screen at both widths before approval"
contains "$kit/guides/founder.md" "Do you approve the PRD and the mockup?"
contains "$kit/guides/founder.md" "Do you approve the PRD?"
contains "$kit/guides/founder.md" "when there is a mockup"
contains "$kit/guides/founder.md" "Record the requested changes under \`## Founder's words\`"
contains "$kit/guides/founder.md" "Never start \`spec\` before that approval."
contains "$kit/roles/orchestrator.md" "when there is a mockup"
lacks "$kit/roles/orchestrator.md" '`prd` once'
lacks "$kit/roles/prd-check.md" "You do not run again"
contains "$kit/AGENTS.md" "Approve the PRD and mockup"
contains "$kit/README.md" "approve the PRD and mockup"
ok "the PRD stop shows the mockup and loops until the founder approves both"
contains "$kit/roles/prd.md" '`docs/mockup.html`, if it exists'
contains "$kit/roles/prd.md" "On a rerun, change only what"
lacks "$kit/roles/prd.md" "You run once"
ok "PRD reruns read the current mockup and limit changes to the requested revisions"
lacks "$kit/guides/prd.md" "one accent colour"
contains "$kit/guides/prd.md" "Colours are named once and reused on every screen."
ok "the mockup guide leaves the palette to the designer"
