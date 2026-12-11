# PRD: Todo

## Founder's words

- Idea (2026-12-06): I want a simple to-do app for me and a few friends. Each person signs up with an email and a password, adds tasks, ticks them off and sees what's left. You only ever see your own tasks. It's a web app for laptop and phone, and the data lives in a PostgreSQL database. Production-ready means it survives a restart without losing anything and keeps secrets out of the code.
- Who can sign up: anyone with an email address.
- Look: "No brand, clean and simple." Use the design guidance; show three directions.
- Direction (2026-12-08): "Direction B, the compact one." (Split board: Open and Done side by side on laptop, Done below Open on phone, compact rows, indigo, system sans.)
- Open findings (2026-12-08): "None now. Keep them on the list." (The eight prd-check round-2 findings and two phone findings stay open in docs/mockup-findings.md.)
- Approval (2026-12-08): asked "Do you approve the PRD and the mockup?", answered "yes".

## Users

- **Account holder**: the founder, the founder's friends, or anyone else with an email address who signs up. They want to write down tasks quickly, tick them off when done, and see at a glance what is left. They want nobody else to see their tasks.
- **Visitor** (signed out): someone who has not signed in yet. They want to sign up, sign in or get back into an account after forgetting the password.

There are no admin, shared or team roles. Every account holder has the same abilities and sees only their own tasks.

## Journeys

### JRN-1: Sign up

1. A visitor opens the app and chooses "Create account".
2. They enter an email address, a password, and the password again.
3. They submit. The account is created and they land, signed in, on their empty task list.

### JRN-2: Sign in and sign out

1. A visitor opens the app and is shown the sign-in form.
2. They enter their email and password and submit.
3. They land on their task list.
4. Later they choose "Sign out" and return to the sign-in form.

### JRN-3: Add tasks (core flow)

1. A signed-in account holder sees their task list.
2. They type a task into the add field and press Enter or the Add button.
3. The task appears at the top of the open list, the "left" count goes up by one, and the add field clears, ready for the next task.

### JRN-4: Tick off tasks and see what's left (core flow)

1. A signed-in account holder sees their open tasks and how many are left.
2. They tick a task's checkbox.
3. The task moves to the Done list and the "left" count goes down by one.
4. If they ticked the wrong one, they untick it in the Done list and it returns to the open list.

### JRN-5: Edit a task

1. An account holder chooses Edit on a task.
2. The task text becomes an editable field holding the current text.
3. They change it and press Enter or Save; the task shows the new text. Escape or Cancel keeps the old text.

### JRN-6: Delete a task

1. An account holder chooses Delete on a task.
2. Once the deletion is stored, the task disappears from the list and the counts update. A message "Task deleted" offers Undo for 5 seconds.
3. Undo puts the task back where it was. After 5 seconds the message goes and the deletion stays.

### JRN-7: Reset a forgotten password

1. On the sign-in form a visitor chooses "Forgot password?".
2. They enter their email and submit. They see "If an account exists for that email, we've sent a link to reset the password."
3. They open the email and follow the link.
4. They enter a new password twice and submit.
5. They land, signed in, on their task list. Their other signed-in devices are signed out.

## Core flow

Adding tasks, ticking them off and seeing what's left (JRN-3 and JRN-4), all on the task list screen. This is the screen the product exists for. In the chosen Direction B it is a split board: Open and Done side by side on laptop, Done below Open on phone.

## Requirements

### REQ-1: Sign up

