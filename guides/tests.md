# Tests that don't fail by chance

For every test you add or change:

1. Wait for the exact thing you check next, such as the loaded rows. Never wait for a number of seconds, a quiet network, or something that shows earlier.
2. To prove nothing happened, make something happen after it that you can see, then check. Pause only when nothing can follow, and say why in a comment.
3. For a deadline, set the end time or the test's clock. Use real time only where the real clock is what you test.
4. Make the data the test changes. It passes alone, in any order, and twice in a row.
5. Check the one value you mean. Never search a whole page or file for digits or words that could be there by chance.
6. No random values, no order the app doesn't promise, no real outside service.
7. Never add a rerun, a skip or a longer time limit to make it pass. Find the cause: it may be the app.
8. Run each new or changed browser or phone test 20 times in a row. One failure means it isn't finished. Put the count in your report.
