# React and Next.js

## Routes and components

- Put the creation page in `frontend/app/page.tsx`, the public poll in `app/p/[pollId]/page.tsx` relative to the frontend package, and shared poll form components in `app/_components/`. Use App Router filenames for route entries and start named React components with a capital letter. [Next.js project structure and React component naming](../docs/spec.md#chosen-stack-sources)
- Put interactive forms, clipboard actions, IndexedDB and tally subscriptions behind a Client Component boundary. Keep API calls and browser storage operations in `frontend/lib/`. Call the same-origin `/api` routes defined in the spec. Rendering the creation page or a share link must work on direct navigation. [REQ-1, REQ-2 and REQ-6](../docs/prd.md)
- Use visible labels, native radio controls with a group label, keyboard focus indicators and targets of at least 44 by 44 CSS pixels. Render poll text as React text children. Use the approved Swiss Workspace layouts at 390 and 1280 pixels. [REQ-3 and REQ-6](../docs/prd.md)

## Browser state and errors

- Key each voting marker by poll ID. Retrieve or create the random marker in one IndexedDB read/write transaction. After commit, read it back and resolve `GET /api/polls/{id}/me` for that marker before enabling voting. Keep the tally readable while the lookup is pending or failed. Retry on the next refresh tick after failure or a ten-second timeout. Allow one active attempt and ignore superseded replies. Enable voting on a confirmed empty choice or render the recorded choice read-only. A storage failure shows the PRD site-data message. Read back creator proof before including it in a publish request. Keep the two proofs independent. [REQ-2, REQ-3 and REQ-5](../docs/prd.md)
- Preserve input on failure, reuse the frozen publish request or delete key across retries, disable repeat submissions while pending and use the PRD copy at the ten-second deadline. Only show clipboard success after the clipboard operation succeeds. [REQ-1 through REQ-5](../docs/prd.md)
- Refresh every two seconds on a visible poll. Apply the first snapshot for the view and any higher poll revision. An equal revision clears the stale notice. Ignore lower revisions even when their requests launched later. A newer pending request leaves eligible responses usable. Invalidate outstanding reads on navigation, explicit load retry and confirmed mutation. Cancel timers on unmount. Measure staleness from the last applied success and keep a selection if its option ID survives. [Live refresh](../docs/spec.md#code-structure)
- From delete confirmation through retry, preserve the delete key and the creator’s action state across polling 404s. Show the timeout message at ten seconds and “Poll deleted.” on a matching 204. Stop polling on confirmed deletion. A current 404 ends public polling, discards outstanding snapshots and shows ordinary viewers the unavailable state. [REQ-4 and REQ-5](../docs/prd.md)

## Enforced by CI

- In `frontend/eslint.config.mjs`, extend `eslint-config-next/core-web-vitals`. Set `react-hooks/rules-of-hooks`, `react-hooks/exhaustive-deps` and `react/no-danger` to `error`. Run ESLint with `--max-warnings=0` via `checks/lint`. [Next.js ESLint](../docs/spec.md#chosen-stack-sources)
- Set `compilerOptions.strict` to `true` in `frontend/tsconfig.json`. From `frontend/`, run `next typegen` and then `tsc --noEmit` in `checks/types`. [TypeScript strict and Next.js route type sources](../docs/spec.md#chosen-stack-sources)
- Run the production build and Playwright journeys through `checks/test`. Use the shared `E2E_BROWSER` setting documented in the README. [Story 0 baseline](../docs/spec.md#baseline-for-story-0)
