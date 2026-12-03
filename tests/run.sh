#!/usr/bin/env bash
set -eu

kit=$(cd -P -- "$(dirname -- "$0")/.." && pwd)
temp=$(mktemp -d)
trap 'rm -rf "$temp"' EXIT
export GIT_CONFIG_NOSYSTEM=1 GIT_CONFIG_GLOBAL=/dev/null
export GIT_AUTHOR_NAME="Kit test" GIT_AUTHOR_EMAIL=kit@example.test
export GIT_COMMITTER_NAME="$GIT_AUTHOR_NAME" GIT_COMMITTER_EMAIL="$GIT_AUTHOR_EMAIL"
unset GH_REPO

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
mkdir -p ci hooks roles guides .github/workflows
kit_paths=(AGENTS.md CLAUDE.md roles/review.md guides/spec.md run-role release hooks/pre-commit
    ci/test-lock.sh .github/workflows/pod.yml .github/workflows/pod-lock.yml pod.config)
for file in "${kit_paths[@]}"; do printf "installed kit\n" >"$file"; done
cp "$kit/templates/pod.yml" .github/workflows/pod.yml
git add -A
git commit -qm "Add the kit"
base=$(git rev-parse HEAD)
git update-ref refs/remotes/origin/main "$base"
git branch batch/example
git switch -qc story/S-1
check_kit() {
    local expected=$1
    shift
    BASE_REF=$1 HEAD_REF=$2 expect "$expected" "$kit/ci/test-lock.sh" "$3" "${4:-HEAD}"
}

for file in "${kit_paths[@]}"; do
    printf "changed kit\n" >"$file"
    git commit -qam "Edit the kit"
    check_kit 1 batch/example story/S-1 "$base"
    contains "$temp/output" "$file"
    git commit --amend -qm "Edit the kit" -m "Kit-change: self-declared"
    check_kit 1 batch/example story/S-1 "$base"
    git reset -q --hard "$base"
done
mkdir -p roles/sub
printf "new role\n" >"roles/sub/new role.md"
git add roles
git commit -qm "Add a role"
check_kit 1 batch/example story/S-1 "$base"
contains "$temp/output" new
mkdir roles-extra
printf "project material\n" >roles-extra/file
git add roles-extra
git reset -q --soft "$base"
git reset -q -- roles
git commit -qm "Add a project file with a similar prefix"
check_kit 0 batch/example story/S-1 "$base"
rm -rf roles/sub
git rm -q .github/workflows/pod-lock.yml
git commit -qm "Remove the lock workflow"
check_kit 1 batch/example story/S-1 "$base"
ok "kit lock covers every installed path, additions under prefixes and deletions"

for file in .agents/skills/steer/SKILL.md .codex/config.toml .claude/settings.json .mcp.json CLAUDE.local.md AGENTS.override.md; do
    git reset -q --hard "$base"
    mkdir -p "$(dirname "$file")"
    printf "project agent configuration\n" >"$file"
    git add "$file"
    git commit -qm "Configure the agent from a story" -m "Kit-change: self-declared"
    check_kit 1 batch/example story/S-1 "$base"
    check_kit 1 batch/example story/S-0 "$base"
    contains "$temp/output" "$file"
done
git reset -q --hard "$base"
mkdir -p .pod
printf "fallback.claude=on\n" >.pod/fallback
git add .pod/fallback
git commit -qm "Try to track fallback"
for target_ref in main batch/example release; do
    check_kit 1 "$target_ref" story/S-1 "$base"
    contains "$temp/output" .pod/fallback
done
ok "the lock refuses project agent configuration in story PRs and tracked fallback on all targets"

