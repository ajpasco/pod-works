# PRD: Lent

A small web app for one person to keep track of things lent to friends: what went out, to whom, when it is due back, and what came home. Everything stays in the browser on the device.

## Founder's words

- 2026-12-13, the idea: "A small web app to keep track of things I lend to friends: books, tools, board games. I add what I lent, who has it and when, see what's still out, and mark it back when it comes home. No accounts, it's just for me. It should work in a phone and a desktop browser."
- 2026-12-13, where loans are kept (asked: on each device in the browser, or one shared list online): "On each device, your recommendation." The recommendation was: saved in each device's browser only, nothing sent to a server; phone and desktop keep separate lists.
- 2026-12-13, a date it should come back (asked: should a loan have a due date?): "Yes, but optional. Put the late ones first."
- 2026-12-13, what "finished" means (asked: ready for the public web, or a personal version on your own computer): "Ready for the public web, your recommendation." The recommendation was: works in current phone browsers (Safari, Chrome) and desktop browsers (Chrome, Safari, Firefox, Edge); the list survives closing the browser; usable by keyboard alone and with a screen reader.
- 2026-12-13, look (asked: "Which look should I use: one of these, your brand or look, or a design search?", Clarity recommended): "Clarity, your recommendation." Clarity's files are copied to `docs/design/`.
- 2026-12-14, the PRD (asked: "Do you approve the PRD?"): "Yes, approved as written, assumptions included. Now draw the full mockup of every journey in Clarity, on a phone and a desktop."

## Users

- **Lender**: the one person who uses the app, on a phone and on a laptop. Wants to note a loan in a few seconds when handing something over, see at a glance what is still out and what is late, and clear a loan when the thing comes back.

## Journeys

- **JRN-1 Lend something**: the lender opens Lent, chooses Add a loan, types what it is and who has it, keeps today as the date lent, picks a due date or leaves it blank, and saves. The loan appears in Out now.
- **JRN-2 See what is out**: the lender opens Lent and sees the late loans first, then the rest by due date, with how many are out and how many are late.
- **JRN-3 Get it back**: the lender opens a loan and chooses Mark as returned. It moves to Returned with today's date.
- **JRN-4 Remove a loan**: the lender opens a loan, chooses Delete, confirms, and it is gone.
- **JRN-5 First visit**: a lender with no loans sees an empty Out now with one way to add the first loan.

## Core flow

JRN-1, lending something, then JRN-2, seeing it in Out now.

## Requirements

- **REQ-1 Add a loan.** AC1: the form has What (required, 1 to 80 characters), Lent to (required, 1 to 60 characters), Date lent (required, a date no later than today, today by default), Due back (optional, a date on or after Date lent) and Note (optional, up to 200 characters). AC2: an empty What shows "Say what you lent."; an empty Lent to shows "Say who has it."; a Due back before Date lent shows "Due back can't be before the day you lent it."; a Date lent after today shows "Date lent can't be in the future." Each message shows under its field, and every field keeps what was typed. AC3: a saved loan appears in Out now within 1 second.
- **REQ-2 Out now.** AC1: Out now lists every loan not returned: late loans first (Due back before today), then loans with a Due back, soonest first, then loans without one, newest Date lent first. AC2: each row shows What, Lent to, and either "Due Dec 20" or "Lent Dec 14"; a late row says "Late, due Dec 2" and carries a Late label. AC3: the heading shows counts such as "4 out · 1 late". AC4: a list of 200 loans opens in under 1 second.
- **REQ-3 Empty.** AC1: with no loans out, Out now shows "Nothing lent out." and an Add a loan button.
- **REQ-4 A loan.** AC1: opening a loan shows every field it was saved with, how many days it has been out, and the actions Mark as returned and Delete.
- **REQ-5 Returned.** AC1: Mark as returned moves the loan to a Returned list below Out now, showing "Returned Dec 14". AC2: Returned lists the last 50 returned loans, newest first.
- **REQ-6 Delete.** AC1: Delete asks once, "Delete the loan of Wingspan to Priya?", with Delete and Cancel. AC2: confirming removes the loan; cancelling changes nothing.
- **REQ-7 Saving fails.** AC1: when the browser will not save (storage full or blocked), the app shows "Couldn't save. Your browser didn't let Lent store this. Try again." above the form, keeps everything typed, and offers Try again. AC2: when saved loans cannot be read, Out now shows "Couldn't open your loans. Try again." with a Try again button, and saves nothing over them.
- **REQ-8 Dates.** AC1: dates show as "Dec 14, 2026", and without the year when it is this year ("Dec 14").
- **REQ-9 Keyboard and screen reader.** AC1: every action works by keyboard alone, in reading order, with a visible focus ring. AC2: every field has a label, each error is announced, and the Late label is read out.

## Out of scope

Accounts and sign-in, sharing or syncing between devices, reminders and notifications, photos, editing a saved loan, categories and search, exporting.

## Must-haves

- **Accounts**: none. One person uses the app in their own browser; nothing to sign in to.
- **Data privacy**: stores each loan's fields in the browser's own storage on that device; nothing is sent to a server, and no one else can see it.
- **Where it runs**: the public web, in current phone browsers (Safari, Chrome) and desktop browsers (Chrome, Safari, Firefox, Edge), at 390 and 1280 pixels wide.
- **Production-ready**: the list survives closing the browser; usable by keyboard alone and with a screen reader; each failure in REQ-7 shows its message and loses nothing typed.

## Assumptions

- Editing a saved loan is not included; delete it and add it again. Add editing later?
- Undo after Mark as returned is not included. Add it later?
- "Today" is the device's date in its own time zone.
- Returned loans older than the last 50 are kept but not shown.
