# PRD: Todo

A small web app where each person keeps a private to-do list: add a task, tick it off, see what is left. The data lives in a PostgreSQL database.

## Users

- **Member**: a person with an account. Wants to add tasks quickly, tick them off and see what is left, on a laptop or a phone.
- **Visitor**: signed out. Wants to sign up or sign in.

## Journeys

- **JRN-1 Sign up**: a visitor opens the app, chooses Sign up, enters an email and a password twice, and lands on an empty list.
- **JRN-2 Keep the list**: a member signs in, adds a task, ticks a task done, edits a task's title, deletes a task and sees what is left.
- **JRN-3 Reset a password**: a member who forgot the password asks for a reset email, opens the link and sets a new password twice.

## Core flow

JRN-2, keeping the list.

## Requirements

- **REQ-1 Accounts.** AC1: sign up takes an email (required, at most 254 characters, a valid address) and a password typed twice (required, 10 to 128 characters); each wrong field shows its message under the field. AC2: an email already in use shows "That email already has an account." AC3: sign in with a wrong password shows "Email or password is wrong." and keeps the email typed.
- **REQ-2 Add a task.** AC1: a title is required, at most 200 characters; an empty title shows "Type a task first." AC2: a new task appears at the top of the open list within 1 second.
- **REQ-3 Tick, edit and delete.** AC1: ticking a task moves it to Done; unticking moves it back. AC2: a task's title can be changed with the same rules as AC1 of REQ-2. AC3: delete asks once to confirm and then removes the task.
- **REQ-4 What is left.** AC1: the list header shows "3 left" style counts of open tasks. AC2: an empty list shows "Nothing to do. Add your first task." AC3: the list loads in under 2 seconds with 1,000 tasks.
- **REQ-5 Privacy.** AC1: a member sees, changes and deletes only their own tasks; another member's task id returns not found.
- **REQ-6 Password reset.** AC1: a reset email is sent within 1 minute with a link valid for 1 hour. AC2: the new password is typed twice with the REQ-1 rules.
- **REQ-7 Failed saves.** AC1: when adding, ticking, unticking, editing or deleting a task fails, or the server does not answer within 10 seconds, the member sees "Could not save. Try again." next to that action; any title the member typed stays in its field, and a task that was ticked, unticked or deleted stays as it was.

## Out of scope

Shared lists, teams, due dates, reminders, tags, attachments, mobile apps.

## Must-haves

- **Accounts**: each person signs up with email and password.
- **Data privacy**: stores email, a password hash and tasks; only the owner sees their tasks.
- **Where it runs**: the web, desktop and phone browsers; data in PostgreSQL.
- **Production-ready**: works at 1280 and 390 pixels wide, survives a restart without losing data, and keeps secrets out of the code.

## Assumptions

- Times show in the member's browser time zone with a 12-hour clock.
- Done tasks stay in a Done section until deleted.
- Password reset is included because every account with a password needs one.

## Founder's words

- Idea (2026-12-06): I want a simple to-do app for me and a few friends. Each person signs up with an email and a password, adds tasks, ticks them off and sees what's left. You only ever see your own tasks. It's a web app for laptop and phone, and the data lives in a PostgreSQL database. Production-ready means it survives a restart without losing anything and keeps secrets out of the code.
- Who can sign up: anyone with an email address.
- Look: "No brand, clean and simple." Use the design guidance; show three directions.
- Direction: "Direction B, the compact one."
