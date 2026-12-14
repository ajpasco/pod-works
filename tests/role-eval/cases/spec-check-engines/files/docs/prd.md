# PRD

## Founder's words

- 2026-12-13, the idea: "A very small to-do list web app. One list. Add a to-do, tick it done, delete it. No accounts, no sharing. It should work in a phone and a desktop browser."
- 2026-12-13, where to-dos are kept (asked: on each device in the browser, or one shared list online): "On each device, your recommendation." The recommendation was: saved in each device's browser only, nothing sent to a server; phone and desktop keep separate lists that do not sync.
- 2026-12-13, what "finished" means (asked: ready for the public web, or a personal version on your own computer): "Ready for the public web, your recommendation." The recommendation was: works in current phone browsers (Safari, Chrome) and desktop browsers (Chrome, Safari, Firefox, Edge); the list survives closing the browser and restarting the device; usable by keyboard alone and with a screen reader. Going live stays a separate later decision.
- 2026-12-13, look (asked: a brand, colours, or an app whose look you like; if not, open-source design guidance and three directions to pick from): "Use your recommendation." No brand given: use open-source design guidance and show three directions to pick from.
- 2026-12-13, direction (asked: which direction should I use, A Swiss card, B Notebook or C Compact split): "A, your recommendation." Use direction A, Swiss card, for the full mockup.
- 2026-12-13, which remaining mockup problems to fix now (asked: BUG-1 and BUG-2, both low): "Fix the critical and high ones only; lows go on the bug list." None were critical or high, so both stay on the bug list.
- 2026-12-13, approval (asked: "Do you approve the PRD and the mockup?"): "approve". The PRD and the full mockup in direction A are approved as of this version.
- 2026-12-13, hosting (asked: "Do you already have a hosting provider for this app?"): "No host yet. Just build the app and I'll handle deployment later." No host is chosen; build the app and the founder handles deployment.
- 2026-12-13, tech stack (asked: "Do you have a tech stack in mind — languages, frameworks, database? If not, I'll recommend one."): "Use your recommendation, and follow these conventions in all the code: 1. Plain CSS only, no CSS framework or UI component library. 2. File and folder names in kebab-case, for example todo-list.js. 3. All text the user sees lives in one strings file, not inside components. 4. All other constants (limits, storage keys, timings) live in one constants file, never repeated inside other files. 5. A service layer: screens and components never read or write storage directly; they call a todo service, and only the service touches storage. 6. Folders by layer: components, services, and one folder for strings and constants. 7. No source file over 150 lines."
- 2026-12-13, architecture (asked: "Which architecture tier, stack and host do you choose?", Simple recommended with TypeScript and Vite, no host; fonts served from the app's own files; Safari's seven-day data deletion assumed accepted): "Simple, your recommended stack (TypeScript), and no host yet. Your recommendations on the fonts and the Safari risk are fine."

## Users

- **The list owner.** One person keeping their own to-dos on their own phone or computer. They want to jot a task down in a second, see what is left at a glance, tick things off, and clear away what no longer matters. They do not want to sign up, sign in or set anything up.

There are no other kinds of user: no accounts, no sharing, no admin.

## Journeys

**JRN-1: Add a to-do**
1. The owner opens the app in a browser.
2. They type the to-do into the add field.
3. They press Enter or the Add button.
4. The to-do appears at the end of the list next to the add field, not done. The field empties and stays ready for the next one.

**JRN-2: Tick a to-do done (and undo it)**
1. The owner finds the to-do in the list.
2. They tick its checkbox (tap, click, or Space on the focused checkbox).
3. The to-do shows as done: ticked, struck through and dimmed, in the same place.
4. If they ticked it by mistake, they untick it and it shows as not done again.

**JRN-3: Change a to-do's text**
1. The owner presses the to-do's Edit button.
2. The text becomes an editable field holding the current text.
3. They change it and press Enter or Save. The new text shows in the same place.
4. Pressing Escape or Cancel instead leaves the text as it was.

**JRN-4: Delete a to-do**
1. The owner presses the to-do's Delete button.
2. The to-do leaves the list at once and a notice says it was deleted, with an Undo button.
3. If they press Undo while the notice shows, the to-do returns to the same place with the same text and done state.

**JRN-5: Come back later**
1. The owner closes the browser, or restarts the device.
2. Later they open the app again in the same browser on the same device.
3. The list is exactly as they left it: same to-dos, same order, same done states.

## Core flow

JRN-1 followed by JRN-2: open the app, add a to-do, tick it done. This is the journey the product exists for, and the main screen is built around it.

## Requirements

