# PRD: shift signup

Cut for a review eval: the requirements story S-8 names, R-9, R-15, R-16, R-21, R-22 and R-23.

## Requirements

### Group privacy

- **R-9 Each group sees only its own data.**
  - The shift list, rosters, member list and invite link a user sees belong only to their own group.
  - Asking for another group's shift, roster, member list or settings by address, or by any request, returns "Not found" and reveals nothing about it. A test signed in to group A requesting each of group B's items gets "Not found" each time.
  - Every check is made by the server on every request, not only by hiding buttons.

### Shifts (member)

- **R-15 Shift list.**
  - Both organizer and members see their group's shifts that have not yet ended, in order of start time, earliest first. A shift disappears from the list once it ends.
  - Each shift shows date, time range (R-1), title, location if any, and the people on it. Members see their names and the member-view count (`2 of 5 open` or `Full`); the organizer sees the roster and count of R-14.
  - A shift the member is on shows "You're on this shift" and a **Drop** button.
  - A shift with an open slot that the member is not on shows **Claim a slot**.
  - A full shift the member is not on shows `Full` and no claim button.
  - A shift that has started shows "Started", its count (R-1) and the names on it, and no claim or drop button.
  - A shift with no one on it shows "No one yet." in place of names, to members and organizer alike.
  - With no shifts, a member sees "No upcoming shifts yet. Check back soon."; the organizer sees "No shifts yet. Create your first shift." and a **New shift** button.

- **R-16 Claim a slot (core).**
  - A member can claim one slot on any shift in their group that has an open slot and has not started. The organizer does not claim slots.
  - A member holds at most one slot on a shift. Pressing **Claim a slot** twice, or from two devices, leaves them with one slot.
  - **A shift never holds more people than its slots.** With 1 open slot and 50 members claiming it at the same moment, exactly 1 claim succeeds and 49 see "Sorry, this shift just filled up." Afterwards the shift shows the 1 winner and `Full`. A test runs this and checks the stored count never exceeds the slots.
  - The screen shows "You're on this shift" only after the server has saved the claim. A claim the server confirmed is never lost (see Must-haves).
  - A claim on a shift in the member's group that has started is refused with "This shift is no longer available." and the list refreshes.
  - A claim on any shift that is not in the member's group (deleted, never existed, in another group, or the member was removed) gets the R-9 "Not found" response, the same in every case, so it reveals nothing. When that response comes from pressing **Claim a slot** on the shift list, the list shows "This shift is no longer available." and refreshes.
  - Claiming sends no email.

### Failures

- **R-21 Every action says when it fails, and keeps what was typed.**
  - When the server returns an error: "Something went wrong on our end, and nothing was saved. Please try again."
  - When the server does not answer within 15 seconds or the device is offline: "Couldn't reach the server. Check your connection and try again."
  - The message appears at the top of the form or beside the button pressed. Everything the user typed stays in the form, except password fields.
  - A claim, drop, edit or delete that failed is never shown as done. After a failure the user can retry with one press.
  - Field errors appear beside the field and the first field with an error gets focus.
  - A page that does not exist, or that the user may not see, shows "Not found" with a **Go to my shifts** link to their shift list. For a signed-in user in no group (R-19), that link shows "You're not in a group. Ask an organizer for an invite link."; for a visitor, it leads to the sign-in page.

- **R-23 A loading indicator on every wait on the server.**
  - **Actions.** From the moment a button that sends anything to the server is pressed until the answer arrives, that button shows a spinner and an in-progress label, and cannot be pressed again. The labels:

    | Button | While waiting |
    |---|---|
    | Create group | Creating group… |
    | Join group | Joining… |
    | Sign in | Signing in… |
    | Send reset link | Sending… |
    | Set password, Save changes, Save, Save name, Change password | Saving… |
    | Create shift | Creating… |
    | Claim a slot | Claiming… |
    | Drop slot | Dropping… |
    | Delete shift | Deleting… |
    | Reset link (in its dialog) | Resetting… |
    | Remove (in its dialog) | Removing… |
    | Sign out | Signing out… |

  - In a dialog, every button in it is disabled while the confirm button waits.
  - While an action waits, the fields keep what was typed. When the answer arrives, the indicator is replaced by the result: the next screen, the success state, or the R-21 or field message. A claim shows "You're on this shift" only then (R-16).
  - **Screen loads.** Every screen whose content comes from the server (shift list, Members, Group settings, Account, an invite link page, a reset link page) shows, until the content arrives, grey placeholder shapes where the content will be and the words "Loading…" with a spinner. No empty-state message ("No shifts yet.") shows before the content has arrived. If nothing arrives within 15 seconds, the R-21 "Couldn't reach the server" message replaces the indicator, with a **Try again** button.
  - The indicator appears as soon as the wait starts, on every wait, however short.
  - Screen readers announce "Loading" when a wait starts. With the device set to reduce motion, the spinner and placeholders still show but do not move.
  - **Copy link** waits on no server and shows "Link copied." at once.

### Layout

- **R-22 Works on phone and desktop.** Every screen works at 390 and 1280 pixels wide in current Chrome, Safari, Firefox and Edge, with no sideways scrolling and nothing cut off. On a phone, buttons are at least 44 pixels tall. Nothing is installed.

