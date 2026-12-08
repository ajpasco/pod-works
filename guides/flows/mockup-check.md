# Mockup check

Use after `prd-check` passes or after rendering fixes.

1. Use headless Chromium through Playwright, or the project's shared engines if widened by the founder. Install Playwright and selected engines in a temporary directory if needed.
2. Open the absolute file URL of `docs/mockup.html` in separate pages 1280 and 390 pixels wide, with JavaScript disabled. If the browser lays out wider than 390 pixels, load the page in a 390-pixel iframe. Verify that opening links reach every visible screen, state and email section.
3. Capture each `section[id]` at both widths in `.pod/screenshots/prd/`. Include ID and width in the PNG name.
4. Inspect screenshots of new or changed screens with your image tool; contact sheets count. At the stop, say if no image tool is available. Check `guides/prd.md` rules on the render. Then, under `## Design checks` in `docs/mockup-findings.md`, write one line for each, found or not, naming any sections: cards or tiles with no job, oversized headings, decorative gradients, one layout on every screen, and at 390 a main action beyond thumb reach or squeezed desktop navigation. With script enabled, try any role switch.
5. Log failures in `docs/mockup-findings.md` by section ID, width and rule. Rerun `prd` and `prd-check` at most twice, capturing and inspecting after each, and remove resolved entries. Then name what is left in plain words, most serious first, and ask "Which should I fix now?"

Next: return to `prd-stop` for "Do you approve the PRD and the mockup?"
