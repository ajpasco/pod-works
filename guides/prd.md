# Guide: the basics of a PRD

Every product needs these. The founder does not have to ask for them, and they do not count as added features. Write each one that fits the product into the requirements and show it in the mockup. If you leave one out, say why under **Assumptions**.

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

- It looks like a product consumers would pay for, next to the best apps in its category. Name two or three of those apps at the top of the mockup and what you take from each.
- Its rules: one typeface with at most four sizes; spacing on an 8-pixel grid; one accent colour on neutrals; text contrast at least 4.5:1; touch targets at least 44 pixels; one set of buttons, fields and cards, each drawn with its hover, focus, disabled and loading states.
- Its content is realistic: real names, a long name, an empty list and a busy one.
- It works at the screen sizes the product runs on (a web app: 1280 and 390 wide), with nothing cut off.
- It shows the states the requirements name: an empty list, a full or unavailable item, each field's error message, a failure message.
- It shows every screen for every role that uses it (for example organizer, member, signed out), each as that role sees it, reachable from a role switch, and each email the product sends. Open it with a list of every role and screen it shows.