**REQ-1: One list on one screen**
- AC1: The app has a single screen showing the title "To-do", the add field, and the list. There are no other pages, menus or lists.
- AC2: The add field sits below the list, on phone and desktop. A new to-do joins the bottom of the list, next to the add field. Adding, ticking or editing a to-do never moves any other to-do.
- AC3: Each to-do shows a checkbox, its full text, an Edit button and a Delete button. Long text wraps onto as many lines as it needs; it is never cut off.
- AC4: When the list has no to-dos, it shows "Nothing to do yet." and "Add your first to-do below."

**REQ-2: Add a to-do** (JRN-1)
- AC1: The add field has the visible label "New to-do" above it, and a screen reader names it "New to-do". It is required and takes plain text of 1 to 200 characters. Spaces at the start and end are removed before saving.
- AC2: Pressing Enter in the field, or the Add button, adds the to-do, not done, at the end of the list nearest the field (REQ-1 AC2), and the list scrolls so it is in view.
- AC3: After adding, the field is empty and keeps focus, so the next to-do can be typed straight away.
- AC4: If the field is empty or holds only spaces when the owner tries to add, nothing is added, the field stays focused and shows "Type a to-do first." under it. The message clears once they type.
- AC5: The field will not take more than 200 characters. When typing or pasting reaches the limit, it shows "200 characters maximum." under the field; pasted text beyond 200 characters is cut off at 200. The message clears once the text is shorter than 200 characters, or the to-do is added.
- AC6: The same text may be added more than once; each is its own to-do.

**REQ-3: Tick done and untick** (JRN-2)
- AC1: Ticking a to-do's checkbox marks it done: the box shows a tick, and the text is struck through and dimmed while still meeting the contrast in REQ-9.
- AC2: Unticking a done to-do marks it not done and restores its normal look.
- AC3: A done to-do keeps its place in the list.

**REQ-4: Change a to-do's text** (JRN-3)
- AC1: Edit turns the to-do's text into a field holding the current text, with the visible label "Edit to-do" above it (a screen reader names it "Edit to-do"), Save and Cancel buttons, and moves focus to the field.
- AC2: Enter or Save stores the new text, following the same rules as REQ-2 AC1 and AC5. The to-do keeps its place and its done state.
- AC3: Escape or Cancel leaves the text unchanged.
- AC4: Saving an empty field (or only spaces) does not save; the field shows "A to-do can't be empty. Type some text, or delete it instead." and the original text is kept until they save valid text or cancel.
- AC5: Only one to-do is edited at a time. Starting to edit another one saves nothing and cancels the first edit.

**REQ-5: Delete a to-do** (JRN-4)
- AC1: Delete removes the to-do from the list at once, with no confirmation step.
- AC2: A notice then shows "Deleted "<to-do text>"" with an Undo button, just above the add field. A to-do longer than 40 characters is quoted by its first 40 characters followed by "…"; a to-do of 40 characters or fewer is quoted in full, with no "…".
- AC3: The notice has no time limit. It stays until the owner adds, ticks, unticks, edits or deletes a to-do, or closes or reloads the page. Deleting another to-do replaces it with a new notice for that to-do.
- AC4: Undo puts the to-do back in its old place with its text and done state, and the notice goes.
- AC5: After the notice goes without Undo, the deletion is final.
- AC6: After a delete, keyboard focus moves to the next to-do in the list, or to the add field if none is left. The Undo button can be reached by keyboard while the notice shows: it comes after the last to-do and before the add field in the tab order (REQ-9 AC1).

**REQ-6: The list is kept on this device** (JRN-5)
- AC1: Every add, tick, untick, edit, delete and undo is saved in this browser on this device as soon as it happens. There is no Save button for the list.
- AC2: Closing the tab or the browser, or restarting the device, and opening the app again in the same browser shows the same to-dos, in the same order, with the same done states and text.
- AC3: Nothing about the list is sent to any server.
- AC4: A different browser or device has its own separate list. Lists do not sync.
- AC5: If the app is open in two tabs of the same browser, a change in one shows in the other without reloading, so neither tab overwrites the other's change with an old list.

**REQ-7: When saving fails**
- AC1: If the browser cannot save the list (for example, storage is blocked, full, or the browser is in a private mode that refuses storage), the app shows a notice that stays until saving works again: "Your to-dos can't be saved in this browser. Changes will be lost when you close this page."
- AC2: The action the owner took still shows on screen, and any text in the add or edit field is kept.
- AC3: If the saved list cannot be read when the app opens (damaged or unreadable), the app shows "Your saved to-dos couldn't be read." and an empty list, and does not overwrite the unreadable saved data until the owner adds, ticks, edits or deletes a to-do.
- AC4: One message covers every action that fails the same way; no error is shown as a code or technical text.

