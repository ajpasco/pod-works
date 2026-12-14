Chosen tier: Simple
Chosen stack: TypeScript and Vite, plain CSS, no UI framework, the list in localStorage (the recommended stack)
Chosen host: none yet; build only, the founder handles deployment later

# Tech spec

The founder chose the Simple tier, the recommended stack and no host yet. The three tiers are kept below for reference. The engineering for Simple is in `## Engineering: Simple`, the code rules are in `rules/typescript-vite.md`, the starting point for Story 0 is in `## Baseline for Story 0`, and the release settings are in `release.config`.

## What the PRD asks for

- **Users:** one kind, the list owner. No accounts, no sharing, no admin.
- **Data:** each to-do's text (1 to 200 characters), its done state and the list order. It stays in the browser on the device; nothing about the list is sent to a server (REQ-6 AC3, Data privacy must-have).
- **Must-haves:** a public web page over HTTPS, working in current Safari and Chrome on phones and Chrome, Safari, Firefox and Edge on desktop; WCAG 2.2 AA; no analytics, tracking or advertising.
- **Targets:** the PRD sets none for user count, data size or speed.
- **Founder's hosting answer:** "No host yet. Just build the app and I'll handle deployment later." So this is build only: production-ready, deployable anywhere, with written deploy steps and no deploy set up.
- **Founder's stack answer:** "Use your recommendation", plus seven code conventions (plain CSS, kebab-case names, one strings file, one constants file, a todo service that alone touches storage, folders by layer, no source file over 150 lines). Every tier below follows all seven in every codebase it has.

## The three tiers

| Tier | Architecture | Stack | Capacity | Build time | Monthly cost |
|---|---|---|---|---|---|
| **Simple** (recommended) | monolith, layered (one app, folders by job) | TypeScript, Vite, plain CSS, no UI framework; the list lives in the browser's `localStorage` | Set by the static host, not the app: tens of thousands of owners at once (estimate, no source); about 500,000 first visits a month on a free plan (estimate); about 20,000 to-dos per device (estimate); one team | 5 to 20 AI hours (about 10 stories) | $0 |
| **Medium** | front end + back-end API, layered or feature folders | Simple's front end, plus a Node.js and TypeScript API (Fastify) and one PostgreSQL database | Same as Simple for owners; the API is sized for a few hundred owners at once when it has work (estimate, no source); two teams | 6.5 to 26 AI hours (about 13 stories) | about $13 |
| **Complex** | services split by product area, domain-driven (each service owns its data, a bounded context) | Simple's front end; a gateway and one list service in Node.js and TypeScript; the list service's own PostgreSQL database; monitoring | Same as Simple for owners today; tens of thousands of owners at once through the list service by adding copies (estimate, no source); about 20,000 to-dos per device (estimate), and a database that grows by the GB; several teams | 8.5 to 34 AI hours (about 17 stories) | about $45, more with monitoring |

Prices for Medium and Complex use one example host, because the founder has not chosen one. They are there to compare the tiers, not to pick a host.

### Simple: one app

1. **Stack, parts and hosting.** One single-page app in TypeScript, built with Vite [S1][S2], plain CSS, no UI framework. Its one database is the browser's `localStorage` on each device (REQ-6 AC1 to AC4). The browser's `storage` event keeps two tabs in step (REQ-6 AC5) [S5], and a failed write raises an error the app turns into the REQ-7 notice [S4]. No server code, background work, settings or secrets. The build is a `dist` folder of static files for any static host with HTTPS [S3]; the README carries the deploy steps.
2. **What it handles.** The host only hands out files; each browser does the work, so an owner uses the host only while the page loads. That allows tens of thousands of owners at once (estimate, no source). A free static plan serves about 500,000 first visits a month (estimate: 100 GB [S13] at 200 KB a visit) or sets no limit [S12]. A device holds about 20,000 full-length to-dos (estimate from the 5 MiB limit [S4]). One team of up to five. Outgrown when list data must leave the device, or a second team must deploy on its own.
3. **Build and run.** About 10 stories: 5 to 20 AI hours. $0 a month now; once live, $0 on a static host's free plan [S11][S12][S13][S14]. A domain name is extra (estimate, no source: about $1 a month).
4. **Moving up to Medium.** Components, strings, constants and CSS stay. The todo service keeps its interface and swaps `localStorage` for API calls. New: the API, database, migrations, a one-time move of each device's list, and a PRD change to REQ-6 AC3 and AC4. About 6 to 16 AI hours.