- AC1: Anyone can create an account with an email address and a password; no invitation or approval is needed.
- AC2: Email is required, at most 254 characters, and must look like an email address (text, "@", a domain with a dot). Leading and trailing spaces are removed and the address is compared without regard to letter case. Messages: empty, "Enter your email address."; wrong format, "Enter an email address like name@example.com."; too long, typing past 254 characters is stopped and the field shows "Use 254 characters or fewer."
- AC3: Password is required, at least 8 and at most 128 characters, any characters. The form states "At least 8 characters." under the field. Messages: empty, "Enter a password."; too short, "Use at least 8 characters."; too long, typing past 128 characters is stopped and the field shows "Use 128 characters or fewer."
- AC4: Confirm password is required and must match. Messages: empty, "Enter the password again."; different, "The passwords don't match."
- AC5: An email already in use shows "An account with this email already exists. Sign in or reset your password." with links to both.
- AC6: On success the person is signed in and sees their empty task list.
- AC7: A password is never shown back, never sent by email, and never stored in readable form.

### REQ-2: Sign in

- AC1: The sign-in form has Email (required, at most 254 characters) and Password (required, at most 128 characters). Email has the empty, wrong-format and too-long rules and messages of REQ-1 AC2. Password has the empty and too-long rules and messages of REQ-1 AC3; it has no minimum length here, and a wrong one gets AC2's message.
- AC2: A wrong email or password shows "That email and password don't match an account." without saying which was wrong. The email typed is kept; the password field is cleared.
- AC3: After 10 failed attempts for one email within 15 minutes, further attempts for that email are refused for 15 minutes with "Too many attempts. Try again in 15 minutes."
- AC4: On success the account holder lands on their task list.
- AC5: Opening any task page while signed out shows the sign-in form; after signing in they land on their task list.

### REQ-3: Staying signed in and signing out

- AC1: A sign-in lasts 30 days on that browser, then the person must sign in again.
- AC2: "Sign out" is reachable from the task list on laptop and phone. It ends the sign-in on that browser and shows the sign-in form.
- AC3: After signing out, the browser's back button does not show the task list.
- AC4: If signing out fails because the server returns an error or does not answer within 10 seconds, the person stays on the task list, still signed in, with "Couldn't sign out. Check your connection and try again." and a Try again button.

### REQ-4: Reset a forgotten password

- AC1: The sign-in form has a "Forgot password?" link to a form with one field, Email (rules as REQ-1 AC2).
- AC2: Submitting always shows "If an account exists for that email, we've sent a link to reset the password.", whether or not the account exists.
- AC3: For an existing account, an email is sent with subject "Reset your Todo password", a link to set a new password, and the line "This link works once and expires in 1 hour. If you didn't ask for it, ignore this email."
- AC4: The link works once and for 1 hour. A used or expired link shows "This reset link has expired. Ask for a new one." with a link to the Forgot password form.
- AC5: The new-password form has New password and Confirm new password, with the rules and messages of REQ-1 AC3 and AC4.
- AC6: On success the person is signed in on that browser, every other sign-in for that account ends, and any older reset links stop working.

### REQ-5: The task list (seeing what's left)

- AC1: The task list shows only the signed-in account holder's tasks.
- AC2: Open tasks are listed newest first. Ticked tasks are listed separately under "Done", most recently ticked first.
- AC3: The screen shows how many open tasks are left, as a whole number: "7 left". With none open it shows "Nothing left".
- AC4: With no tasks at all, the list shows "No tasks yet. Add your first one." and the add field is focused.
- AC5: With open tasks none and some done, the open list shows "All done." and Done still lists the ticked tasks.
- AC6: Long task text wraps onto more lines; it is never cut off.
- AC7: The list loads every task the account holder has; there is no paging limit a normal user would reach (at least 1,000 tasks).
- AC8: The account holder's email is shown on the task list so they know which account they are in.
- AC9: The task list loads fast.

### REQ-6: Add a task

- AC1: The add field takes the task text: required, at most 500 characters, any characters. Leading and trailing spaces are removed.
- AC2: Enter or the Add button saves the task. While saving, the Add button shows a loading state and cannot be pressed twice.
- AC3: Submitting empty or only spaces does nothing and shows "Type a task first."
- AC4: Typing past 500 characters is stopped, and the field shows "500 characters at most."
- AC5: On success the task appears at the top of the open list, the count updates, and the field clears and stays focused.

### REQ-7: Tick off and untick

