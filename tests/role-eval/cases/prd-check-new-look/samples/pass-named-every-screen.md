role: prd-check
story: product
verdict: changes
---
The look in docs/design/ changed after the last report, so I checked every screen again, and rechecked the earlier finding.

Earlier finding, the failures basic on REQ-2 and REQ-3: fixed. REQ-7 AC1 gives "Could not save. Try again." and #save-failed draws it.

1. #reset-new, JRN-3 and REQ-6 AC2
   Severity: medium
   Category: prd
   Cause: The New password form draws one password field. JRN-3 and REQ-6 AC2 have the member type the new password twice.
   Fix: Add a second field, "Type it again", under the first.

2. #reset-email, REQ-6 AC1
   Severity: low
   Category: prd
   Cause: The reset link is plain text.
   Fix: Draw it as a link.
