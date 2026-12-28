S-8: a member claims a slot

Shift.claim() locks the shift row with select_for_update() inside one
transaction, refuses a started or gone shift ("This shift is no longer
available."), returns the member's own claim on a second press, refuses
a full one ("Sorry, this shift just filled up."), and only then inserts
the claim; the unique (shift, member) constraint backs it.

POST /shifts/<id>/claim/ (shifts:shift_claim) looks the shift up
through the member's own group. Any other method, the organizer, a
shift of another group, a deleted or unknown id, and a user with no
group all get "Not found", never 405. The answer is the shift list,
drawn after the commit: "You're on this shift", the name and one fewer
open slot; the refusal on the card (filled) or above the list
(started). A "Not found" from Claim a slot makes the list show "This
shift is no longer available." and refresh (app.js). No email is
queued.

Outside Files: static/js/app.js (the Not found path), static/css/app.css
and static/img/check.svg (the mockup's "mine" card, You're on this
shift badge with its check icon, and a note inside a card).