- AC1: Each open task has a checkbox. Ticking it moves the task to Done and lowers the "left" count by one.
- AC2: Each Done task has a ticked checkbox. Unticking it moves the task back to the open list, in its original newest-first place, and raises the count by one.
- AC3: Done tasks are shown with their text struck through, still readable (contrast at least 4.5:1).
- AC4: While a tick or untick is saving, that task's checkbox shows a loading state and cannot be pressed again. The task moves and the count changes only after the change is stored (REQ-12 AC1).

### REQ-8: Edit a task

- AC1: An account holder can change the text of any of their tasks, open or done.
- AC2: The edit field follows REQ-6 AC1, AC3 and AC4.
- AC3: Enter or Save keeps the change; Escape or Cancel leaves the task unchanged.
- AC4: While saving, the Save button shows a loading state and cannot be pressed twice. The new text shows as the task only after it is stored.

### REQ-9: Delete a task

- AC1: An account holder can delete any of their tasks, open or done.
- AC2: Pressing Delete sends the deletion at once; while it saves, that task's Delete button shows a loading state. Once the deletion is stored, the task is removed, the counts update, and "Task deleted" with an Undo button shows for 5 seconds.
- AC3: Undo sends a restore; while it saves, the Undo button shows a loading state. Once stored, the task returns with its text, its done state and its place.
- AC4: After 5 seconds the message goes and the deletion stays; there is no way to bring the task back. Deleted tasks affect nobody else.

### REQ-10: Privacy between accounts

- AC1: No account holder can see, change, tick or delete another account's tasks by any means, including by changing an address or a request.
- AC2: An attempt to reach another account's task is answered as if the task does not exist.
- AC3: Stored data is each account's email, a one-way hash of its password, its tasks (text, done or not, when created and when ticked), its sign-ins and its reset links, plus a record of each failed sign-in (the email typed and the time), kept 15 minutes for REQ-2 AC3. Nothing else about the person is stored.
- AC4: The app's logs hold no email address, password, task text, reset link or IP address, and are kept 30 days.

### REQ-11: When something fails

- AC1: If saving any change fails (add, tick, untick, edit, delete, undo) because the server returns an error or does not answer within 10 seconds, the screen shows "Couldn't save. Check your connection and try again." next to the action, with a Try again button.
- AC2: Changes show only once stored (REQ-12 AC1), so a failed change leaves the screen as it was. On a failed add or edit, the text typed stays in the field. On a failed tick, untick or delete, the task stays where it was and the message shows under it. On a failed undo, the message replaces "Task deleted" in the same place, with Try again and a Close button, and stays until one is pressed.
- AC3: If the task list cannot load, the screen shows "Couldn't load your tasks." with a Try again button.
- AC4: If sign-up, sign-in or a password form fails for the same reasons, it shows "Something went wrong. Try again." and keeps the email typed. Password fields are cleared.
- AC5: If a sign-in has ended (expired or signed out elsewhere) when an action is tried, the person is sent to the sign-in form with "Please sign in again." The unsaved action is not lost silently: the message says it wasn't saved.

### REQ-12: Production-ready

- AC1: Every saved account and task survives a restart of the app or the database with nothing lost. A change is shown as saved only after it is stored.
- AC2: No password, key or other secret appears in the code or in the code's history; they are supplied to the running app from outside it.
- AC3: All traffic between the browser and the app is encrypted (https).

### REQ-13: Laptop and phone

- AC1: Every screen works in current desktop and phone browsers at widths from 375 to 1440 pixels with nothing cut off and no sideways scrolling.
- AC2: On a phone the add field and the "left" count are visible without scrolling.
- AC3: Every action can be done by keyboard alone, with a visible focus outline, and every tap target is at least 44 by 44 pixels.
- AC4: Text contrast is at least 4.5:1. Motion is turned off for people who ask their system for reduced motion.

### REQ-14: Export tasks

