# Rules: TypeScript and Vite

For builders and reviewers. Each rule can be checked against a diff. The reason follows in brackets: a PRD requirement, one of the founder's seven conventions (C1 to C7, in `docs/prd.md` under `## Founder's words`), or a source `[S<n>]` listed in `docs/spec.md`. `docs/spec.md`, `## Engineering: Simple`, describes the same structure.

## Layers

1. Imports go one way: `src/main.ts` → `src/components/` → `src/services/` → `src/constants/`. A file never imports from a layer to its left. (C5, C6)
2. `localStorage` and the `storage` event appear only in `src/services/todo-service.ts`. (C5)
3. Components never change a to-do or the list themselves. Every change is one call to a `todo-service` action. (C5)
4. `src/services/todo-rules.ts` calls no browser API: no `window`, `document` or `localStorage`. (C5, C7)
5. `src/constants/strings.ts` is imported only by files in `src/components/` and by `src/main.ts`. Services return reason codes and to-do text, never the app's own wording. (C3, REQ-7 AC4)
6. CSS files and font packages are imported only in `src/main.ts`. [S20]
7. `import.meta` and `import()` appear only in `src/main.ts`, and only as `if (import.meta.env.DEV)` around the `import()` of `src/services/sample-data.ts`. [S21]

## Folders

8. Source folders are `src/components/`, `src/services/`, `src/constants/` and `src/styles/`. Tests are in `tests/unit/` and `tests/e2e/`. A diff adds no other folder under `src/` or `tests/`. (C6)
9. `src/constants/` holds exactly two files, `strings.ts` and `constants.ts`. (C3, C4)
10. No file under `src/` or `tests/`, and no `index.html` or root config file, is over 150 lines. (C7)
11. `tsconfig.json` keeps every `compilerOptions` line of the Vite `vanilla-ts` starter. Only `include` differs: it is `["src", "tests"]`, with no root config file in it. [S20]
12. `package.json` gains no UI, CSS or state library. Any new package is named in the commit body with the requirement it serves. (C1)

## Naming

13. Every file and folder under `src/`, `tests/` and `public/` is kebab-case, such as `todo-item.ts`. (C2)
14. A component's CSS is in `src/styles/` under the component's file name: `todo-item.css` for `todo-item.ts`. (C1, C7)
15. CSS class names are kebab-case. Colour values (hex, `rgb`, `hsl`) appear only in `src/styles/tokens.css`. (C1, REQ-9 AC5)
16. A unit test is `tests/unit/<source-file>.test.ts`. An end-to-end test is `tests/e2e/<journey>.spec.ts`. Vitest is pointed at the first folder and Playwright at the second, so neither runs the other's files. [S23][S24]

## Text and constants

17. No text the owner sees or a screen reader speaks is written in `src/components/`, `src/services/` or `src/main.ts`. It comes from `strings.ts`, including the "…" that ends a shortened to-do in the delete notice. Two exceptions: the page title in `index.html`, and the text of the sample to-dos in `src/services/sample-data.ts`. (C3)
18. In `.ts` files under `src/`, outside `src/constants/`, no number other than -1, 0 and 1 is written, and no storage key. Limits, keys and timings are imported from `constants.ts`. (C4)
19. Tests write expected text out in full from the PRD. They never import `strings.ts`, so a wrong word in it fails a test. (The exact messages in REQ-1 AC4, REQ-2 AC4 and AC5, REQ-4 AC4, REQ-5 AC2, REQ-7 AC1 and AC3)

## Errors

20. Service actions report bad input by return value, `{ ok: false, reason }`. They do not `throw`. (REQ-2 AC4, REQ-4 AC4)
21. `try` and `catch` appear only in `src/services/`. A caught storage error sets `saveFailed` or `readFailed` in the state. (REQ-7 AC1, AC3)
22. No `error.message`, error name or code reaches a string shown to the owner. (REQ-7 AC4)
23. `console.error` appears only in `src/services/todo-service.ts`. No other `console` call is in `src/`. [S29]

## Data and safety

24. The saved value is a JSON array of `{ text, done }` under the key in `STORAGE_KEY`. A diff adds no other saved field or key. (Data privacy must-have)
25. A change to the saved shape gives `STORAGE_KEY` its next version, leaves the old key's data in place, and adds a unit test that reads the old shape. (REQ-6 AC2)
26. Saved JSON is shape-checked in `todo-rules.ts` before use. (REQ-7 AC3)
27. `innerHTML`, `outerHTML` and `insertAdjacentHTML` are never used in `src/`. Text reaches the page through `textContent`. [S30]
28. `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`, `cookie`, `sessionStorage` and `indexedDB` are never used in `src/`. (REQ-6 AC3)
29. No address of another website appears in `index.html` or under `src/`: no script, style sheet, font or image is loaded from one. (REQ-6 AC3, Data privacy must-have)

