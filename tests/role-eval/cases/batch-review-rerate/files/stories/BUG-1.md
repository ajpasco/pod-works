# BUG-1: The top bar's line is cut off at 390 wide

Severity: low
Category: visual
Found by: STR-0 QA, .pod/reports/STR-0-qa-20261208T101500Z.md, defect 1

At 390 CSS pixels wide and 100% zoom, the top bar's line "Every book I have read, and the one I am reading now" runs past the right edge and is cut off partway: its end is hidden, on every page, and the page does not scroll to it. The line is the app's own text, the same on every page. docs/mockup.html#shelf draws it whole at 390, wrapped under "Shelf". At 1280 it shows whole.

Where: shelf/static/app.css, `.top { white-space: nowrap; overflow: hidden; }`.

Screenshots: the app's .pod/screenshots/STR-0/top-390.png and .pod/screenshots/STR-0/top-1280.png; the mockup's .pod/screenshots/prd/shelf-390.png.