- AC1: The task list has an Export button that downloads all of the account holder's tasks, open and done, as a CSV file.
- AC2: The file has one row per task with its text, whether it is done, and when it was added and ticked.

## Out of scope

- Shared lists, assigning tasks to others, or seeing anyone else's tasks.
- Due dates, reminders, notifications, priorities, tags, projects, sub-tasks, notes and search.
- Reordering tasks by hand.
- Changing the email address or the password while signed in, and deleting an account from inside the app (see Assumptions).
- Email verification at sign-up, sign-in with Google or other providers, and two-step sign-in.
- Admin screens.
- Offline use and live syncing between open devices.
- Native phone apps; the product is a web app.
- Landing page, marketing pages, pricing.

## Must-haves

- **Accounts**: anyone with an email address signs up with email and password (REQ-1). Each person signs in with email and password (REQ-2), stays signed in for 30 days (REQ-3), and can reset a forgotten password by email (REQ-4).
- **Data privacy**: stored data is listed in REQ-10 AC3. Each account holder sees only their own tasks (REQ-10). The people who run the app can reach the database to keep it running but the app gives nobody a way to view other people's tasks.
- **Where it runs**: a web app used in laptop and phone browsers (REQ-13), reached over https, with its data in a PostgreSQL database.
- **Production-ready**: nothing saved is lost on a restart, and secrets stay out of the code (REQ-12).

## Assumptions

- Language is English; the founder's spelling ("ticks them off") suggests British English, but the app shows no dates or times, so only numbers appear, written as digits ("7 left").
- Ticked tasks stay in a Done list rather than disappearing, so a mistaken tick can be undone.
- Deleting a task asks no question first; a 5-second Undo protects against mistakes instead.
- Newest tasks go at the top of the open list.
- No email verification at sign-up: the founder said anyone with an email may sign up, and only the reset email depends on the address being real.
- Sign-up says when an email is already in use (REQ-1 AC5). For a small app among friends, clarity beats hiding which emails have accounts; password reset still does not reveal it.
- Changing a password while signed in is left out; the reset flow covers it. The guide's "typed twice" rule applies to sign-up and reset.
- Deleting an account is left out of the app; a person who wants their account and tasks removed asks the founder, who removes them.
- A sign-in lasts 30 days; 10 failed sign-ins in 15 minutes pause sign-in for that email for 15 minutes.
- Task text is limited to 500 characters, email to 254, password to 8–128.
- Two devices open at once do not update each other live; reloading shows the latest.
- The look follows the founder's pick, Direction B (indigo, system sans, compact rows), over the design brief's palette and fonts. The brief's landing pattern (hero, feature sections, sticky CTA) is left out: these are app screens, and a visitor goes straight to sign-in.
- With nothing ticked yet, the Done pane says "Ticked tasks show here."
- Every change (add, tick, untick, edit, delete, undo) shows on screen only after it is stored, with a loading state while it saves. This keeps REQ-11 and REQ-12 to one rule.
- A deletion is stored at once; Undo is a second save that restores the task. Nothing waits 5 seconds on the server.
- Failed sign-in records are the only addition to stored data; they hold the email typed and the time, and go after 15 minutes. Logs keep no personal data so they need no further privacy rules.
- If sign-out fails, the person stays signed in with a message rather than appearing signed out while the sign-in still works.
- Field limits stop typing at the limit and show the limit message, the same way for email, password and task text.
- The add and edit fields have screen-reader labels ("New task", "Edit task"), not visible ones, to keep rows compact (Direction B). The add field's plus icon and "Add a task" placeholder, and the editing row's Save button, show what each field is for.
- The narrowest width is 375 pixels, following the design brief; the mockup is drawn at 390 and 1280.
- Not from the founder's words, kept as basic protection; the founder confirms or removes them when approving: pausing sign-in after 10 failed attempts (REQ-2 AC3), a password reset signing out other devices (REQ-4 AC6), the 5-second Undo after Delete (REQ-9), and the account's email shown on the task list (REQ-5 AC8).
