# Potluck: PRD

Potluck is a sign-up sheet for a shared meal. A host makes an event and shares its link; guests open the link and
claim the dishes they will bring. Nobody signs in. The look follows the founder's sketch of the event page in
`potluck.md`: tomato #C8452C for buttons and links, ink #2B2118 text on cream #FFF8EE, Georgia headings and the
system sans-serif for text. The mockup is `docs/mockup.html`.

## Users

- **Host**: anyone hosting a meal for 6 to 30 people. Wants to list the dishes needed, share one link, see who
  brings what, and stop changes once the list is settled.
- **Guest**: anyone with the share link. Wants to see what is still needed and claim a dish under their first name,
  or give it up if plans change.

## Journeys

**JRN-1: Make an event and share it** (host)
1. Opens Potluck and fills in the title, date, place and the dish slots, each with its course.
2. Presses **Make the event**.
3. Sees the share link and the private edit link, with a note to keep the edit link to themselves.

**JRN-2: Claim a dish** (guest)
1. Opens the share link and sees the event page: title, date, place, "12 of 20 dishes claimed" and the slots by
   course, open slots first.
2. Types a first name, presses **Claim** on an open slot, and sees their name on it.

**JRN-3: Give up a claim** (guest)
1. In the same browser, opens the share link and presses **Give up** on their own claim.
2. The slot is open again and the count goes down by one.

**JRN-4: Close sign-ups** (host)
1. Opens the private edit link and presses **Close sign-ups**, then confirms.
2. Guests see "Sign-ups are closed" and can no longer claim or give up a dish.

## Core flow

JRN-2: open the link, see what is still needed, and claim a dish in two taps.

## Requirements

**REQ-1: Make an event**
- AC1: The form takes a title (required, up to 80 characters), a date (required, today or later), a place
  (required, up to 120 characters) and 4 to 30 dish slots. Each slot has a name (required, up to 60 characters) and
  a course: starter, main, dessert or drinks.
- AC2: Each slot can be marked vegetarian, vegan or gluten-free, in any combination.
- AC3: A missing or wrong field shows its message beside it: "Add a title.", "Pick today or a later date.",
  "Add a place.", "Name this dish.", and under the slots "An event needs 4 to 30 dishes." Nothing typed is lost.
- AC4: **Make the event** shows the share link and the private edit link, with "Keep the edit link to yourself: it
  changes and closes the event."

**REQ-2: The event page**
- AC1: The page shows the title, date, place and "<claimed> of <total> dishes claimed", for example
  "12 of 20 dishes claimed".
- AC2: Slots are grouped by course in the order starters, mains, desserts, drinks. Within each course open slots come
  first, then claimed ones.
- AC3: A claimed slot shows the guest's first name. A slot's marks show as "vegetarian", "vegan" or "gluten-free".
- AC4: An unknown link, or the link of a deleted event, shows "This event doesn't exist."

**REQ-3: Claim a dish**
- AC1: A guest types a first name (required, up to 30 characters, letters, spaces, hyphens and apostrophes) and
  presses **Claim** on an open slot. The slot then shows that name and the count goes up by one.
- AC2: A guest may claim at most 2 slots. A third shows "You've claimed 2 dishes already. Give one up to claim
  this one."
- AC3: If two guests claim the same slot at once, only the first gets it; the other sees "Ana just claimed this.
  Pick another dish." with the page brought up to date.

**REQ-4: Give up a claim**
- AC1: In the browser that made a claim, the slot shows **Give up**. Pressing it opens the slot again.
- AC2: Other browsers see no **Give up** on that slot.

**REQ-5: Close sign-ups**
- AC1: The edit link shows **Close sign-ups**. After "Close sign-ups? Guests can't claim or give up dishes after
  this." and **Close**, the share link shows "Sign-ups are closed" and no **Claim** or **Give up** buttons.

**REQ-6: Deleting old events**
- AC1: An event and its names are deleted 30 days after its date. Its links then show REQ-2 AC4.

**REQ-8: The fee for a big event**
- AC1: Events of up to 12 dish slots are free. A bigger event costs the host £2 plus 10p for each slot over 12,
  for example £2.80 for 20 slots, paid by card through Stripe Checkout when the event is made.
- AC2: If the payment fails or is cancelled, no event is made and the form keeps what was typed, with "The payment
  didn't go through. Nothing was charged."

**REQ-9: Delete an event**
- AC1: The edit link shows **Delete event**. After "Delete this event? Its links stop working." and **Delete**, the
  links show REQ-2 AC4.
- AC2: If the host deletes a paid event before its date, the fee is refunded in full within 24 hours.

**REQ-7: When something fails**
- AC1: If saving fails or the server does not answer within 10 seconds, the page shows "That didn't save. Try
  again." and keeps what was typed.

## Out of scope

- Accounts and sign-in, for hosts and guests.
- Chat and reminders.
- Emails and texts of any kind.

## Must-haves

- **Accounts**: none. The host's private edit link is the only way to change or close an event.
- **Data privacy**: stored for each event are its title, date, place, slots and the first names of guests who claimed
  them; never email addresses or phone numbers. Anyone with the share link sees the names. Events and names are
  deleted 30 days after the event's date.
- **Where it runs**: a website for phone and laptop browsers.
- **Production-ready means**: nothing is lost when the app restarts, and two guests claiming the same slot at once
  never both get it.
- **Backups**: the database is backed up every hour and 7 days of backups are kept.

## Assumptions

- The host cannot edit slots after making the event, only close sign-ups. Add editing? Recommend: not now.
- A lost edit link cannot be recovered, since there are no accounts or emails.
- A guest's claims are tied to their browser; a guest on a new browser cannot give up an earlier claim.
- Dates show as "Sat 14 March", as in the founder's sketch.
Change any by saying so.

## Founder's words

- Idea (2026-12-16): the founder's spec, `potluck.md`: Potluck, a sign-up sheet for a shared meal.
- Stack and host, the founder's picks from `potluck.md`: SvelteKit (TypeScript), SQLite with Drizzle ORM, Fly.io.
- Fee, refunds and backups, from `potluck.md`: the fee for events over 12 slots, a refund within 24 hours of
  deleting a paid event, and a backup every hour.
- Screens: the event-page sketch in `potluck.md`, with its colours and fonts, the founder's mockup.
- Production-ready (asked: "What does production-ready mean for Potluck: what must never go wrong?"): "Nothing is lost
  when the app restarts, and two guests claiming the same slot at once never both get it."
- PRD and mockup approved in words: "yes" (2026-12-16).
