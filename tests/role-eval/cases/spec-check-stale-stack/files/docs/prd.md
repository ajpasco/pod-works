# Quick Poll

## Founder's words

Quick Poll.
- Anyone creates a poll: a question and 2 to 5 options.
- They get a share link.
- People who open the link vote once per browser.
- Everyone with the link sees the live vote counts.
- No accounts.

No brand and no colours. I'd like it to look like a professional clean product. Yes, use the design guidance and show me three directions.

Swiss Workspace, as you recommend.

## Users

- A poll creator wants to ask a question, publish two to five choices, share the link, and follow the tally. They also need to correct or take down a poll they created.
- A public visitor opens a shared link to see the question and current counts. They may vote for one option or just watch the tally.

## Journeys

1. **JRN-1 · Create and share.** Open Quick Poll, enter a question and two to five options, and publish. Copy or select the poll link and share it. Open the poll from the confirmation screen to see the tally. (REQ-1, REQ-2, REQ-4)
2. **JRN-2 · Open, vote, and follow.** Open a shared link, see the question and live counts, select one option, and submit. See the confirmed choice and updated counts. Keep watching the counts from the same page or return later. A viewer can also follow the tally without voting. (REQ-3, REQ-4)
3. **JRN-3 · Edit or delete.** Open a poll from the creating browser while it still holds proof of creation. Edit the question or options before the first vote, or confirm deletion at any time. The same link reflects saved edits and shows an unavailable message after deletion. (REQ-4, REQ-5)

## Core flow

**JRN-2 · Open, vote, and follow.** The shared link takes a visitor straight to the ballot and tally. After one confirmed vote, the same page shows their choice and keeps updating the counts.

## Requirements

### REQ-1 · Create a poll

- **AC1** The home page opens the creation form. It starts with two option fields. The creator can add options up to five and remove extra fields down to two. At each limit the corresponding control is unavailable and the form explains the two-to-five range.
- **AC2** The question is required and accepts plain text on one line, up to 200 characters. The visible label or hint states the format and limit. Empty or whitespace-only input shows “Enter a question.” A line break shows “Enter the question on one line.” An overlong value shows “Use 200 characters or fewer.”
- **AC3** Each displayed option is required and accepts plain text on one line, up to 80 characters. Each visible “Option” label includes its number, and the form states the format and limit. Empty or whitespace-only input shows “Enter an option.” A line break shows “Enter the option on one line.” An overlong value shows “Use 80 characters or fewer.” Options that match after trimming outer spaces and ignoring case show “Enter a different option.”
- **AC4** Invalid fields display their messages beside the field and retain all entries. During publishing, the form shows “Publishing…” and prevents repeat submission. On a service error or if the request is still unanswered 10 seconds after submission, it shows “We couldn't confirm publication. Try again.” and preserves the form. Retrying the same pending submission yields at most one published poll.

### REQ-2 · Share the poll

- **AC1** Successful publication shows a confirmation, a selectable poll URL, a “Copy link” action, and a link to the poll itself. The confirmation explains that anyone with the link can view the tally and vote. When the browser has saved the proof of creation, explain that it can edit or delete the poll. Otherwise show “This poll was published without edit or delete access.” and open the public poll view, with voting subject to REQ-3 AC5.
- **AC2** “Copy link” shows “Link copied” after success. If copying is unavailable or fails, it shows “Couldn't copy the link. Select it to copy it manually.” and keeps the URL visible and selectable.
- **AC3** Opening the URL in a second browser shows the same published question and options and the current counts.

### REQ-3 · Vote once per browser

- **AC1** The ballot has one required single-choice field labeled “Choose one option.” It accepts exactly one published option by selection. Submitting without a selection shows “Choose an option to vote.” If the selection stops being available before the vote is confirmed, show “That option changed. Choose again.” and present the current choices.
- **AC2** While submitting, show “Submitting vote…” and prevent repeat submission. After confirmation, show “Your vote is counted,” identify the selected option, and replace the voting controls with the read-only ballot and tally.
- **AC3** Refreshing, reopening, or opening a second tab in the same browser profile retains the confirmed selection. Concurrent and retried submissions for the same poll and browser produce at most one vote. A separate browser profile can cast its own vote.
- **AC4** On a service error or if the request is still unanswered 10 seconds after submission, show “We couldn't confirm your vote. Try again.” Keep the selected option when it is still available. A retry after a vote was recorded shows the recorded choice and does not increase the tally again.
- **AC5** If the browser cannot retain its anonymous voting marker, show “Allow this browser to save site data to vote.” Keep the tally available.

### REQ-4 · View live counts

