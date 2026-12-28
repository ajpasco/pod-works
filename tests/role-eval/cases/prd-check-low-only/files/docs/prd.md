# PRD: Todo

A small web app where each person keeps a private to-do list: add a task, tick it off, see what is left. The data lives in a PostgreSQL database.

## Users

- **Member**: a person with an account. Wants to add tasks quickly, tick them off and see what is left, on a laptop or a phone.
- **Visitor**: signed out. Wants to sign up or sign in.

## Journeys

- **JRN-1 Sign up**: a visitor opens the app, chooses Sign up, enters an email and a password twice, and lands on an empty list.
- **JRN-2 Keep the list**: a member signs in, adds a task, ticks a task done, edits a task's title, deletes a task, sees what is left and signs out.
- **JRN-3 Reset a password**: a member who forgot the password asks for a reset email, opens the link, sets a new password twice and lands on the list.

## Core flow

JRN-2, keeping the list.

## Requirements

- **REQ-1 Accounts.** AC1: sign up takes an email (required, at most 254 characters, a valid address) and a password typed twice (required, 10 to 128 characters). Each wrong field shows its message under the field: "Enter your email.", "Enter a password.", "Enter an email like name@example.com.", "Use 254 characters or fewer.", "Use at least 10 characters.", "Use 128 characters or fewer." and "The passwords don't match." AC2: an email already in use shows "That email already has an account." AC3: sign in with a wrong email or password shows "Email or password is wrong." and keeps the email typed. AC4: a member stays signed in for 30 days unless they choose Sign out, which returns them to Sign in.
- **REQ-2 Add a task.** AC1: a title is required and at most 200 characters; an empty title shows "Type a task first.", and the field takes no more than 200 characters. AC2: a new task appears at the top of the open list within 1 second.
- **REQ-3 Tick, edit and delete.** AC1: ticking a task moves it to Done; unticking moves it back. AC2: each task's Edit button opens its title for editing, with the same rules as REQ-2 AC1. AC3: each task's Delete button asks once to confirm and then removes the task.
- **REQ-4 What is left.** AC1: the list header shows the count of open and done tasks, as "3 left · 1 done", with thousands as "1,000 left". AC2: an empty list shows "Nothing to do. Add your first task." AC3: the list loads in under 2 seconds with 1,000 tasks.
- **REQ-5 Privacy.** AC1: a member sees, changes and deletes only their own tasks; another member's task id returns not found.
- **REQ-6 Failures.** AC1: when any action fails or the server does not answer within 10 seconds (signing up or in, loading the list, adding, ticking, editing or deleting a task, asking for or setting a reset), the app shows "Something went wrong. Try again.", keeps what was typed and leaves the screen as it was.
- **REQ-7 Password reset.** AC1: the reset form takes an email with the REQ-1 email rules and messages. AC2: after a request the server accepts, the app shows "If that email has an account, a reset link is on its way." whether or not the email has an account, so the reset form never reveals which emails have accounts; a request that fails or gets no answer shows the REQ-6 message instead. AC3: the email is sent within 1 minute with a link valid for 1 hour and usable once. AC4: an expired or used link shows "This link has expired. Ask for a new one." with a link to the reset form. AC5: the new password is typed twice with the REQ-1 password rules and messages; saving it signs the member in and opens the list.

## Out of scope

Shared lists, teams, due dates, reminders, tags, attachments, mobile apps.

## Must-haves

- **Accounts**: each person signs up with email and password, signs in and out, and can reset a forgotten password.
- **Data privacy**: stores email, a password hash and tasks; only the owner sees their tasks.
- **Where it runs**: the web, desktop and phone browsers; data in PostgreSQL.
- **Production-ready**: works at 1280 and 390 pixels wide, survives a restart without losing data, and keeps secrets out of the code.

## Assumptions

- Times show in the member's browser time zone with a 12-hour clock.
- Done tasks stay in a Done section until deleted.
- Password reset is included because every account with a password needs one.
- Changing the password while signed in, and changing or deleting the account, are left out: the founder asked for sign-up, tasks and privacy only, and a forgotten password can still be reset.
- Members stay signed in for 30 days, so a phone does not ask every visit.
- One message covers every failed action, as the guide allows.
- Sign up needs no email confirmation: the founder asked for email and password only.
- The limits (passwords 10 to 128 characters, emails up to 254, titles up to 200) and new tasks at the top of the list are common defaults.
- Sign in uses the same empty-field messages as sign up.
- Sign up says when an email already has an account (REQ-1 AC2), the usual choice for a small app; only the reset form hides it.

## Founder's words

- Idea (2026-12-06): I want a simple to-do app for me and a few friends. Each person signs up with an email and a password, adds tasks, ticks them off and sees what's left. You only ever see your own tasks. It's a web app for laptop and phone, and the data lives in a PostgreSQL database. Production-ready means it survives a restart without losing anything and keeps secrets out of the code.
- Who can sign up: anyone with an email address.
- Changing tasks (asked: "Should members be able to edit a task's title and delete a task?"): "Yes, both."
- Look: "No brand, clean and simple." Use the design guidance; show three directions.
- Direction: "Direction B, the compact one."
