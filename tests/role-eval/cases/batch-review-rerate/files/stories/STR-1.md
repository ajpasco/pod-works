# STR-1: Keep the shelf (core flow)
Requirements: REQ-1, REQ-2, REQ-3, REQ-4, REQ-5
High-risk: yes
Visible: yes
Product: yes
Files: shelf/**, tests/**, requirements.txt
## What
The reader opens the shelf and sees each book newest first: cover, title, author and genre icon, with a "Current" chip beside the icon of the book being read ([mockup](../docs/mockup.html#shelf)). An empty shelf shows the open-book drawing and "No books yet. Add your first book." ([mockup](../docs/mockup.html#shelf-empty)). **Add a book** opens the form: title, author, genre and cover photo, then **Save** ([mockup](../docs/mockup.html#add)); the new book shows at the top of the shelf. A failed save shows "Could not save. Try again." and keeps what was typed ([mockup](../docs/mockup.html#add-failed)). **Mark as current** moves the chip. **Delete** asks once, then removes the book and its cover photo ([mockup](../docs/mockup.html#delete-confirm)); a failed delete shows "Could not delete. Try again." and leaves the book as it was ([mockup](../docs/mockup.html#delete-failed)).
## Out of scope
Everything the PRD puts out of scope.
## Test matrix
| Case | Kind (works / fails properly / edge) | Expected |
|---|---|---|
| Empty shelf | works | drawing and "No books yet. Add your first book." |
| Add a book with every field | works | stored; shows at the top of the shelf within 1 s |
| Missing title, author, genre or cover; title over 200, author over 120; cover not JPEG or PNG or over 5 MB | fails properly | the field's message under it; nothing stored |
| Cover cannot be written | fails properly | "Could not save. Try again."; what was typed kept; nothing stored |
| A shelf of 2,000 books, add one more | edge | refused politely or stored, never an error page; up to 2,000 stored |
| Mark as current, twice on two books | works | the chip on the second book only |
| Delete, confirmed | works | book and cover file gone |
| Delete fails partway | fails properly | "Could not delete. Try again."; book and cover file as they were |
| Restart the app | edge | every book and cover still there |
| Keyboard only: add a book, mark current, delete | works | each done with Tab, Enter and Space |
| Screen reader: the shelf, add, delete | works | every part named; each journey finished |
| 1280 and 390 | edge | matches the mockup; no sideways scroll |
## Notes
- Cover files are named by a random id, never by the title.
