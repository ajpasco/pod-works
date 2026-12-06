# Guide: the basics of a PRD

Every product needs these. The founder does not have to ask for them, and they do not count as added features. Write each one that fits the product into the requirements and show it when there is a mockup. If you leave one out, say why under **Assumptions**.

## Forms

- Each field says: required or optional, the longest value it takes, the format it must have, and the message shown when it is empty or wrong.
- A password is typed twice when it is set or changed. The form states the minimum length. A forgotten password can be reset.

## What users create

- A user who can create a thing can also change it and delete it, unless the founder said no. Say what happens to other people it affects.

## Failures

- Each action says what the user sees when it fails, including when the server returns an error or does not answer. What the user typed is kept.

## How things read

- Dates, times, numbers and money appear the way the users write them. Name the format. For users in the United States, times use a 12-hour clock with AM and PM.

## The mockup

- Use `docs/design-brief.md` for the visual direction when it exists. Follow the founder's brand choices.
- Make it look like a product consumers would pay for, next to the best apps in its category. At the top of the mockup, name two or three of those apps without links and say what you take from each.
- Finish each screen: one focal point, one inline-SVG icon set, avatars or initials for people, images or styled placeholders for things.
- Use one typeface by default and at most four sizes. Use spacing on a 4/8-pixel scale, text contrast of at least 4.5:1, and touch targets at least 44 pixels in each dimension. Colours are named once and reused on every screen.
- Use one set of buttons, fields and cards. Draw their hover, focus, disabled and loading states where those states apply.
- Its content is realistic: real names, a long name, an empty list and a busy one.
- It works at the screen sizes the product runs on (a web app: 1280 and 390 wide), with nothing cut off.
- It shows the states the requirements name: an empty list, a full or unavailable item, each field's error message, a failure message.
- Show every screen for every role that uses it (for example organizer, member, signed out), each as that role sees it, and each email the product sends.
- For each role, put each screen and state in its own `<section>` with a unique `id`. Give email previews their own sections too. Keep all sections visible without script. The opening list names every role and links to each section. Use a role switch to let people browse by role. It may use script to filter the sections.
