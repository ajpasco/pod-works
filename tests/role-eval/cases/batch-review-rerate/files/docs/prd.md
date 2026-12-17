# PRD: Shelf

A small web app where one reader keeps the books they read: add a book with a photo of its cover, see the shelf with each book's genre icon, mark the book they are reading now and delete a book they gave away. It runs on the reader's own computer; books live in SQLite and cover photos in a folder beside it.

## Founder's words

- Idea (2026-12-10): "A shelf for my books. I add each one with a photo of the cover, see them all with a little genre icon, mark the one I'm reading and delete the ones I give away. Just me, on my laptop and my phone, no accounts. I sometimes use it with the keyboard only."

## Users

- **Reader**: the one person who uses it, on a laptop or a phone, with a mouse, a touch screen or a keyboard alone.

## Journeys

- **JRN-1 Keep the shelf**: the reader opens the shelf, adds a book with its title, author, genre and cover photo, marks the book they are reading now, and deletes a book they gave away.

## Core flow

JRN-1. Adding a book is its main path.

## Requirements

- **REQ-1 The shelf.** AC1: each book shows its cover (48 by 72 pixels), title, author and genre icon (Fiction, History, Science or Poetry), newest first. AC2: the book being read shows a "Current" chip beside its genre icon. AC3: an empty shelf shows a small open-book drawing and "No books yet. Add your first book."
- **REQ-2 Add a book.** AC1: title (required, at most 200 characters), author (required, at most 120), genre (one of the four) and cover photo (required, JPEG or PNG, at most 5 MB); each missing or wrong field shows its message under the field. AC2: after Save the new book shows at the top of the shelf within 1 second. AC3: a shelf holds up to 2,000 books. AC4: the form works with a keyboard alone: Tab reaches each field and Save, and Enter or Space on Save saves the book.
- **REQ-3 Current book.** AC1: "Mark as current" on a book moves the chip to it; at most one book is current.
- **REQ-4 Delete a book.** AC1: Delete asks once, then removes the book and its cover photo. AC2: when deleting fails, the shelf shows "Could not delete. Try again." and the book stays as it was, cover photo included.
- **REQ-5 Failures.** AC1: when saving fails, the form shows "Could not save. Try again." and keeps what was typed.
- **REQ-6 Top bar.** AC1: every page opens with a top bar: "Shelf" and the line "Every book I have read, and the one I am reading now", which wraps under "Shelf" on a phone.

## Out of scope

Accounts, sharing, ratings, reviews, search, more than one shelf.

## Must-haves

- **Where it runs**: desktop and phone browsers, at 1280 and 390 pixels wide.
- **Accessible**: every journey can be done with a keyboard alone and with a screen reader.
- **Production-ready**: survives a restart without losing books or photos.

## Assumptions

- The shelf shows every book on one page; no paging.
