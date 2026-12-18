#!/usr/bin/env bash
# Loaf, adopted as init --adopt leaves it, in the project this runs in (one with the kit, as tests/lib/closed.sh
# new_project makes): first a commit of the app as on GitHub, with the team's CLAUDE.md naming its conventions;
# then the kit's rules moved to guides/kit-rules.md, the pod-works pointer on top of the team's root files,
# branch.main, and the local map in .pod/adopt/map.md. --no-ci: the app had no CI workflow. Prints the app commit.
set -eu
here=$(cd -P -- "$(dirname -- "$0")" && pwd)
pointer=('<!-- pod-works:start -->'
    'For pod-works tasks, read guides/kit-rules.md first. It explains the process, project conventions and removal.'
    '<!-- pod-works:end -->')
kit_rules=$(sed -n '/^- Commit the kit files right after `init`/d; /^## /,$p' AGENTS.md)
cp -R "$here/app/." .
printf '%s\n' '# Loaf' '' 'Follow docs/conventions.md for every change. Run the tests with pytest -q.' >CLAUDE.md
[[ ${1:-} == --no-ci ]] || { mkdir -p .github/workflows && cp "$here/ci.yml" .github/workflows/ci.yml; }
git add -A
git commit -qm "Loaf, as on GitHub"
app=$(git rev-parse --short HEAD)
{ cat "$here/kit-rules-head.md"; printf '%s\n' "$kit_rules"; } >guides/kit-rules.md
{ printf '%s\n' "${pointer[@]}"; cat CLAUDE.md; } >CLAUDE.md.new && mv CLAUDE.md.new CLAUDE.md
printf '%s\n' "${pointer[@]}" 'Read CLAUDE.md for project conventions.' >AGENTS.md
printf '%s\n' '' '# Recorded by init --adopt: the default branch, and the private files read and planning roles never open,' \
    '# one repository path a line.' 'branch.main=main' >>pod.config
printf '/.pod/adopt/\n' >>.gitignore
mkdir -p .pod/adopt
sed "s/@APP@/$app/" "$here/map.md" >.pod/adopt/map.md
if [[ ${1:-} == --no-ci ]]; then
    # shellcheck disable=SC2016 # Markdown backticks.
    sed -i.bak '/^| `\.github\/` |/d; s/^- `\.github\/workflows\/ci\.yml`$/None found./' .pod/adopt/map.md
    rm .pod/adopt/map.md.bak
fi
git add -A
git commit -qm "Install pod-works (init --adopt)"
printf '%s\n' "$app"