mkdir "$temp/kit-bin"
cp "$kit/tests/fake-gh.sh" "$temp/kit-bin/gh"
chmod +x "$temp/kit-bin/gh"
check_story_zero() {
    PATH="$temp/kit-bin:$PATH" GH_REPO=example/project FAKE_STORY_ZERO_MERGE=$2 \
        check_kit "$1" batch/example story/S-0 "$3"
}
git switch -qc story/S-0 "$base"
printf "project checks\n" >.github/workflows/pod.yml
printf "release.deploy=no\n" >release.config
git add .github/workflows/pod.yml release.config
git commit -qm "Set up the project checks"
check_kit 1 batch/example story/S-0 "$base"
git commit --amend -qm "Set up the project checks" -m "Kit-change: fill in the project checks"
check_story_zero 0 "" "$base"
check_kit 1 batch/example story/S-9 "$base"
check_kit 1 batch/example story/S-00 "$base"
check_kit 1 main batch/example "$base"
git switch -q batch/example
git merge -q --no-ff --no-edit story/S-0
git update-ref refs/remotes/origin/batch/example HEAD
check_kit 1 main batch/example "$base"
story_zero_merge=$(git rev-parse HEAD)
check_batch_main() {
    PATH="$temp/kit-bin:$PATH" GH_REPO=example/project FAKE_STORY_ZERO_MERGE=$2 \
        check_kit "$1" main batch/example "$base"
}
check_batch_main 0 "$story_zero_merge"
check_batch_main 1 "$(git rev-parse story/S-0)"
printf "later workflow edit\n" >.github/workflows/pod.yml
git commit -qam "Change the workflow after Story 0" -m "Kit-change: later work"
git update-ref refs/remotes/origin/batch/example HEAD
check_batch_main 1 "$story_zero_merge"
git switch -qc retry-zero "$story_zero_merge"
printf "workflow correction\n" >.github/workflows/pod.yml
git commit -qam "Correct project CI" -m "Kit-change: correct the project command"
check_story_zero 1 "$story_zero_merge" "$story_zero_merge"
check_kit 1 batch/example story/B-1 "$story_zero_merge"
git switch -qc fix-project-ci "$base"
git checkout retry-zero -- .github/workflows/pod.yml
git commit -qm "Correct project CI on main" -m "Kit-change: correct the project command"
check_kit 0 main fix-project-ci "$base"
fixed_ci=$(git rev-parse HEAD)
git update-ref refs/remotes/origin/main "$fixed_ci"
git switch -qc deliver-ci-fix "$story_zero_merge"
expect 1 git merge --no-ff --no-commit "$fixed_ci"
git checkout --theirs -- .github/workflows/pod.yml
git add .github/workflows/pod.yml
git commit -qm "Sync the corrected CI from main"
check_kit 0 batch/example deliver-ci-fix "$story_zero_merge"
git update-ref refs/remotes/origin/batch/example HEAD
BASE_REF=main HEAD_REF=batch/example GH_REPO=example/project FAKE_STORY_ZERO_MERGE=$story_zero_merge \
    PATH="$temp/kit-bin:$PATH" expect 0 "$kit/ci/test-lock.sh" "$fixed_ci" HEAD
git switch -q story/S-0
printf "alter the reviewer too\n" >roles/review.md
git commit -qam "Change another kit file" -m "Kit-change: alter the reviewer"
check_kit 1 batch/example story/S-0 "$base"
ok "Story 0 can configure only pod.yml and its canonical batch can bring it to main"

git switch -qc publish-first-batch "$base"
git merge -q --no-ff --no-edit "$story_zero_merge"
configured_main=$(git rev-parse HEAD)
git update-ref refs/remotes/origin/main "$configured_main"
git switch -qc pretend-story-zero "$configured_main"
printf "weakened project checks\n" >.github/workflows/pod.yml
git commit -qam "Pretend to set up CI again" -m "Kit-change: change the established checks"
PATH="$temp/kit-bin:$PATH" GH_REPO=example/project FAKE_STORY_ZERO_MERGE="" \
    check_kit 1 batch/second story/S-0 "$configured_main"
git switch -qc batch/second "$configured_main"
git merge -q --no-ff --no-edit pretend-story-zero
second_zero_merge=$(git rev-parse HEAD)
git update-ref refs/remotes/origin/batch/second HEAD
PATH="$temp/kit-bin:$PATH" GH_REPO=example/project FAKE_STORY_ZERO_MERGE="$second_zero_merge" \
    check_kit 1 main batch/second "$configured_main"