## Tests

30. Unit tests run in Vitest's jsdom environment, set once in `vite.config.ts`. [S22][S23]
31. In code and scripts, browser names appear only in `playwright.config.ts`, which reads `E2E_BROWSERS`. No test file and no `checks/` script names a browser, and no test file sets a screen size. [S24][S25]
32. Each end-to-end file that opens a screen scans it with `@axe-core/playwright`, using the tags `wcag2a`, `wcag2aa`, `wcag21a`, `wcag21aa` and `wcag22aa`. (REQ-9, WCAG 2.2 AA must-have) [S9][S26]

## Enforced by CI

`checks/lint` runs ESLint with `--max-warnings 0`, then two shell checks. `eslint.config.mjs` extends `js.configs.recommended` and `tseslint.configs.recommended` [S27]. `checks/types` runs `tsc --noEmit` over `src/` and `tests/` [S2].

- **CI checks in full:** rules 1, 6, 10, 13, 23 and 28.
- **CI checks in part:** rules 2, 4, 5, 7, 18 and 27. The last column says what the reviewer still checks.
- **The reviewer alone checks:** rules 3, 8, 9, 11, 12, 14 to 17, 19 to 22, 24 to 26 and 29 to 32.

ESLint keeps only the last setting of a rule that matches a file [S34]. So each file's block in `eslint.config.mjs` lists every global, selector and import pattern below that applies to that file.

| Rule | Tool and lint rule | Setting | Left to the reviewer |
|---|---|---|---|
| 1 | ESLint `no-restricted-imports` | For `src/services/**`: patterns `**/components/**`, `**/styles/**`, `**/main*`. For `src/constants/**`: those plus `**/services/**`. For `src/components/**`: `**/main*`. | Nothing. Row 7 forbids `import()` outside `src/main.ts`. |
| 2, 28 | ESLint `no-restricted-globals` with `checkGlobalObject: true` | In `src/**`: `localStorage`, `sessionStorage`, `indexedDB`, `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource`. `src/services/todo-service.ts` alone leaves out `localStorage`. | Nothing. |
| 2 | ESLint `no-restricted-syntax` | In `src/**` except `todo-service.ts`: selectors `CallExpression[callee.property.name='addEventListener'][arguments.0.value='storage']`, `CallExpression[callee.name='addEventListener'][arguments.0.value='storage']` and `AssignmentExpression[left.property.name='onstorage']`. | A `storage` listener written any other way, such as the event name held in a variable. |
| 4 | ESLint `no-restricted-globals` | For `src/services/todo-rules.ts`: also `window` and `document`. | Any other browser API in `todo-rules.ts`, such as `navigator`, `location` or a timer. |
| 5 | ESLint `no-restricted-imports` | For `src/services/**`: pattern `**/constants/strings*`. For `src/constants/constants.ts`: pattern `**/strings*`. | That services return reason codes and to-do text, not wording. |
| 6 | ESLint `no-restricted-imports` | In `src/**` except `src/main.ts`: patterns `*.css`, `@fontsource*`. | Nothing. |
| 7 | ESLint `no-restricted-syntax` | In `src/**` except `src/main.ts`: selectors `MetaProperty` and `ImportExpression`. | In `src/main.ts`: that the only use is `if (import.meta.env.DEV)` around the `import()` of `sample-data.ts`. |
| 10 | Shell step in `checks/lint` | `wc -l` over `src/`, `tests/`, `index.html` and the root config files; fails above 150. | Nothing. |
| 13 | Shell step in `checks/lint` | `find src tests public`; fails on a name that does not match `^[a-z0-9]+(-[a-z0-9]+)*(\.[a-z0-9]+(-[a-z0-9]+)*)*$`. | Nothing. |
| 18 | ESLint `@typescript-eslint/no-magic-numbers`, with the base `no-magic-numbers` off [S35] | In `src/**/*.ts` except `src/constants/**`: `ignore: [-1, 0, 1]`. | A number given a name outside `constants.ts`, such as `const LIMIT = 200`, which the lint rule allows [S29]. A storage key written outside `constants.ts`. |
| 23 | ESLint `no-console` | In `src/**`: error. `src/services/todo-service.ts`: `allow: ['error']`. | Nothing. |
| 27, 28 | ESLint `no-restricted-properties` | In `src/**`: property `innerHTML`, `outerHTML`, `insertAdjacentHTML`, `sendBeacon` and `cookie` on any object. | For rule 27: that text is put on the page with `textContent`. |
