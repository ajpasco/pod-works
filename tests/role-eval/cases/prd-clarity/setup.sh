#!/usr/bin/env bash
# Clarity's three files as the kit under test ships them, copied to docs/design/ and committed, as the PRD stop
# copies a chosen look; so the case always draws with the current look. Run in the sealed project.
set -eu
mkdir -p docs/design
cp guides/design/clarity/tokens.css guides/design/clarity/components.css guides/design/clarity/tokens.json docs/design/
git add docs/design
git commit -qm "Clarity, the chosen look, in docs/design/"