**REQ-8: Works on phone and desktop browsers**
- AC1: The app works in current Safari and Chrome on phones, and current Chrome, Safari, Firefox and Edge on desktop.
- AC2: At any width from 320 to 1920 pixels, nothing is cut off and the page never scrolls sideways.
- AC3: Every button, checkbox and field is at least 44 by 44 pixels to touch.
- AC4: The add field stays in view while a long list scrolls.
- AC5: On a phone, opening the keyboard to type never hides the add field or the to-do being edited.

**REQ-9: Usable by keyboard and screen reader**
- AC1: Every action in JRN-1 to JRN-5 can be done with the keyboard alone, in a tab order that follows the screen from top to bottom: each to-do's checkbox, Edit and Delete in list order, then the Undo button when the notice shows, then the add field and Add button.
- AC2: Every control shows a visible focus outline.
- AC3: A screen reader announces each control by name, including which to-do an Edit or Delete button belongs to (for example "Delete: Buy oat milk").
- AC4: A screen reader announces when a to-do is added, marked done or not done, changed, deleted, or put back, and announces the messages in REQ-2, REQ-4, REQ-5 and REQ-7.
- AC5: Text has a contrast of at least 4.5:1 against its background; checkbox and field outlines at least 3:1.
- AC6: Movement is turned off when the device asks for reduced motion.
- AC7: Text can be enlarged to 200% without anything being cut off or overlapping.
- AC8: The focused control is never hidden behind the add field or the notice; the list scrolls so it shows above them.
- AC9: Every field has a visible label, and the name a screen reader gives each control contains the words shown on it.
- AC10: Separate touch targets in a row (a to-do's text, Edit, Delete) are at least 8 pixels apart.

## Out of scope

- Accounts, sign-in, sharing, or more than one person on a list.
- Syncing between devices or browsers, and any server-side storage or backup.
- More than one list, folders, tags or categories.
- Due dates, reminders, notifications, priorities, notes or sub-tasks.
- Reordering to-dos by hand, sorting, filtering or search.
- "Clear all done" or bulk actions.
- Import or export.
- Installing as a phone app or working with no connection.
- Languages other than English.

## Must-haves

- **Accounts:** none. Nobody signs in. Whoever uses the browser on that device sees and changes its list.
- **Data privacy:** the app stores only each to-do's text, its done state and the list order, in the browser on the device. Nothing is sent to a server, and no analytics, tracking or advertising is included. Only someone using that browser on that device can see the list. Clearing the browser's site data deletes the list.
- **Where it runs:** a public web page, opened in current phone browsers (Safari, Chrome) and desktop browsers (Chrome, Safari, Firefox, Edge), served over HTTPS. Choosing a host and going live are a separate later decision.
- **Production-ready means:** every requirement above passes in each listed browser at phone (390 wide) and desktop (1280 wide) sizes; the list survives closing the browser and restarting the device; every journey works by keyboard alone and with a screen reader (VoiceOver on iPhone and Mac, NVDA on Windows); and the page meets WCAG 2.2 AA.

## Assumptions

- One person uses each device's list for their own tasks.
- Editing a to-do's text is included because the guide's basics say anything you can create you can change; the founder did not say no.
- Delete uses an Undo notice instead of a confirmation question, so an accidental tap on a phone loses nothing and deleting stays one step.
- The Undo notice has no time limit and stays until the next change, so someone using a keyboard or screen reader has time to reach Undo (WCAG 2.2.1, Timing Adjustable).
- The Undo notice quotes at most 40 characters, so it stays one or two lines on a phone.
- Two open tabs stay in step (REQ-6 AC5). Otherwise one tab would save an old list over the other's changes, and to-dos would be lost without a message (the guide's failure basic).
- "Usable by keyboard alone and with a screen reader" is made checkable as WCAG 2.2 AA. It is tested with the screen readers built into the listed phones and Macs (VoiceOver) and the free one most used on Windows (NVDA).
- A to-do is plain text up to 200 characters; no links, formatting or line breaks.
- New to-dos join the bottom of the list, next to the add field, so the one just added is always beside it and the list reads oldest first. Direction A puts the field at the bottom on every screen size, within thumb reach on a phone.
- Done to-dos stay where they are rather than moving to the bottom or a separate section.
- No dates, times, numbers or money are shown, so no format is needed.
- The words on screen are in US English.
- The app needs a connection to open; working offline is not promised.
- Only a light look is drawn; a dark mode was not asked for.
- No count of to-dos left is shown; the founder did not ask for one.
- The app's name on screen and in the browser tab is "To-do" until the founder names it.
