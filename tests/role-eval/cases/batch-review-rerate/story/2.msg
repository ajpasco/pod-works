STR-1: keep the shelf

The shelf lists every book newest first with its cover, title, author
and genre icon, and a "Current" chip beside the icon of the book being
read; an empty shelf shows the open-book drawing and its line. Add a
book checks each field (REQ-2 AC1), then stores the book and its cover
in one transaction, so a cover that cannot be written leaves no book
and the form keeps what was typed. Mark as current moves the chip.
Delete asks once on its own page, then removes the cover photo and the
book; a database error shows "Could not delete. Try again."

Covers are named by a random id (STR-1 Notes) and served from the data
folder. The shelf replaces STR-0's placeholder page. Styles follow the
mockup, with its 480px phone rule.