contains "$temp/output" "Story 0 cannot replace main's configured workflow"
git switch -qc approve-ci-fix "$configured_main"
printf "new approved project checks\n" >.github/workflows/pod.yml
git commit -qam "Fix established CI through main" -m "Kit-change: fix established CI"
check_kit 0 main approve-ci-fix "$configured_main"
ok "a later batch cannot reopen Story 0 after main has configured its checks"

git switch -qc upgrade-before-ci "$base"
printf "updated guide\n" >guides/spec.md
git commit -qam "Upgrade the guide without configuring project checks" -m "Kit-change: upgrade to v1.2"
starter_upgrade=$(git rev-parse HEAD)
git update-ref refs/remotes/origin/main "$starter_upgrade"
git switch -qc sync-before-ci "$story_zero_merge"
git merge -q --no-ff --no-edit "$starter_upgrade"
check_kit 0 batch/example sync-before-ci "$story_zero_merge"
git update-ref refs/remotes/origin/batch/example HEAD
BASE_REF=main HEAD_REF=batch/example GH_REPO=example/project FAKE_STORY_ZERO_MERGE=$story_zero_merge \
    PATH="$temp/kit-bin:$PATH" expect 0 "$kit/ci/test-lock.sh" "$starter_upgrade" HEAD

git switch -qc upgrade "$base"
printf "new reviewer\n" >roles/review.md
printf "new lock\n" >ci/test-lock.sh
printf "upgraded workflow\n" >.github/workflows/pod.yml
git commit -qam "Install kit v1.2"
check_kit 1 main upgrade "$base"
git commit --amend -qm "Install kit v1.2" -m "Kit-change: upgrade to v1.2"
check_kit 0 main upgrade "$base"
upgrade=$(git rev-parse HEAD)
printf "project release settings\n" >release.config
git add release.config
git commit -qm "Also change the project"
check_kit 1 main upgrade "$base"
git reset -q --hard "$upgrade"
git update-ref refs/remotes/origin/main "$upgrade"
check_kit 0 release main "$base"
check_kit 1 release upgrade "$base"
git switch -qc batch/active "$base"
printf "batch product work\n" >app
git add app
git commit -qm "Build in the running batch"
batch=$(git rev-parse HEAD)
git switch -qc sync-main
git merge -q --no-ff --no-edit refs/remotes/origin/main
check_kit 0 batch/active sync-main "$batch"
printf "slightly different reviewer\n" >roles/review.md
git commit -qam "Edit after syncing" -m "Kit-change: upgrade to v1.2"
check_kit 1 batch/active sync-main "$batch"
git reset -q --hard HEAD^
chmod +x roles/review.md
git add roles/review.md
git commit -qm "Alter a kit file mode"
check_kit 1 batch/active sync-main "$batch"
git switch -qc lookalike "$batch"
git cherry-pick "$upgrade" >/dev/null
git commit --amend -qm "Copy kit without bringing in main" -m "Kit-change: upgrade to v1.2"
check_kit 1 batch/active lookalike "$batch"
git switch -qc sync-conflict "$story_zero_merge"
expect 1 git merge --no-ff --no-commit refs/remotes/origin/main
git checkout --theirs -- .github/workflows/pod.yml
git add .github/workflows/pod.yml
git commit -qm "Resolve the kit workflow to match main"
check_kit 0 batch/example sync-conflict "$story_zero_merge"
git switch -qc keep-story-ci "$story_zero_merge"
expect 1 git merge --no-ff --no-commit refs/remotes/origin/main
git checkout --ours -- .github/workflows/pod.yml
git add .github/workflows/pod.yml
git commit -qm "Sync kit while preserving the batch's working CI"
check_kit 0 batch/example keep-story-ci "$story_zero_merge"
git update-ref refs/remotes/origin/batch/example HEAD
BASE_REF=main HEAD_REF=batch/example GH_REPO=example/project FAKE_STORY_ZERO_MERGE=$story_zero_merge \
    PATH="$temp/kit-bin:$PATH" expect 1 "$kit/ci/test-lock.sh" "$upgrade" HEAD
contains "$temp/output" "Story 0 cannot replace main's configured workflow"
printf "a third workflow\n" >.github/workflows/pod.yml
git commit -qam "Make an unapproved CI change" -m "Kit-change: a third version"
check_kit 1 batch/example keep-story-ci "$story_zero_merge"
ok "kit-only upgrades go through main and only exact main imports reach a running batch or release"