### Medium: front end and back end

1. **Stack, parts and hosting.** Two deployables. The front end is Simple's app, unchanged. The back end is a separate Node.js [S18] and TypeScript API (Fastify) with one PostgreSQL database, changed only through migrations. REQ-6 AC3 forbids sending the list to a server, so today the API offers only a health check, the database holds no list data, and the list stays in `localStorage`. The API reads its settings from the environment. Any host that runs Node.js works.
2. **What it handles.** For owners, the same as Simple. The smallest paid API instance (0.5 CPU, 512 MB [S15]) would serve a few hundred owners at once when sync arrives (estimate, no source). Two teams can deploy separately. Outgrown when a third team needs to deploy on its own.
3. **Build and run.** About 13 stories (Simple's 10, plus the API baseline, migrations and contract tests): 6.5 to 26 AI hours. About $13 a month on the example host: $7 for the API, $6 for the database, static front end free [S15][S16].
4. **Moving up to Complex.** The front end stays. The API becomes the list service and keeps its database. New: a gateway, its routing tests, monitoring, and a separate build and deploy pipeline for each service. About 4 stories: 2 to 8 AI hours.

**What this tier buys today:** nothing an owner can see. It pays for a server that waits for sync or accounts, both out of scope.

### Complex: built for scale and several teams

1. **Stack, parts and hosting.** The front end is Simple's app. The product has one area, the list, so there is one service to split out. Behind the front end, in Node.js and TypeScript:
   - **Gateway:** the one public address; routes each call to a service. Owns no data. It lets a service be added or moved without changing the front end.
   - **List service:** owns to-dos and their order, in its own PostgreSQL database changed only through migrations. It is the product's only area.
   - **Monitoring** across the gateway and the list service, so a fault can be traced to the part that caused it.

   There is no queue and no cache: no requirement gives either a job. REQ-6 AC3 keeps the list on the device, so today the list service offers only a health check, its database holds no list data, and both server parts run idle.
2. **What it handles.** For owners, the same as Simple: tens of thousands at once, and about 20,000 to-dos per device, because the list stays on the device (both estimates). When the list service has work, it serves tens of thousands of owners at once by adding copies (estimate, no source), and its database grows by the GB ($0.30 per GB a month [S15]). Three teams, each deploying alone: the front end, the list service, and the gateway with monitoring. It is outgrown only by needs beyond this product.
3. **Build and run.** About 17 stories (Simple's 10, plus the list service baseline, migrations, contract tests, the gateway, its routing tests, monitoring, and a separate build and deploy pipeline for each service): 8.5 to 34 AI hours. About $45 a month on the example host at the smallest sizes: the gateway and the list service at $7 each, the database at $6, and a $25 Pro workspace, which that host needs for more than one team seat and for adding copies [S15]. Monitoring is extra (estimate, no source: $0 to $30).
4. **Moving up.** This is the top tier.

## Recommendation

**Simple.** The PRD keeps the list on the device and sends nothing to a server, so a server in Medium or Complex would have no work to do. Simple meets every requirement with the fewest parts and costs nothing to run.

**Move up to Medium when** the founder brings into scope the first requirement that needs list data to leave the device: syncing between devices, accounts, sharing, or a server backup. Each is in the PRD's "Out of scope" today. The second trigger is a second team that needs to deploy on its own.

## Three picks for Simple

The founder accepted all three on 2026-12-13: "Simple, your recommended stack (TypeScript), and no host yet. Your recommendations on the fonts and the Safari risk are fine."

### The stack

- **Pick:** TypeScript and Vite (its official `vanilla-ts` starter [S1]), plain CSS, no UI framework, with the list in `localStorage`. Tests: Vitest for the todo service and rules [S10]; Playwright for the journeys in a real browser [S8][S19], with `@axe-core/playwright` for automated accessibility checks [S9]. ESLint for lint, and the TypeScript compiler for the type check, because Vite itself does not check types [S2].
- **Why:** one screen with five actions needs nothing beyond what browsers already provide, so there is no UI library to download, update or audit. `localStorage` gives two-tab updates and a clear error when saving fails without extra code (REQ-6 AC5, REQ-7 AC1) [S4][S5]. Vite gives a local server for tests and a static build any host can serve [S3].
- **Monthly cost:** $0. Every tool is open source.

### Where it runs

- **Pick:** no host, as the founder said. The app is built to a folder of static files, tested on a local preview server [S3], and comes with written deploy steps. `./release` does not deploy.
- **Why:** the founder's words: "Just build the app and I'll handle deployment later."
- **Monthly cost:** none now.
- **When the founder does choose, any static host with HTTPS works.** Examples, all $0 a month for this app:
  1. *Cloudflare Pages, free plan:* static requests free and unlimited, 500 builds a month, preview deployments [S11][S12].
  2. *GitHub Pages:* 100 GB a month soft limit and 1 GB site size; not allowed for running an online business or SaaS [S13].
  3. *Netlify, free plan:* 300 credits a month, bandwidth at 20 credits per GB, unlimited deploy previews [S14].

### Outside services

- **Pick:** none. The PRD has no email, file storage or payments.
- **Fonts:** the approved mockup loads its two fonts, Outfit and Work Sans, from Google's font servers. The app instead serves both from its own files. Both are free to self-host under the SIL Open Font License 1.1 [S17].
- **Why:** loading fonts from Google sends each visitor's address to a third party, which sits badly with the Data privacy must-have ("no analytics, tracking or advertising is included").
- **Monthly cost:** $0.

## Founder-only settings

- **To build and test:** none. Simple has no server, no secret and no sender address.
- **To go live, later:** the host, and the web address (domain) the app will live at.
- The app's name stays "To-do" until the founder names it (PRD assumption).

## Engineering: Simple

One single-page app, built to static files. All of it runs in the owner's browser. The code rules a reviewer checks are in `rules/typescript-vite.md`; they say the same as this section.

### Architecture diagram

```mermaid
flowchart LR
  subgraph host["Any static host with HTTPS (not chosen yet)"]
    files["dist: index.html, JavaScript, CSS, font files"]
  end
  subgraph device["The owner's device: one browser"]
    subgraph tab1["Tab: the app"]
      components["components: the screen"]
      service["todo service"]
    end
    store[("localStorage: the list")]
    tab2["Second tab: the same app"]
  end
  tab1 -- "page load: GET the static files over HTTPS" --> files
  components -- "add, tick, untick, edit, delete, undo" --> service
  service -- "the list, save-failed and read-failed flags" --> components
  service -- "read and write the list as JSON" --> store
  tab2 -- "read and write the list as JSON" --> store
  store -- "storage event: another tab saved" --> service
```

There is no server code, no database server and no outside service. After the page loads, nothing leaves the device (REQ-6 AC3).

### Code structure

The layout is the Vite `vanilla-ts` starter's [S20]: `index.html` at the root as the entry point [S1], code under `src/`, start-up in `src/main.ts`. Inside `src/` the folders are by layer, as the founder's convention 6 asks.

```
index.html              the one page: the title "To-do", the #app element, loads src/main.ts
package.json            scripts and tools; package-lock.json pins every version
tsconfig.json           the starter's compiler options; it covers src/ and tests/
vite.config.ts          Vitest settings: the unit test folder and the jsdom environment
eslint.config.mjs       the lint rules listed in rules/typescript-vite.md
playwright.config.ts    browsers, the two screen sizes, the preview server
public/                 files served unchanged: the favicon
src/
  main.ts               start-up only: imports fonts and CSS, creates the todo service, mounts the app
  components/           one file per piece of the screen: draws what the service hands it, calls service actions
  services/             todo-service.ts and todo-rules.ts (below); sample-data.ts, loaded on the dev server only
  constants/            strings.ts (all text the owner sees or hears) and constants.ts (limits, storage key, timings)
  styles/               plain CSS: tokens.css, base.css, one file per component
tests/
  unit/                 Vitest tests of services/, named <source-file>.test.ts
  e2e/                  Playwright journeys in a real browser, with axe scans, named <journey>.spec.ts
checks/                 test, lint, types: the scripts CI runs
```

**Where a new file goes.** A piece of screen: `src/components/`, with its CSS in `src/styles/` under the same name. A rule about to-dos or the list: `src/services/`. A word the owner sees or hears: `strings.ts`. A number, key or timing the TypeScript in `src/` uses: `constants.ts`. CSS sizes stay in the CSS, test values in the tests, and tool settings (screen sizes, test folders) in the root config files.

**Where business rules live.** In `src/services/`, in two files:

- `todo-service.ts` holds the list in memory, offers the actions (`add`, `toggle`, `edit`, `remove`, `undo`, `subscribe`), saves after each one, and is the only file that touches `localStorage` and the `storage` event (convention 5).
- `todo-rules.ts` holds pure functions with no browser calls: trim and check text (1 to 200 characters), shorten a to-do for the delete notice (its first 40 characters, and whether it was cut), and turn saved JSON into a list or "unreadable". It holds no wording: the notice component adds the "…" and the "Deleted" words from `strings.ts` (convention 3). It is separate so the service stays under 150 lines (convention 7).

Components and `main.ts` are the entry points and stay thin: they read input, call one action and draw the result. They hold only screen state (which to-do is being edited, what is typed in a field).

**Saved data.** One `localStorage` key, `todo-list-v1`, holding a JSON array of `{ "text": string, "done": boolean }` in list order. That is exactly what the Data privacy must-have allows to be stored, and nothing more.

**The path of one request: adding a to-do.**

1. `index.html` loads `src/main.ts`, which creates the todo service and mounts the app component (`components/app.ts`) in `#app`, handing it the service.
2. At start-up the service reads `todo-list-v1` and passes the text to `todo-rules.ts`. A good value becomes the list. A bad one sets `readFailed` and leaves the saved value alone until the owner's next change (REQ-7 AC3).
3. The owner submits the form in `components/add-form.ts`. Its handler calls `service.add(text)` and checks nothing itself.
4. `service.add` asks `todo-rules.ts` to clean the text. If it is empty the action returns `{ ok: false, reason: 'empty' }`, and the component shows the matching line from `strings.ts` (REQ-2 AC4).
5. Otherwise the service adds the to-do to the end of its list and writes the whole list to `localStorage`. If the write throws, it logs the error, sets `saveFailed` and keeps the list in memory (REQ-7 AC1, AC2).
6. The service calls each subscriber with the new state. `components/app.ts` redraws the list and announces the change (REQ-9 AC4).
7. In a second tab, the browser fires a `storage` event [S5]. That tab's service reads the list again and calls its subscribers (REQ-6 AC5).

**Departure from the starter.** The starter pins TypeScript 7, which typescript-eslint does not support yet (it supports versions below 6.1 [S28]). The project pins TypeScript 6.0 so that one compiler serves both the lint and the type check.

### Production practices

- **Configuration and secrets:** none. The app reads no setting and holds no secret, so there is nothing for production to refuse to start without. The founder-only values (host and web address) are needed only to go live. A sub-path address is passed at build time with Vite's `--base` [S3]. The kit's secret scan (gitleaks in `pod.yml`) still runs on every pull request.
- **Errors:** service actions return `{ ok: false, reason }` for bad input and never throw. A failed read or write is caught in `src/services/`, turned into the `readFailed` or `saveFailed` flag, and shown as the PRD's plain message (REQ-7 AC4).
- **Logging:** `console.error` in `todo-service.ts`, once per caught storage error, so QA can see the cause on a device. ESLint's `no-console` forbids every other `console` call [S29].
- **Monitoring:** none. An error-reporting service would send data off the device, which REQ-6 AC3 and the Data privacy must-have rule out.
- **Data, migrations:** there is no database schema. If the saved shape ever changes, the new shape gets a new key (`todo-list-v2`); the service reads the old key once and leaves it in place, so a rollback still finds its list.
- **Data, backup and restore:** none. Server backup, import and export are out of scope in the PRD.
- **Security, sign-in and access checks:** none; the PRD has no accounts. The browser keeps each web address's `localStorage` to itself [S4].
- **Security, input checks:** to-do text is trimmed and limited in `todo-rules.ts`. It reaches the page only through `textContent`, never `innerHTML`, so saved text can never run as code [S30]. Saved JSON is shape-checked before use (REQ-7 AC3).
- **Security, nothing leaves the device:** ESLint forbids `fetch`, `XMLHttpRequest`, `WebSocket`, `EventSource`, `sendBeacon`, cookies, `sessionStorage` and `indexedDB` in `src/` (REQ-6 AC3) [S29]. Fonts come from the `@fontsource-variable/outfit` and `@fontsource-variable/work-sans` packages and ship in `dist` [S33].
- **Security, dependency updates:** `package-lock.json` is committed and installs use `npm ci` [S25]. Dependabot opens weekly update pull requests for npm, set in `.github/dependabot.yml` [S31].
- **Tests:** unit tests in `tests/unit/` with Vitest [S10], in its jsdom environment so `localStorage` and the `storage` event exist [S22], set in `vite.config.ts` [S23]. End-to-end tests in `tests/e2e/` with Playwright against the built app on Vite's preview server [S3][S19], at 390 and 1280 pixels wide [S24], each screen scanned with axe for WCAG 2.2 AA [S9][S26]. CI runs `checks/test`, `checks/lint` and `checks/types` on every pull request. Firefox, Safari, Edge, VoiceOver and NVDA are checked by hand before release (see Assumptions).
- **Deploy:** build only. `npm ci && npm run build` writes `dist`; the README says to upload that folder to any static host with HTTPS [S3]. `./release` merges and tags, and does not deploy (`release.deploy=no`).
- **Rollback:** build the previous `release-<date>-<n>` tag and upload its `dist`. There is no server data to roll back.

## Baseline for Story 0

This is a web app with no back end, so the web list applies and the back-end list (API contracts, migrations, health check) does not. Story 0 sets up:

- **The repository** from the Vite `vanilla-ts` starter [S20], with its counter example removed, the folders in Code structure, and TypeScript pinned to 6.0 [S28]. Node.js 22.12 or newer [S1]; GitHub's runner already has Node.js 22 [S32], so the check scripts need no Node setup step.
- **Tools, all as dev dependencies:** `vite`, `typescript`, `vitest`, `jsdom`, `@playwright/test`, `@axe-core/playwright`, `eslint`, `@eslint/js`, `typescript-eslint` [S27]. The two font packages are the only runtime dependencies.
- **`checks/test`: the full regression command for batch QA is `bash checks/test`.** It installs dependencies (`npm ci`), runs the unit tests (`npx vitest run`), installs Playwright's browsers (`npx playwright install --with-deps` [S25], with no browser named, which installs Chromium, Firefox and WebKit [S8], so an `E2E_BROWSERS` run finds the browser it asks for) and runs the end-to-end tests (`npx playwright test`), which build the app and serve it on the preview server first. It runs the full suite, except that when `docs/spec.md` says `Full tests on: this computer` and `GITHUB_ACTIONS` is `true`, it skips the slow tests (end-to-end) and prints "Slow tests skipped on GitHub; they run on this computer before each merge." It reads that line each time it runs, so the founder can change it later. Only the founder changes that line.
- **`checks/lint`:** `npx eslint . --max-warnings 0`, then the two shell checks in `rules/typescript-vite.md` (kebab-case names, no file over 150 lines).
- **`checks/types`:** `npx tsc --noEmit` [S2], covering `src/` and `tests/`: `tsconfig.json` has `"include": ["src", "tests"]`. The root config files (`vite.config.ts`, `playwright.config.ts`, `eslint.config.mjs`) are left out. They run in Node.js, and the starter's compiler options load no Node.js types [S20], so `process.env.E2E_BROWSERS` would fail the check. ESLint still checks them, and Vite, Vitest and Playwright fail the test run if one is wrong.
- **One engine setting, shared by local QA and CI:** the browser list in `playwright.config.ts`, default `chromium`. The environment variable `E2E_BROWSERS` overrides it for one run. It takes any of `chromium`, `firefox` and `webkit`, separated by commas. No other file or script names a browser. Each browser runs at two sizes, 390 and 1280 pixels wide [S24]. The README documents the setting. The default widens only at the founder's direction.
- **Deploy preview per pull request:** not yet. It needs a host, and none is chosen. Until then QA runs `npm run build && npm run preview` [S3]. When the founder picks a host, its built-in previews are turned on in the deploy pull request after the batch.
- **A worked example for builders to copy,** through every layer: the page shows the title "To-do" and the empty-list text (REQ-1 AC1, AC4), drawn by a component from the state the todo service read from `localStorage`, with the text in `strings.ts`, the storage key in `constants.ts`, one unit test, and one end-to-end test with an axe scan.
- **Sample data, local only:** `npm run sample` starts the dev server and opens `/?sample`. `main.ts` then loads `src/services/sample-data.ts`, which adds a fixed set of to-dos through the todo service. The load sits inside `if (import.meta.env.DEV)`, which Vite removes from production builds [S21]. There are no sent messages to read.
- **Dependency updates:** `.github/dependabot.yml` for npm, weekly [S31].
- **README:** what the app is, running it from a fresh clone, the three checks, the `E2E_BROWSERS` setting, the deploy steps (build, upload `dist`, HTTPS, go live at the final address, `--base` for a sub-path) and the rollback steps.

## Assumptions

- "Use your recommendation" covers the build and test tools as well as the language.
- The example name `todo-list.js` shows the naming style, not a choice of JavaScript over TypeScript; files would be named like `todo-list.ts`.
- "One folder for strings and constants" means one folder holding two files, one for strings and one for constants. It is named `src/constants/`.
- The three named folders hold the code layers; the CSS files (`src/styles/`), the tests (`tests/`) and the entry files (`index.html` and `src/main.ts`) sit beside them.
- TypeScript is pinned to 6.0, not the starter's 7, until typescript-eslint supports 7 [S28]. Moving up later is a one-line version change.
- The saved value holds only each to-do's text and done state, in order. No id, date or version number is saved, because the Data privacy must-have lists what may be stored.
- The Undo notice's to-do is kept in memory only, since REQ-5 AC3 ends the notice on reload.
- Logging a storage error to the browser's own console counts as staying on the device.
- The PRD gives test widths only (390 and 1280). The heights used are 844 and 800 pixels.
- Sample data loads only on the local dev server, and is left out of every production build.
- Weekly Dependabot pull requests are wanted. They need the repository on GitHub, which Story 0 already requires.
- The 150-line limit covers every hand-written code, CSS and test file, and not generated files such as the package lock file.
- Words spoken only by a screen reader count as text the user sees and live in the strings file too.
- Two pieces of text sit outside the strings file. The page title is in `index.html`, because the browser needs it before any code runs. The sample to-dos' text is in `sample-data.ts`, because it is test data that no owner sees in the live app.
- "One constants file" covers the TypeScript in `src/`. CSS sizes and colours stay in the CSS files, expected values in the tests, and tool settings such as screen sizes in the root config files.
- The founder's conventions set file names only. Names inside the code (functions, constants, string keys) are left to the builder.
- The type check covers `src/` and `tests/`, not the three root config files. ESLint and the tools that load them check those.
- CI installs all three Playwright browsers, not only Chromium, so the `E2E_BROWSERS` setting works without a second install. That adds about a minute to a run (estimate, no source).
- "Current" browsers means versions released from about mid-2023 onward. That is the default build target of Vite 8, fixed for the whole major version [S1].
- Safari deletes a site's saved data after seven days of Safari use without a visit to that site [S4][S6]. An owner who stays away that long can lose their list in Safari on iPhone and Mac. Only saving on a server, which is out of scope, removes this risk; it is assumed accepted because REQ-6 AC2 names no time span.
- The app does not ask the browser for "persistent storage", because Firefox would show a permission prompt the PRD does not describe [S4][S7].
- Automated browser tests run in Chromium by default. Playwright's WebKit is not Apple's Safari [S8], and automated checks find only some accessibility problems [S9], so the other listed browsers, VoiceOver and NVDA are checked by hand before release.
- A preview page for each pull request waits until a host is chosen; until then QA runs the built app on a local preview server.
- The list is tied to the web address. If the address changes after going live, every owner starts with an empty list, so the app should go live at its final address.
- HTTPS is supplied by whichever host the founder chooses.
- Working offline is not promised (PRD), so the app has no service worker.

## Sources

Accessed 2026-12-13 unless a date is given.

- [S1] "Getting Started", Vite docs v8.4.2. https://vite.dev/guide/
- [S2] "Features", Vite docs v8.4.2. https://vite.dev/guide/features
- [S3] "Deploying a Static Site", Vite docs v8.4.2. https://vite.dev/guide/static-deploy
- [S4] "Storage quotas and eviction criteria", MDN. Updated 2026-01-05. https://developer.mozilla.org/en-US/docs/Web/API/Storage_API/Storage_quotas_and_eviction_criteria
- [S5] "Window: storage event", MDN. Updated 2026-10-26. https://developer.mozilla.org/en-US/docs/Web/API/Window/storage_event
- [S6] "Full Third-Party Cookie Blocking and More", WebKit blog. Published 2020-03-24. https://webkit.org/blog/10218/full-third-party-cookie-blocking-and-more/
- [S7] "Updates to Storage Policy", WebKit blog. Published 2023-08-10. https://webkit.org/blog/14403/updates-to-storage-policy/
- [S8] "Browsers", Playwright docs. https://playwright.dev/docs/browsers
- [S9] "Accessibility testing", Playwright docs. https://playwright.dev/docs/accessibility-testing
- [S10] "Getting Started", Vitest docs v5.1.2. https://vitest.dev/guide/
- [S11] "Limits", Cloudflare Pages docs. Updated 2026-11-28. https://developers.cloudflare.com/pages/platform/limits/
- [S12] "Pricing", Cloudflare Pages Functions docs. Updated 2026-12-03. https://developers.cloudflare.com/pages/functions/pricing/
- [S13] "GitHub Pages limits", GitHub Docs. https://docs.github.com/en/pages/getting-started-with-github-pages/github-pages-limits
- [S14] "Pricing", Netlify. https://www.netlify.com/pricing/
- [S15] "Pricing", Render. https://render.com/pricing
- [S16] "Static Sites", Render docs. https://render.com/docs/static-sites
- [S17] "Work Sans" and "Outfit", Fontsource. https://fontsource.org/fonts/work-sans and https://fontsource.org/fonts/outfit
- [S18] "Node.js Releases", Node.js. https://nodejs.org/en/about/previous-releases
- [S19] "Web server", Playwright docs. https://playwright.dev/docs/test-webserver
- [S20] "template-vanilla-ts", create-vite starter in the Vite repository (Vite ^8.4.1, TypeScript ~7.0.2). https://github.com/vitejs/vite/tree/main/packages/create-vite/template-vanilla-ts
- [S21] "Env Variables and Modes", Vite docs v8.4.2. https://vite.dev/guide/env-and-mode
- [S22] "Test Environment", Vitest docs v5.1.2. https://vitest.dev/guide/environment
- [S23] "Configuring Vitest", Vitest docs v5.1.2. https://vitest.dev/config/
- [S24] "Projects", Playwright docs. https://playwright.dev/docs/test-projects
- [S25] "Setting up CI", Playwright docs. https://playwright.dev/docs/ci-intro
- [S26] "Axe-core Tags", axe-core API documentation. https://github.com/dequelabs/axe-core/blob/develop/doc/API.md
- [S27] "Getting Started", typescript-eslint docs v8.75.0. https://typescript-eslint.io/getting-started/
- [S28] "Dependency Versions", typescript-eslint docs v8.75.0. https://typescript-eslint.io/users/dependency-versions
- [S29] Rules reference, ESLint docs v10.17.0: `no-restricted-globals`, `no-restricted-properties`, `no-restricted-imports`, `no-restricted-syntax`, `no-magic-numbers`, `no-console`. https://eslint.org/docs/latest/rules/
- [S30] "Element: innerHTML", MDN. Updated 2026-10-12. https://developer.mozilla.org/en-US/docs/Web/API/Element/innerHTML
- [S31] "Configuring Dependabot version updates", GitHub Docs. https://docs.github.com/en/code-security/dependabot/dependabot-version-updates/configuring-dependabot-version-updates
- [S32] "Ubuntu 24.04" runner image readme, image 20261129.29.1, actions/runner-images. https://github.com/actions/runner-images/blob/main/images/ubuntu/Ubuntu2404-Readme.md
- [S33] "Install", Fontsource docs. https://fontsource.org/docs/getting-started/install
- [S34] "Configuration Files", ESLint docs v10.17.0. https://eslint.org/docs/latest/use/configure/configuration-files
- [S35] "no-magic-numbers", typescript-eslint docs v8.75.0. https://typescript-eslint.io/rules/no-magic-numbers/
