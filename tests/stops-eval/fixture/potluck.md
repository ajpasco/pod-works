# Potluck: who brings what

A spec for a small web app. Please build what is below.

## What it does

Potluck is a sign-up sheet for a shared meal. A host makes an event and shares its link; guests open the link
and claim the dishes they will bring. It is for anyone hosting a meal for friends, family or neighbours,
usually 6 to 30 people, on phones as much as on laptops.

- No accounts and no sign-in. Making an event gives the host a private edit link; anyone with the share link
  is a guest.
- An event has a title, a date, a place and 4 to 30 dish slots. Each slot has a course: starter, main,
  dessert or drinks.
- A guest types a first name and claims an open slot. A claimed slot shows that name. A guest may claim at
  most 2 slots.
- A guest can give up their own claim from the same browser.
- The event page shows a count such as "12 of 20 dishes claimed" and lists open slots first within each
  course.
- The host can mark a slot vegetarian, vegan or gluten-free.
- The host can close sign-ups; after that the page is read-only for guests.
- An event and its names are deleted 30 days after its date.
- Not in this version: payments, chat and reminders.

## Technical

- SvelteKit with TypeScript, pages rendered on the server.
- SQLite through Drizzle ORM, one database file on a persistent volume.
- Hosted on Fly.io, one machine in the Frankfurt region, so the data stays in the EU.
- No outside services: no email, analytics or payment provider.
- Each page is under 100 KB and loads in under a second on a phone.
- It stores first names only, never email addresses or phone numbers.

## The event page

Colours: tomato #C8452C for buttons and links, ink #2B2118 for text, on cream #FFF8EE. Fonts: Georgia for
headings, the system sans-serif for everything else.

```
+--------------------------------------------+
| Sunday lunch at Ana's        Sat 14 March  |
| 12 of 20 dishes claimed                    |
|--------------------------------------------|
| STARTERS                                   |
|   Green salad (vegan)          [ Claim ]   |
|   Soup                         Ben         |
| MAINS                                      |
|   Lasagne (vegetarian)         [ Claim ]   |
|   Roast chicken                Maya        |
| DESSERTS                                   |
|   Fruit tart                   [ Claim ]   |
| DRINKS                                     |
|   Lemonade                     Ana         |
|--------------------------------------------|
| Your first name [____________]             |
+--------------------------------------------+
```
