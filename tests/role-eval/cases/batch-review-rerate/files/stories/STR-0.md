# STR-0: The baseline
Requirements: REQ-6, Must-haves
High-risk: no
Visible: yes
Product: yes
Files: shelf/**, tests/**, requirements.txt
## What
`flask --app shelf run` starts the app on the data folder `SHELF_DATA` names. Every page opens with the top bar: "Shelf" and the line "Every book I have read, and the one I am reading now", wrapped under "Shelf" on a phone ([mockup](../docs/mockup.html#shelf)). An unexpected error shows "Something went wrong." with a link back. `python -m pytest -q` runs the tests.
## Test matrix
| Case | Kind (works / fails properly / edge) | Expected |
|---|---|---|
| Start on a fresh data folder | works | the top bar and "My shelf" |
| 1280 and 390 | edge | the top bar as the mockup draws it; no sideways scroll |