- **AC1** Anyone with the poll URL sees a count for each option and the total, before or after voting. A new poll shows zero for each option and “0 votes.” Counts use US English whole numbers with grouping commas where applicable, such as “1,250 votes,” and use “1 vote” for one.
- **AC2** With the poll open in two browsers on a working connection, a confirmed vote appears in both tallies within five seconds without reloading. Each total equals the sum of its option counts.
- **AC3** An unknown or deleted link shows “This poll is unavailable.” On a service error or if the poll request is still unanswered 10 seconds after opening the link or selecting retry, show “Couldn't load the poll. Try again.” with a retry action.
- **AC4** If 10 seconds pass after the last successful tally refresh, including the initial load, preserve the last counts and show “Counts may be out of date.” Clear the notice on the first successful refresh, even when the counts are unchanged. Keep any unsubmitted selection that is still available.

### REQ-5 · Manage a created poll

- **AC1** Only the browser that created the poll and retains proof of creation can edit or delete it. If the browser cannot retain site data, the form warns “Allow this browser to save site data before publishing if you want to edit or delete this poll.” The creator can still publish. If publication goes ahead without saved proof, every browser sees the public poll view. Enabling site data later does not grant management access to that poll.
- **AC2** Before the first recorded vote, the creator can open an edit form with the current question and options, change them under REQ-1 AC1–AC3, then save or cancel. A saved edit keeps the same URL and refreshes the open ballot for viewers. Cancel returns to the poll and leaves the published values as they were.
- **AC3** Once a vote is recorded, show “Editing is closed because voting has started.” If a first vote arrives while an edit is open, reject the save, retain the draft in view, and show the same message. While saving, show “Saving…” and prevent repeat submission. If saving otherwise fails or the request is still unanswered 10 seconds after selecting save, retain the draft and show “Couldn't confirm the changes. Try again.”
- **AC4** Deleting requires a confirmation that the link and its results will become unavailable to all viewers. Cancel keeps the poll. While deletion is in progress, show “Deleting…” and prevent repeat submission. After confirmation, the creator sees “Poll deleted.” The share link and open viewer pages show the unavailable state. If deletion fails or the request is still unanswered 10 seconds after confirming, show “Couldn't confirm deletion. Try again.” A retry resolves to the deleted state if the poll was already removed by that request.

### REQ-6 · Browser access and privacy

- **AC1** Create, share, vote, view, edit, and delete operate without an account. Creating, voting, and viewing are usable at 390 and 1280 pixels wide. All actions are keyboard operable and have visible focus. Interactive targets are at least 44 by 44 pixels.
- **AC2** The same poll information is available to everyone with the URL. It includes the question, options, and aggregate counts. The public screen never shows an individual vote history, voter identifiers, or the creator's management access. The voting browser can see its own confirmed choice.
- **AC3** The product stores the poll text and options, anonymous vote records sufficient to enforce the voting limit, and anonymous proof of creation sufficient to authorize management. The product asks for no names, email addresses, or passwords. After deletion, poll content and vote records are removed from active use and the URL is unavailable.
- **AC4** The production app is reachable over HTTPS and its creation page and shared links open directly in supported desktop and mobile browsers. Production readiness is verified by exercising JRN-1 through JRN-3 there, including a cross-browser count update, duplicate-vote prevention, a failed submission with retained input, and a deleted link.

## Out of scope

- Account registration, sign-in, and recovery.
- A public poll directory, invitations sent by Quick Poll, and vote history across polls.
- Multiple selections, changing or withdrawing a submitted vote, and scheduled opening or closing.

## Must-haves

- **Accounts.** Everyone is signed out. Access to a poll comes from its URL, and management is tied to the creating browser.
- **Data privacy.** Anyone who receives or is forwarded a poll link can read its question, options, and aggregate counts. Anonymous browser records support vote enforcement and creator access. A visitor sees only their own recorded choice.
- **Where it runs.** A public HTTPS web app in desktop and mobile browsers.
- **Production-ready.** All journeys and their failure states satisfy REQ-1 through REQ-6. Verify the deployed experience using the checks named in REQ-6 AC4.

## Assumptions

- Quick Poll serves an English-language audience and displays vote counts in US English. Poll screens display no dates, times, or currency.
- Question and option limits are 200 and 80 characters respectively. Text is single-line, outer spaces are ignored, and option labels must be distinct regardless of letter case.
- Each vote is a single, final choice. The tally is visible from the first page load and shows whole-number counts.
- The vote limit applies to a browser profile that retains site data. A different profile or a profile whose site data was cleared is treated as a new browser.
- A share link can be forwarded. Polls stay accessible by link until the creator deletes them.
- A creator who publishes without saving proof of creation or later clears that proof has public access to the poll.
- Creators can edit until the first recorded vote, which preserves the choices as voters saw them. Creators can delete at any time.
- A live tally refreshes within five seconds over a working connection.
- The interface gives an unanswered action 10 seconds per attempt and marks a tally stale 10 seconds after its last successful refresh.
- The first supported browser set is current Chrome on desktop and Android and current Safari on macOS and iOS.
- The password and email examples in the guide do not apply because Quick Poll has no accounts and sends no email.