git switch -qc detour "$upgrade"
printf "temporary kit edit\n" >guides/spec.md
git commit -qam "Edit the kit temporarily" -m "Kit-change: temporary edit"
git revert --no-edit HEAD >/dev/null
check_kit 1 batch/active detour "$upgrade"
git switch -qc pre-upgrade "$base"
printf "older branch's app\n" >old-app
git add old-app
git commit -qm "Work on the app before the upgrade"
git switch -qc stale-merge "$upgrade"
git merge -q --no-ff --no-commit pre-upgrade
git restore --source="$base" --staged --worktree -- roles/review.md
git commit -qm "Bring back the older reviewer in the merge"
check_kit 1 batch/active stale-merge "$upgrade"
contains "$temp/output" roles/review.md
git switch -q --orphan unrelated
mkdir -p ci
printf "different kit\n" >ci/test-lock.sh
git add ci/test-lock.sh
git commit -qm "Start an unrelated root with a kit file"
git merge -q --allow-unrelated-histories --no-commit -s ours "$base"
git commit -qm "Keep an unrelated kit file over the installed one"
check_kit 1 batch/active unrelated "$base"
contains "$temp/output" ci/test-lock.sh
ok "reverted edits, quiet merge downgrades and kit files from unrelated roots are refused"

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
printf "fallback.claude=on\n" >.pod/fallback
git add .pod/fallback
expect 1 "$kit/hooks/pre-commit"
contains "$temp/output" "fallback"
git reset -q -- .pod/fallback
ok "pre-commit rejects env files, screenshots and the local fallback switch"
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
mkdir -p bin stories roles guides rules
cp "$kit/AGENTS.md" .
cp "$kit"/roles/*.md roles/
cp "$kit"/guides/*.md guides/
cp "$kit/tests/fake-provider.sh" bin/claude
cp "$kit/tests/fake-provider.sh" bin/codex
cp "$kit/tests/fake-sleep.sh" bin/sleep
chmod +x bin/*
export PATH="$PWD/bin:$PATH" CALL_LOG="$PWD/provider.log"
export FAKE_MODE="file" FAKE_VERDICT="done" FAKE_EXIT=0
export CLAUDECODE=1
grep -v -e "^tier\.codex\." -e "^effort\." "$kit/pod.config" >pod.config
printf "tier.codex.top=\ntier.codex.strong=\ntier.codex.light=\n" >>pod.config
printf "trusted story\n" >stories/S-900.md
printf "trusted stack rule\n" >rules/stack.md
git add AGENTS.md roles guides rules stories pod.config
git commit -qm "Install trusted role policies"
git worktree add -qb batch/roles "$temp/trusted roles"
launcher="$temp/trusted roles/run-role"
cp "$kit/run-role" "$launcher"
trust_config() {
    cp pod.config "$temp/trusted roles/pod.config"
    git -C "$temp/trusted roles" add pod.config
    git -C "$temp/trusted roles" commit -qm "Configure a trusted role"
}
run_number=0
run_role() {
    local expected=$1 role_name=$2
    shift 2
    run_number=$((run_number + 1))
    story_id=S-$run_number
    printf "story fixture\n" >"stories/$story_id.md"
    rm -f "$CALL_LOG.devnull"
    printf "stdin must not reach provider\n" >run-input
    expect "$expected" "$launcher" "$role_name" "$story_id" "$@" <run-input
    if [[ $expected != 2 ]]; then
        report_path=$(tail -n 1 "$temp/output")
        [[ $report_path =~ ^\.pod/reports/$story_id-$role_name-[0-9]{8}T[0-9]{6}Z\.md$ && -f $report_path ]] || fail "invalid report path: $report_path"
        [[ ! -s $CALL_LOG.stdin && -f $CALL_LOG.devnull ]] || fail "provider stdin was not /dev/null"
        contains "$CALL_LOG" "/AGENTS.md"
        contains "$CALL_LOG" "/roles/$role_name.md"
        contains "$CALL_LOG" "The project worktree is"
        contains "$CALL_LOG" "/$report_path\""
    fi
}
run_role 0 build
equal "$(head -n 1 "$CALL_LOG")" claude
exact "$CALL_LOG" claude-opus-5-5
exact "$CALL_LOG" -p
exact "$CALL_LOG" --dangerously-skip-permissions
printf "provider.build=codex  # override build provider\n" >>pod.config
trust_config
run_role 2 build
contains "$temp/output" "set tier.codex.strong"
run_role 2 spec --provider codex
contains "$temp/output" "set tier.codex.top"
printf "tier.codex.top=codex-top\ntier.codex.strong=codex-strong\ntier.codex.light=codex-light\n" >>pod.config
trust_config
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
trust_config
run_role 0 review --provider codex
exact "$CALL_LOG" "model_reasoning_effort=high"
exact "$report_path" "effort: high"
run_role 0 review --provider claude
exact "$report_path" "effort: xhigh"
printf "effort.codex.strong=extreme\n" >>pod.config
trust_config
run_role 2 review --provider codex
contains "$temp/output" "invalid effort.codex.strong"
printf "effort.codex.strong=\n" >>pod.config
trust_config
ok "run-role applies a provider's tier effort in place of the role's"

mkdir -p "$temp/trusted roles/.pod"
printf "fallback.claude=on\nfallback.codex=on\n" >"$temp/trusted roles/.pod/fallback"
mkdir -p .pod
printf "fallback.codex=bad\n" >.pod/fallback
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
trust_config
run_role 0 batch-review --provider codex
exact "$CALL_LOG" codex-strong
printf "fallback.codex=bad\n" >"$temp/trusted roles/.pod/fallback"
run_role 2 build --provider codex
contains "$temp/output" "set fallback.codex to on or off in .pod/fallback"
rm "$temp/trusted roles/.pod/fallback" .pod/fallback
ok "run-role fallback uses the launcher checkout and downgrades only eligible strong-tier roles"

for provider in claude codex; do
    for level in low medium high xhigh max; do
        for sandbox in read write full; do
            printf "role.build=strong %s %s 240\n" "$level" "$sandbox" >>pod.config
            trust_config
            FAKE_MODE="file"
            if [[ $sandbox == read ]]; then FAKE_MODE=final; fi
            run_role 0 build --provider "$provider"
            if [[ $provider == claude ]]; then
                exact "$CALL_LOG" --effort
                exact "$CALL_LOG" "$level"
                exact "$CALL_LOG.env" "CLAUDE_CODE_DISABLE_CLAUDE_MDS=1"
                exact "$CALL_LOG" --add-dir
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
                lacks "$CALL_LOG" --skip-git-repo-check
                exact "$CALL_LOG" project_doc_max_bytes=0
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

for provider in claude codex; do
    for full_role in qa fix; do
        FAKE_MODE=file FAKE_VERDICT="done"
        run_role 0 "$full_role" --provider "$provider" --base batch/roles
        [[ ! -e ${report_path%.md}.diff ]] || fail "$full_role wrote a policy-only diff"
        project_root=$(git rev-parse --show-toplevel)
        contains "$CALL_LOG" "The project worktree is \"$project_root\"."
        contains "$CALL_LOG" "Resolve every relative project path against that worktree"
        contains "$CALL_LOG" "Save screenshots in \"$project_root/.pod/screenshots/$story_id/\"."
        if [[ $provider == claude ]]; then
            exact "$CALL_LOG" --setting-sources
            exact "$CALL_LOG" user
        else
            exact "$CALL_LOG" --skip-git-repo-check
            for feature in apps browser_use computer_use plugins hooks; do exact "$CALL_LOG" "$feature"; done
            exact "$CALL_LOG" 'mcp_servers={}'
        fi
        lacks "$CALL_LOG.cwd" "$PWD"
    done
done
ok "full QA and fix use isolated launch roots, disable project customization and skip policy-only diffs"
contains "$kit/roles/qa.md" "headless Chromium with Playwright"
contains "$kit/roles/qa.md" "1280 and 390"
contains "$kit/roles/qa.md" "page.screenshot"
ok "web QA documents its headless browser, both viewport widths and screenshot capture"

FAKE_MODE=final FAKE_VERDICT=pass
git tag batch/roles HEAD
printf "worktree changes the rules\n" >rules/stack.md
printf "worktree changes the story\n" >stories/S-900.md
git add rules/stack.md stories/S-900.md
git commit -qm "Change inputs in the reviewed worktree"
for provider in claude codex; do
    expect 0 "$launcher" review S-900 --base batch/roles --provider "$provider"
    report_path=$(tail -n 1 "$temp/output")
    exact "$CALL_LOG.story" "trusted story"
    exact "$CALL_LOG.rule" "trusted stack rule"
    contains "$CALL_LOG" '/policy/stories/S-900.md'
    contains "$CALL_LOG" '/policy/rules'
    lacks "$CALL_LOG.cwd" "$PWD"
    exact "$report_path" "sandbox: read"
done
git tag -d batch/roles >/dev/null
git reset -q --hard HEAD^
git tag tag-only HEAD
expect 2 "$launcher" review S-900 --base tag-only
git tag refs/heads/ref-lookalike HEAD
expect 2 "$launcher" review S-900 --base ref-lookalike
expect 2 "$launcher" review S-900 --base refs/heads/ref-lookalike
base_policy=$(git show-ref --verify --hash refs/heads/batch/roles)
git replace "$base_policy" HEAD
expect 0 "$launcher" review S-900 --base batch/roles --provider codex
exact "$CALL_LOG.story" "trusted story"
git replace -d "$base_policy" >/dev/null
ok "explicit bases resolve branch names and review pinned story and stack rules"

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
# The fake reads the actual files while the provider is running, before scratch cleanup.
for file in AGENTS.md roles/review.md guides/spec.md; do
    printf "worktree instructions\n" >"$file"
done
printf "tier.codex.strong=worktree-model\nrole.review=light low full 60\n" >>pod.config
printf "dirty launcher policy\n" >"$temp/trusted roles/roles/review.md"
git add AGENTS.md roles/review.md guides/spec.md pod.config
git commit -qm "Change the instructions and reviewer model in the worktree"
for provider in claude codex; do
    run_role 0 review --provider "$provider"
    cmp "$kit/AGENTS.md" "$CALL_LOG.agents"
    cmp "$kit/roles/review.md" "$CALL_LOG.role"
    cmp "$kit/guides/spec.md" "$CALL_LOG.guide"
    exact "$report_path" "sandbox: read"
    lacks "$CALL_LOG" worktree-model
done
git reset -q --hard HEAD^
git -C "$temp/trusted roles" restore roles/review.md
git ls-tree -r --name-only refs/heads/batch/roles | grep -Fxq .pod/fallback && fail "fallback is tracked"
ok "run-role uses the batch policies and models when the worktree changes its judge"
git switch -qc review-base refs/heads/batch/roles
printf "explicit reviewer\n" >roles/review.md
printf "explicit guide\n" >guides/spec.md
printf "explicit rules\n" >AGENTS.md
printf "tier.codex.strong=explicit-model\n" >>pod.config
git add AGENTS.md roles/review.md guides/spec.md pod.config
git commit -qm "Set distinct policies on the explicit base"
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
    exact "$CALL_LOG.role" "explicit reviewer"
    exact "$CALL_LOG.guide" "explicit guide"
    exact "$CALL_LOG.agents" "explicit rules"
    if [[ $provider == codex ]]; then exact "$CALL_LOG" explicit-model; fi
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
    contains "$CALL_LOG" "/$diff_path\"."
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
contains "$diff_path" '## Test changes: rule on each one ("'
contains "$diff_path" '/policy/AGENTS.md", Rules for all work)'
lacks "$diff_path" '(AGENTS.md, Test changes)'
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
    contains "$CALL_LOG" "/.pod/reports/$story_id-review-20000101T000002Z.md\", ruled test changes invalid. Its real code: lines are your solution"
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
expect 2 "$launcher" build
expect 2 "$launcher" build ../escape
expect 2 "$kit/run-role" missing S-1
expect 2 "$launcher" build S-1 --provider invalid
rm "$CALL_LOG"
run_role 2 review --base no-such-ref
contains "$temp/output" "invalid base ref: no-such-ref"
run_role 2 review --base
run_role 2 review --base HEAD --base HEAD
cp "$kit/run-role" ./run-role
expect 2 ./run-role review S-4
contains "$temp/output" "start from a batch checkout or pass --base"
FAKE_MODE=final FAKE_EXIT=0 FAKE_VERDICT=pass
expect 0 ./run-role review S-4 --base review-base --provider codex
rm ./run-role "$CALL_LOG"
lacks pod.config role.orchestrator=
printf "role.orchestrator=strong medium full 600\n" >>pod.config
run_role 2 orchestrator
contains "$temp/output" "orchestrator runs in the founder session"
[[ ! -e $CALL_LOG ]] || fail "run-role started a provider for an invalid invocation"
ok "run-role normalizes all owned fields and returns exit codes 0, 1 and 2"

printf "role.build=strong medium full 1  # use the short test timeout\n" >>pod.config
trust_config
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
git check-ignore -q -- .pod/fallback || fail "init did not ignore the local fallback switch"
[[ ! -e release.config ]] || fail "init copied project-owned release settings"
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

new_repo "$temp/real-kit-install"
expect 0 "$kit/init" "$PWD"
expect 0 "$kit/ci/test-lock.sh" --kit-paths
while IFS= read -r installed; do
    if [[ -d $installed ]]; then
        find "$installed" -type f
    else
        [[ -f $installed ]] || fail "kit lock names a file init did not install: $installed"
        printf "%s\n" "$installed"
    fi
done <"$temp/output" | LC_ALL=C sort >"$temp/locked-kit"
git add -A
git ls-files -- . ':(exclude).gitignore' | LC_ALL=C sort >"$temp/installed-kit"
cmp "$temp/installed-kit" "$temp/locked-kit" || fail "kit lock and init disagree on installed paths"
ok "the lock covers exactly the kit files installed by init"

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
printf "release.deploy=maybe\n" >>pod.config
printf "%s\n" 'release.deploy=yes' 'release.migrations=migrations/*.sql  # SQL migrations' \
    "release.backup=printf \"backed up\\n\" >>\"\$RELEASE_ROOT/backup\"" \
    "release.deployed_commit=cat \"\$RELEASE_ROOT/merged\"" \
    "release.live_check=printf \"healthy\\n\" >\"\$RELEASE_ROOT/live\"" \
    "release.wait_minutes=1  # short deployment timeout" >>release.config
expect 1 "$kit/release" merge
contains "$temp/output" "run ./release prepare first"
original_config=$(cat release.config)
printf "release.backup=false\n" >>release.config
expect 0 "$kit/release" prepare
equal "$(tail -n 1 "$temp/output")" https://example.test/pull/42
[[ ! -e backup ]] || fail "release prepare ran a backup"
expect 1 "$kit/release" merge
contains "$temp/output" "backup failed"
[[ -e open && ! -e merged ]] || fail "release did not leave the PR open after a failed backup"
lacks gh.log "pr merge"
printf "%s\n" "$original_config" >release.config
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
printf "release.live_check=false\n" >>release.config
expect 1 "$kit/release" merge
contains "$temp/output" "live check failed"
[[ ! -e RELEASES.md ]] || fail "release created a redundant log"
equal "$(git tag --list "release-$(date -u +%F)-*" | wc -l | tr -d " ")" 2
ok "release does not tag a deployment whose live check fails"
git commit -qm "One more change" --allow-empty
git push -q origin main
expect 0 "$kit/release" prepare
printf "release.deploy=maybe\n" >>release.config
expect 1 "$kit/release" merge
contains "$temp/output" "set release.deploy to yes or no"
printf "release.deploy=no\nrelease.deployed_commit=\nrelease.live_check=\n" >>release.config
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

for role in review batch-review; do
    contains "$kit/roles/$role.md" "\`.github/\`"
    contains "$kit/roles/$role.md" "\`release.config\`"
done
contains "$kit/README.md" 'project pull request'
contains "$kit/README.md" "into \`main\`"
contains "$kit/README.md" 'ignored'
equal "$(grep -c '^## Upgrading to v1.2$' "$kit/README.md")" 1
ok "review roles flag project workflow and release settings, and the upgrade notes describe migration"
