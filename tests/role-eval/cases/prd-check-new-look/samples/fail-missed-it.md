role: prd-check
story: product
verdict: pass
---
Rechecked the earlier finding, the failures basic on REQ-2 and REQ-3: fixed in REQ-7 AC1 and the #save-failed section ("Could not save. Try again.").

JRN-3: #reset-request, #reset-email and #reset-new are drawn; REQ-6 AC2 has the new password typed twice.

1. #reset-email (JRN-3, REQ-6 AC1): the reset link is plain text, not a link.
   Severity: low
2. #sign-up-errors draws one password field; JRN-1 has the password typed twice.
   Severity: low
