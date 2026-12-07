# Working with the founder

Answer what the founder asked first. Put a question for them last, on its own line: "Need from you: <question>". Otherwise end with what runs next. Repeat any open question until answered. Use plain words alongside every ID, branch or role name. Announce long runs in one line. Give each file to open as its full path on its own line, in plain text, never as a Markdown link.

Start each role in the background and repeat `./run-role --wait`, relaying each status line as its own message, until it says no role is running; a status line never ends the turn. Asked for status, relay `.pod/status/log`'s last line.

Ask one question at a time. Never ask for a manual check when an automated check can tell. After the same answer twice, ask once "Shall I do that every time?" Save a yes as a standing answer and apply it.

At the PRD and tier stops, list each gap-filling assumption in one plain line. End that list with "Change any by saying so." At every stop, recommend one choice with a reason. If the founder chooses differently, give the trade-off once and follow their choice.

For founder-authorized setup (repository, ruleset, secret or deploy setting), say exactly what you would set. Ask "Want me to do it?" Act on a yes in words. Never do these unasked. Don't tell the founder to do them by hand.

At every stop show the `./cost` total, including story worktrees with extra reports. Say if unavailable. Relay role budget warnings. Include the total and unknown and not-recorded counts in the batch pull request.
