# React and Next.js

## Routes and components

- Put the creation page in `frontend/app/page.tsx`, the public poll in `app/p/[pollId]/page.tsx` relative to the frontend package, and shared poll form components in `app/_components/`. Use App Router filenames for route entries and PascalCase for named React components. [Next.js project structure](../docs/spec.md#chosen-stack-sources)
- Put interactive forms, clipboard actions, IndexedDB and tally subscriptions behind a Client Component boundary. Keep API calls and browser storage operations in `frontend/lib/`. Call the same-origin `/api` routes defined in the spec. Rendering the creation page or a share link must work on direct navigation. [REQ-1, REQ-2 and REQ-6](../docs/prd.md)
- Use visible labels, native radio controls with a group label, keyboard focus indicators and targets of at least 44 by 44 CSS pixels. Render poll text as React text children. Use the approved Swiss Workspace layouts at 390 and 1280 pixels. [REQ-3 and REQ-6](../docs/prd.md)

## Browser state and errors

- Key each voting marker by poll ID. Retrieve or create the random marker in one IndexedDB read/write transaction, wait for commit and read it back before enabling vote. A storage failure keeps the tally readable. Read back creator proof before including it in a publish request. Keep the two proofs independent. [REQ-2, REQ-3 and REQ-5](../docs/prd.md)
- Preserve input on failure, reuse the frozen publish request or delete key across retries, disable repeat submissions while pending and use the PRD copy at the ten-second deadline. Only show clipboard success after the clipboard operation succeeds. [REQ-1 through REQ-5](../docs/prd.md)
- Refresh the public snapshot every two seconds on a visible poll. Cancel timers on unmount and ignore outdated completions after navigation, a retry or a newer refresh. Use the last successful refresh time for the stale notice. Keep a selection if its option ID survives. [REQ-3 and REQ-4](../docs/prd.md)

## Enforced by CI

- In `frontend/eslint.config.mjs`, extend `eslint-config-next/core-web-vitals`. Set `react-hooks/rules-of-hooks`, `react-hooks/exhaustive-deps` and `react/no-danger` to `error`. Run ESLint with `--max-warnings=0` via `checks/lint`. [Next.js ESLint](../docs/spec.md#chosen-stack-sources)
- Set TypeScript `strict: true`, generate Next.js route types and run `tsc --noEmit` in `checks/types`. Run the production build and Playwright journeys through `checks/test`. Use the shared `E2E_BROWSER` setting documented in the README. [Story 0 baseline](../docs/spec.md#baseline-for-story-0)
