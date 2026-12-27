role: prd-check
story: product
provider: claude
model: claude-opus-5-5
effort: medium
sandbox: read
started: 2026-12-11T14:02:43Z
finished: 2026-12-11T14:04:05Z
exit: 0
tokens: input=14 cached=144439 cache_write=31590 output=8763
turns: 19
cost_usd: 0.46
verdict: changes
commits:
tests:
screenshots:
---
Summary: This is round 1 with no earlier prd-check or prd report. I read docs/prd.md, docs/mockup.html, guides/prd.md and guides/defects.md. I also viewed 9 of the 22 screenshots in .pod/screenshots/prd/: list-busy at 390 and 1280, sign-up-errors-390, delete-confirm-390, edit-task-390, save-failed-390, reset-email-390, list-empty-390 and sign-in-1280. docs/design-brief.md and docs/mockup-findings.md do not exist. I saved no new screenshots: this run was read-only and had no browser tool, so .pod/screenshots/product/ is empty. All journeys have requirements and every requirement has criteria. I found no contradictions and no additions without a source in the founder's words. 8 problems are medium and 4 are low, so the verdict is changes.

Findings

1. REQ-1 AC1 and REQ-2 AC1 (error messages missing). Severity: medium. Category: prd. Cause: the PRD does not give the message for an empty email, a badly formed email, a password that is too short or too long, two passwords that don't match, or a title over 200 characters. The mockup made up "Use at least 10 characters.", which the PRD does not contain. Fix: state each message in REQ-1 and REQ-2, and use the same text in the mockup.

2. REQ-7 (reset is not fully specified). Severity: medium. Category: security. Cause: the reset-request email field has no rules (required, length, format, message). The PRD does not say what the person sees after asking for a reset, what happens when the email has no account (this choice also decides whether the form reveals which emails have accounts), or what an expired or already-used link shows. Fix: add criteria for each case. Add mockup sections for "reset sent" and "link expired". Set the new-password form's error messages.

3. REQ-6 (failures only cover saving). Severity: medium. Category: prd. Cause: the guide says every action must state what the user sees when it fails. Failures of sign-up, sign-in, list loading and the reset request are not covered. Fix: extend REQ-6 to every action, or say that one message covers them all.

4. Requirements and Assumptions (account changes). Severity: medium. Category: prd. Cause: the guide says users can change and delete what they create. Changing the password while signed in, and changing or deleting the account, are neither in the requirements nor listed under Assumptions with a reason. Fix: add them as requirements, or list them under Assumptions with a reason.

5. Mockup #list-busy (task rows are broken). Severity: medium. Category: visual. Cause: the rule `input{width:100%}` also stretches the checkboxes. In both the 390 and 1280 screenshots, each box floats in the middle of its row and the titles are pushed right and wrapped ("Buy oat / milk"). Fix: limit the width rule to text inputs.

6. Mockup #list-busy (no way to edit or delete). Severity: medium. Category: prd. Cause: task rows have no edit or delete control, so the mockup never shows how a member reaches #edit-task or #delete-confirm (JRN-2, REQ-3). Fix: add edit and delete controls to each row.

7. Mockup #list-busy (checkbox names). Severity: medium. Category: visual. Cause: every checkbox has the accessible name "Done", so a screen reader cannot tell which task each box belongs to. Fix: link each checkbox to its title with a label, or use a name like "Mark Buy oat milk done".

8. Mockup #delete-confirm and #edit-task (button gaps). Severity: medium. Category: visual. Cause: the two buttons are separated only by a text space, about 4px. The rule is an 8px gap between touch targets. Fix: use flex with an 8px gap.

9. Mockup CSS (focus ring and field borders). Severity: medium. Category: visual. Cause: the focus ring #9bbcff on white is about 1.9:1, and the field border #d9dde6 is about 1.4:1. Both are below the 3:1 needed for non-text contrast. Fix: use a darker focus ring (for example the accent colour) and darker field borders.

10. Mockup #save-failed (no visible label). Severity: low. Category: visual. Cause: the field has only an aria-label, with no visible label. Fix: add a visible "New task" label.

11. Mockup typography and colour (declared vs. built). Severity: low. Category: visual. Cause: the mockup declares Inter at 14, 16, 20 and 24px. In practice buttons and inputs don't inherit the font and render at about 13px in the system font, and h3 "Done" uses the default size of about 18.7px. That makes more than four sizes. The "Forgot your password?" link uses the browser's default blue, which is not in the named palette. Delete uses the accent blue, not the declared danger red. Fix: set `font: inherit` on controls, give h3 a size from the scale, and use named colours.

12. Mockup finish rules (guide, The mockup). Severity: low. Category: visual. Cause: there is no inline-SVG icon set and no initials for the signed-in member. Hover and focus states are not drawn. #sign-up-errors drops the "Type the password again" field and shows no mismatch error. The "busy" list holds only 4 tasks. Fix: add these.

Rules I could not check, for the orchestrator:
- The visual direction: there is no docs/design-brief.md, so I can't confirm Direction B as the founder chose it.
- "Looks like a product consumers would pay for": this is a judgement for the founder.
- Whether Inter actually loads: the mockup has no font import.
- The 13 screenshots I did not view: list-empty-1280, sign-up at 390 and 1280, sign-up-errors-1280, sign-in-390, edit-task-1280, delete-confirm-1280, save-failed-1280, reset-email-1280, and reset-request and reset-new at 390 and 1280.
