Chosen tier: Separate frontend and backend, as specified by the founder
Chosen stack: React with Next.js frontend, FastAPI backend service, PostgreSQL database
Chosen host: Deferred. Build only, with deployment handled by the founder.

# Quick Poll architecture

## Founder's words

- “i do not have one” when asked whether they have a hosting provider.
- “no” when asked whether they want a hosting recommendation based on their monthly budget.
- “yes thank you” when asked whether we should build Quick Poll and leave deployment to them.
- “i would like nextJS and a database.  Can that work?”
- “no make it a react front-end with nextJS and fastAPI for the back-end service with postgres”
- “hmm why nothave it in app/services/polls.py and use that in routers.py”
- “ok go with layered architecture”

The poll router at `backend/app/routers/polls.py` calls the poll service at `backend/app/services/polls.py`.

## Original recommendation

The original **Simple** proposal met the live-count requirement with one web app and one database. Its trigger for moving to Medium was a repeatable peak-load test missing the five-second deadline because tally requests were waiting for an available web process. The founder subsequently chose separate Next.js and FastAPI services. The engineering section below governs implementation.

## What every tier delivers

A creator publishes a question with two to five options and gets a share link. A visitor can watch or vote once per browser profile. The Swiss Workspace interface supports keyboard use and the PRD's phone and desktop layouts across creation, voting and management. Every tier covers REQ-1 through REQ-6.

- **Public and private data.** The share URL reveals the question, choices and aggregate counts. A retained anonymous marker identifies the browser's own choice. Separate proof, saved by the creating browser and checked on every management action, authorizes edits and deletion. When storage is blocked, the visitor can watch or publish with the PRD warning.
- **One vote across tabs.** For each poll, every tab reads the same key in the site's IndexedDB store. In one read/write transaction, the tab retrieves the marker or, if absent, saves a cryptographically random one. Concurrent first visits serialize on that store. The tab waits for commit and reads the marker back before looking up its recorded choice. Enable submission only after the lookup confirms the browser has no vote. If retention fails, it keeps the tally visible and shows “Allow this browser to save site data to vote.” Each vote request requires the retained marker. PostgreSQL enforces uniqueness on the poll and marker together. [IndexedDB transactions and Django constraints](#sources)
- **Edits and votes.** Both operations lock the poll row in a transaction. A vote retry returns the marker's recorded choice first. For a new vote, verify under the lock that the submitted option ID still belongs to the poll and identifies the choice shown. Edits preserve IDs for unchanged choices, including reordered ones. Renamed or replacement choices get fresh IDs, and removed IDs are retired. If an edit committed first and retired the selected ID, return the current ballot with “That option changed. Choose again.” and record no vote. If a vote committed first, reject the edit and retain the creator's draft.
- **Publish and delete retries.** A publish retry reuses its original submission key. Deleting removes poll content and votes and lets the creator resolve an unanswered delete on retry.
- **Live counts.** Each open page requests a fresh snapshot every two seconds. One query returns the question and each current option with a count of its committed vote rows, including zero for an option with no votes. The browser sums those counts for the total. The refresh also picks up edits and deletion. A stalled request preserves input or the last counts and shows the corresponding ten-second PRD message. [Django aggregation](#sources)
- **Build-only handoff.** Supply environment-based settings, PostgreSQL setup and migrations, a database-aware health check, and written HTTPS deployment, backup and restore steps. Include a walkthrough for the founder to verify all three journeys on the eventual public URL, including cross-browser update time, concurrent votes, a failed submission with retained input and a deleted link. [Django deployment checklist](#sources)

## Simple

One stateless Django app serves the page and handles form submissions and tally reads. PostgreSQL holds the durable server data. In the priced example, both processes run on one Linux VM. PostgreSQL uses the VM's included disk, which the daily VM backup covers. A restart or update can briefly interrupt service. [Backup coverage](#sources)

**Planning case** — 50 concurrent viewers, up to 1 GiB of poll and vote data, one team of 1–2 maintainers. **Build estimate** — 24–36 AI hours. **Illustrative monthly cost** — about $16 for a $12 VM with a $3.60 daily backup. [Compute and backup rates](#sources)

When web requests queue long enough to miss the live-count deadline, allow 6–10 AI hours to move PostgreSQL to its own machine, place two copies of the app behind a load balancer and repeat the timing and concurrency checks. The schema, browser markers and share URLs carry over.

## Medium

Two copies of the same Django app share one PostgreSQL server. An HTTPS load balancer distributes viewer traffic and can route around an app instance during an update. The separate database gives both copies the same answer to a vote retry.

**Planning case** — 250 concurrent viewers (125 tally reads per second), 10 GiB of data, one team of 2–4. **Build estimate** — 30–46 AI hours. **Illustrative monthly cost** — about $67 for two $12 app VMs, a $24 database VM, $7.20 for its daily backup and a $12 load balancer. [Compute, backup and balancing rates](#sources)

Move up when two teams need to release the public tally and the voting flow independently, or viewer bursts repeatedly exhaust the web processes needed for submissions. Allow 12–20 AI hours to separate the tally endpoint, route its traffic and test old and new versions together. Keep the client contract, links and database.

## Complex

Two Django deployments scale independently behind one HTTPS entry point. The poll app owns pages, anonymous browser access and all writes. The tally service owns the public snapshot endpoint and reads only the public poll fields, options and counts through a restricted database view. Both use the same PostgreSQL primary so a committed edit, vote or deletion is visible on the next read.

**Planning case** — 1,000 concurrent viewers (500 tally reads per second), 40 GiB of data, two teams of 2–3. **Build estimate** — 42–66 AI hours. **Illustrative monthly cost** — about $146 for two $12 poll app VMs, two $24 tally VMs, a $48 database VM, $14.40 for its daily backup and a $12 load balancer. [Compute, backup and balancing rates](#sources)

This tier is outgrown when database reads exhaust the primary's capacity and votes or refreshes miss their deadlines even with spare web capacity. Budget a further 16–32 AI hours to trial a read replica for public tallies, verify freshness under load and route reads to the primary if the replica falls behind. Keep writes, personal confirmations and the existing links on their current paths. [PostgreSQL replication](#sources)

## Options considered before the founder’s choice

| Decision | Recommended for Simple | Alternatives |
| --- | --- | --- |
| Stack | Django 5.2 LTS, server-rendered HTML, plain browser JavaScript and PostgreSQL. Forms and transactions cover the critical paths, and only the tally needs frequent refreshes. Software licence fees are $0/month. [Django and PostgreSQL](#sources) | Rails with PostgreSQL if the maintainer prefers Ruby. |
| Host | Build only. The handoff has $0/month in hosting commitments. The founder chooses where and when to run it. | At deployment, one Linux VM can run both processes (Simple estimate above), or a container host can run the app against a separate PostgreSQL endpoint. |
| Outside services | $0/month in required external app services. The shareable URL and anonymous browser access cover distribution and voting. Database storage and backup are included in the tier estimates. | A managed PostgreSQL service can take over database operations. An entry plan starts around $15/month plus applicable storage and app hosting. [Managed database pricing](#sources) |

## Planning assumptions

- Launch traffic, stored data and team size are unspecified. Each tier gives a planning case to validate with a load test.
- The concurrent-viewer estimates assume one visible poll page per viewer, short peaks and a single hosting region.
- AI hours cover building, integration tests and handoff documentation. Upgrade hours assume the same URL and PostgreSQL schema can carry forward.
- Monthly estimates are in USD for continuously provisioned machines with daily database backups and traffic within bundled allowances. Domain registration, tax and operator time are additional.
- The founder performs deployment and the production journey checks after handoff. The production URL and credentials can wait until then.
- Product behavior follows the assumptions in the PRD, including the supported browsers, English copy and site-data lifetime.
- The chosen build targets the first planning case of 50 visible poll pages, 1 GiB of data and one team of 1–2 maintainers.
- The founder can route two services under one HTTPS origin and provide durable PostgreSQL storage and a separate backup destination.
- The initial backup schedule is daily plus a dump before migrations. The founder sets retention and recovery targets when selecting the host.

## Engineering: Separate frontend and backend

### Architecture diagram

A single public origin keeps share links, browser storage and API requests under the same HTTPS address. The founder chooses where the two services and database run. At the assumed launch peak, 50 visible pages refreshing every two seconds produce about 25 snapshot requests per second. Validate the five-second deadline at that load before sizing production.

```mermaid
flowchart LR
  subgraph device["Browser profile"]
    ui["React page"]
    store[("IndexedDB")]
    ui <-->|"per-poll voting marker and creator proof"| store
  end
  subgraph host["Founder-operated deployment · host deferred"]
    entry["HTTPS entry point"]
    web["Next.js · Node.js"]
    api["FastAPI · Uvicorn"]
    db[("PostgreSQL")]
    entry <-->|"page and asset requests / HTML, JS, CSS"| web
    entry <-->|"/api requests / JSON and status"| api
    api <-->|"parameterized SQL / committed rows"| db
  end
  backup[("Protected off-host backup storage")]
  recovery[("Isolated PostgreSQL restore target during recovery")]
  db -->|"pg_dump · custom-format archive"| backup
  backup -->|"pg_restore · load archive into empty database"| recovery
  db -->|"reconcile committed rows and deletions by primary key after writes drain"| recovery
  ui <-->|"HTTPS page loads, JSON and private request headers"| entry
```

### Code structure

```text
frontend/                       Next.js package, TypeScript and lint configuration
  app/                          root layout, styles and creation page
    p/[pollId]/                 share-link page, ballot, tally and creator controls
    _components/                shared poll form, field errors and share confirmation
    version/                    running frontend revision
  lib/                          typed API calls, IndexedDB access and refresh timing
  e2e/                          Playwright journeys in isolated browser contexts
backend/                        Python project and Alembic configuration
  app/                          main.py, settings.py, db.py, models.py and schemas.py
    routers/                    polls.py for poll HTTP requests and responses, health.py for readiness and revision
    services/                   polls.py for poll reads, business rules and mutation transactions
  migrations/                   Alembic environment bound to application metadata
    versions/                   reviewed schema revisions
  tests/                        pytest validation, HTTP contract and PostgreSQL concurrency tests
checks/                         repository entry points for tests, lint and types
ops/                            backup, deployed revision and live check commands
docs/                           product documents and deployment runbook
```

**Poll routes and services.** Each poll route in `backend/app/routers/polls.py` parses the path, headers and Pydantic input, then calls the corresponding function in `backend/app/services/polls.py`. The request dependency in `backend/app/db.py` opens, yields and closes one SQLAlchemy session. The router passes that session to the service. The service runs poll queries and owns one transaction per publish, vote, edit or delete, including the associated locks and receipts. The router maps service results and errors to the response models, status codes and headers in the API contract. [FastAPI dependencies and SQLAlchemy transactions](#chosen-stack-sources)

**Follow a vote.** The ballot in `app/p/[pollId]/` reads its committed marker from IndexedDB and posts the option ID with the marker in a private header. The HTTPS entry point forwards the request to the poll router, which passes the session, poll ID, option ID and marker to the vote service function. Inside `with session.begin()`, the function locks the poll row and checks for the marker’s recorded choice. A replay returns that choice. For a new vote, the function checks the option still belongs to the poll and inserts the vote if eligible. Once the transaction commits, the router returns the confirmed choice. React switches to the read-only ballot and refreshes the tally. A retired option yields the changed-choice conflict below. [Vote contract and transaction sources](#chosen-stack-sources)

| API contract | Behavior |
| --- | --- |
| `POST /api/polls` | Generate a random share ID, separate publish key and optional creator proof in the browser. Persist and read back the proof under the share ID before sending it. If storage fails, warn before submission and omit the proof. Freeze the key and payload across retries, including in page memory when storage is blocked. Claim the publish key, write its receipt and create the poll and options in one transaction. If the key is already claimed, resolve its receipt. For a live receipt, matching input returns the original link and different input returns 409. A deleted receipt returns 410 Gone for every payload. End that submission on 410 and show the unavailable state. |
| `GET /api/polls/{id}` | One statement left-joins options to votes, counts vote rows per option and orders by position. Read the poll revision in that same statement and return it with the question, option IDs, labels and counts. The browser sums the same rows and formats counts in en-US. Unknown and deleted IDs both return 404. |
| `GET /api/polls/{id}/me` | Check the supplied marker and creator proof independently. Return the caller’s recorded option and authorized management state. Load the public tally independently. On open, keep voting disabled until this lookup succeeds for the retained marker. After a timeout or service error, retry the same lookup on the next two-second refresh tick, with one lookup in flight and a ten-second deadline per attempt. A recorded choice shows the read-only ballot. An empty choice enables voting. Show management controls only on verified proof. Ignore late replies for an expired attempt, a previous view or a choice already confirmed during this view. |
| `POST /api/polls/{id}/votes` | Require the per-poll marker. Concurrent first visits retrieve or create it in one serialized IndexedDB read/write transaction, then read it back after commit. A replay returns the recorded choice even if the request names another option. A new vote for a retired ID yields 409 with current choices. |
| `PUT /api/polls/{id}` | Verify creator proof under the poll lock and check for votes. A first vote closes editing (409). Preserve IDs for unchanged and reordered options. Renamed or replacement choices receive fresh IDs. |
| `DELETE /api/polls/{id}` | After user confirmation, generate one private deletion key for the attempt and its retries. Under the poll lock verify creator proof, erase content and cascade to options and votes. Atomically retain a minimal deletion receipt. A matching retry returns 204 after a lost acknowledgement. Other requests for a missing poll see the ordinary unavailable response. |

**Stored data.** Give `polls` a random primary key, nullable creator-proof digest and integer revision starting at 1. Increment the revision under the poll lock in the same transaction as each ballot change or new vote. A replay or rolled-back mutation leaves the revision intact. Store ordered `options` and enforce uniqueness on `votes(poll_id, marker_digest)`. A composite foreign key connects each vote to an option in that poll. Index the poll/option pair for counts. A publish receipt contains a unique publish-key digest, permanently unique share ID and request digest. In the delete transaction, clear the request digest to mark the publish receipt deleted. Keep only the opaque identifiers and key digests needed to recognize publish and delete retries. The deleted receipt resolves any later publish using its key to 410 without comparing input or creating a poll. Generate private tokens with Web Crypto and at least 128 bits of randomness. Hash before persistence and compare proof digests in constant time. [PostgreSQL constraints and locking](#chosen-stack-sources)

**Live refresh.** Fetch on entry, every two seconds while visible, on return to the tab and after a confirmed mutation. Set `Cache-Control: no-store` on poll API responses. Track the highest applied poll revision for the current view. Apply the first snapshot and each higher revision, preserving a selection if its option ID survives. An equal revision confirms the displayed tally is current. Either success resets the ten-second stale timer and clears the warning. Discard lower revisions regardless of request start or arrival order. Keep overlapping reads eligible on a regular tick. Navigation, explicit load retry and confirmed mutation invalidate earlier in-flight reads. A current 404 ends public polling and invalidates outstanding successes for that view. [PostgreSQL statement snapshots](#chosen-stack-sources)

**Deletion and errors.** A current 404 shows “This poll is unavailable.” on ordinary viewer pages. Once the creator confirms deletion, the delete action owns that screen. Keep its key and state across background 404s, errors and the ten-second timeout. An unanswered delete shows “Couldn't confirm deletion. Try again.” Retrying sends the same key. A matching 204 from the first attempt or retry shows “Poll deleted.” and ends polling for that view. An unanswered initial load offers retry at ten seconds. Each mutation has its own ten-second deadline and retains its draft or choice on failure. Use the field and action copy in REQ-1 through REQ-5.

### Production practices

- **Founder-only settings.** The operator supplies `PUBLIC_ORIGIN` (canonical HTTPS origin), `DATABASE_URL` (private PostgreSQL connection URI) and `BACKUP_DIR` (protected, durable backup mount outside the application host). Packaging supplies `RELEASE_SHA` from the exact revision. The API validates origin, connection settings and SHA at startup with Pydantic Settings. Next.js requires its build’s SHA. The backup command requires its connection and destination. Each process exits on missing or placeholder settings, naming the key and keeping its value private. Pass through real values only to the processes that use them.
- **Errors and monitoring.** Return stable field or conflict codes for expected errors and a generic service error otherwise. Log request ID, route template, status and duration to stdout in the services and ingress. Exclude raw paths, bodies, private headers and database URLs. Probe the creation page and `/api/health`, which runs a bounded database query and verifies schema readiness. Return 503 on a failed API probe. Monitor failed probes, 5xx responses and tally latency.
- **Data and recovery.** Apply reviewed Alembic revisions once before switching traffic. For the initial data size, take a PostgreSQL custom-format dump before migrations and daily. Restore with `pg_restore --exit-on-error` into a separate empty database. Verify counts, constraints and revision before cutover. [Migration and backup sources](#chosen-stack-sources)
- **Security.** Render poll text through React escaping. FastAPI validates the two-to-five distinct options, single-line text and lengths in REQ-1 on both publish and edit. Check for line breaks before trimming. Accept same-origin JSON mutations and verify the proof required for each. Use HTTPS, restricted database credentials and parameterized statements. Keep tokens out of URLs, public response models and logs. Anonymous proofs supply the access controls in REQ-6. Lock JS and Python dependencies and run the regression suite on security updates.
- **Tests.** Put response-schema, validation and transaction tests in `backend/tests/`. Use independent PostgreSQL connections for races. Put keyboard, storage and cross-profile journeys in `frontend/e2e/`. CI runs both suites, lint, types, migrations and secret scanning. [FastAPI testing and Playwright projects](#chosen-stack-sources)
- **Deployment and application rollback.** Build both packages from one approved release revision, run `next start` and Uvicorn, and route `/api/*` to FastAPI and other paths to Next.js. Verify both revisions, health and all three journeys over public HTTPS. Keep migrations compatible through rollout so the preceding builds can run against the current database with all committed writes intact.
- **Database rollback.** If a restore is necessary, pause writes, drain transactions and preserve the stopped database as the source of committed state. Restore the archive in isolation. Reconcile the target against that source by primary key, including polls created after the dump, changed questions, option IDs, order and labels, creator proofs, poll revisions, votes, and publish and delete receipts. Apply deletions and remove the erased content and dependent votes. Compare the resulting application rows with the source, check constraints and schema compatibility, and verify through the API that live links retain their choices and counts and every deleted share ID returns 404. Switch traffic and reopen writes only after verification. If the source cannot establish the final state, keep the restored copy offline for a founder recovery decision.

## Baseline for Story 0

1. Pin supported Node, Python and PostgreSQL versions and lock dependencies. Install the repo hooks. Give fresh-clone setup, environment names, local database setup, sample data, start commands and the runbook link in the README. Provide a worked request through the public entry point to FastAPI’s database-aware health endpoint.
2. Fill in the existing `checks/` scripts for a fresh CI runner. The full local and batch regression command is `bash checks/lint && bash checks/types && bash checks/test`. Require all three checks and the repository’s Gitleaks scan. Build Next.js for production and smoke-test direct routing.
3. In `checks/test`, provision isolated PostgreSQL, run `alembic upgrade head` and `alembic check` from `backend/`, run pytest, then Playwright against both services and the migrated database. Start with healthy and failed readiness checks. As journeys land, cover public/private response boundaries, both edit/vote orderings, concurrent first tabs, lost acknowledgements, cross-browser tally timing and retained input on timeout.
   - Poll every two seconds with 2.5-second responses and verify progress. Deliver revision 8 from the earlier request, then revision 7 from the later request. The ballot and counts stay at 8. An equal-revision refresh clears a stale warning.
   - Reopen a poll after voting and fail the first personal lookup. The tally stays visible and voting stays disabled. A successful retry restores the recorded choice. Repeat with an unvoted marker and verify voting becomes available.
   - Replay a deleted publish key with identical and changed input. Both return 410 and leave the link unavailable.
   - Drop a committed delete’s acknowledgement, deliver a polling 404, and verify the creator can retry to “Poll deleted.” while another viewer sees the unavailable state.
4. Put a single `E2E_BROWSER` setting in the Playwright config, defaulting to Chromium locally and in CI. Document it in the README and widen the CI matrix at the founder’s direction. Exercise 390 px and 1280 px. Run an isolated full-stack instance for every pull request. Once the founder selects a host, connect its built-in per-PR preview with an isolated database. If that needs a workflow, add it in the deploy workflow PR after the batch.
5. Supply the three commands named in `release.config`. `ops/backup` must fail on missing settings or dump errors and publish a restricted, uniquely named archive only after the dump succeeds. `ops/deployed-commit` reads uncached `/version` and `/api/version` at the specified origin and prints the full SHA only on agreement. `ops/live-check` requires both a working creation page and healthy database through the public entry point. Exercise the commands and a backup restore against disposable services.
6. Document HTTPS routing, environment injection, migrations, backup and restore, release-only deployment and rollback for the founder. After deployment, verify JRN-1 through JRN-3 on the public URL in supported desktop and mobile Chrome and Safari browsers. Record the five-second cross-browser update, duplicate prevention, retained input on failure and deleted link before production acceptance.
7. In the first-release runbook, provision the empty production PostgreSQL database and protected off-host backup destination before the first migration-bearing release merge. Supply `DATABASE_URL` and a writable `BACKUP_DIR` to the release runner. Even with `release.deploy=no`, `./release merge` must successfully run `bash ops/backup` against that database before merging. A failed dump leaves the PR open. After the approved merge, the founder applies migrations and deploys. Rehearse the empty-database backup and restore with disposable resources. Once poll operations exist, exercise recovery with a create, edit, vote and delete committed after the dump, including verification of receipts and deleted links before cutover.

## Sources

- W3C, [Indexed Database API 2.0, Transactions](https://www.w3.org/TR/2018/REC-IndexedDB-2-20180130/#transaction-construct), published 2018-01-30. Read/write transactions with overlapping object stores run in sequence.
- Django Software Foundation, [Aggregation](https://docs.djangoproject.com/en/5.2/topics/db/aggregation/), accessed 2026-12-06. Count related records per option in a queryset.
- DigitalOcean, [Backups Limits](https://docs.digitalocean.com/products/backups/details/limits/), verified 2025-11-14. Automated backups cover the Droplet disk. Attached volumes require separate snapshots.
- Django Software Foundation, [Download Django](https://www.djangoproject.com/download/), accessed 2026-12-06. Supported LTS series and open-source licence.
- Django Software Foundation, [Constraints reference](https://docs.djangoproject.com/en/5.2/ref/models/constraints/), accessed 2026-12-06. Database-enforced uniqueness across fields.
- Django Software Foundation, [Deployment checklist](https://docs.djangoproject.com/en/5.2/howto/deployment/checklist/), accessed 2026-12-06. Production settings, secrets, HTTPS and backups.
- PostgreSQL Global Development Group, [High Availability, Load Balancing, and Replication](https://www.postgresql.org/docs/current/high-availability.html), accessed 2026-12-06. Read scaling and the freshness trade-off of asynchronous replicas.
- DigitalOcean, [Droplet Pricing](https://www.digitalocean.com/pricing/droplets), accessed 2026-12-06. Regular Basic VM rates used solely as a common price reference.
- DigitalOcean, [Backups Pricing](https://docs.digitalocean.com/products/backups/details/pricing/), verified 2026-03-09. Daily backup at 30% of the backed-up VM price.
- DigitalOcean, [Load Balancers Pricing](https://docs.digitalocean.com/products/networking/load-balancers/details/pricing/), verified 2026-10-26. One regional HTTP load balancer node at $12/month.
- DigitalOcean, [Managed Databases Pricing](https://www.digitalocean.com/pricing/managed-databases), accessed 2026-12-06. Entry PostgreSQL compute price for the optional managed alternative.

### Chosen stack sources

- PostgreSQL, [Transaction Isolation — Read Committed](https://www.postgresql.org/docs/current/transaction-iso.html#XACT-READ-COMMITTED), accessed 2026-12-06. Under Read Committed, an ordinary SELECT sees the rows committed when the statement begins.
- Python, [PEP 8 — Naming Conventions](https://peps.python.org/pep-0008/#naming-conventions), created 2001-07-05. Module and function names use lowercase with underscores as needed. Class names use CapWords.
- React, [Your First Component](https://react.dev/learn/your-first-component#step-2-define-the-function), accessed 2026-12-06. A component function name starts with a capital letter.
- Next.js, [TypeScript – Route-Aware Type Helpers](https://nextjs.org/docs/app/api-reference/config/typescript#route-aware-type-helpers), updated 2026-12-01. `next typegen` generates App Router types before the standalone CI type check.
- TypeScript, [TSConfig Option – strict](https://www.typescriptlang.org/tsconfig/strict.html), accessed 2026-12-06. `compilerOptions.strict` enables the strict family of checks for the frontend.
- mypy, [The mypy command line – strict](https://mypy.readthedocs.io/en/stable/command_line.html#cmdoption-mypy-strict), accessed 2026-12-06. `--strict` enables the pinned mypy version’s set of strict checks for the API.
- Next.js, [Project structure and organization](https://nextjs.org/docs/app/getting-started/project-structure), updated 2026-07-21. App Router routes, private folders and component colocation.
- Next.js, [ESLint Plugin](https://nextjs.org/docs/app/api-reference/config/eslint), updated 2026-11-06. Flat configuration, React checks and the ESLint CLI.
- FastAPI, [Bigger Applications](https://fastapi.tiangolo.com/tutorial/bigger-applications/), [Response Model](https://fastapi.tiangolo.com/tutorial/response-model/), [Settings and Environment Variables](https://fastapi.tiangolo.com/advanced/settings/) and [Testing](https://fastapi.tiangolo.com/tutorial/testing/), accessed 2026-12-06. Router registration, explicit response filtering, startup settings and pytest with TestClient.
- FastAPI, [Dependencies with yield](https://fastapi.tiangolo.com/tutorial/dependencies/dependencies-with-yield/), accessed 2026-12-06. A request dependency can yield a database session and close it during cleanup.
- SQLAlchemy, [Transactions and Connection Management](https://docs.sqlalchemy.org/en/20/orm/session_transaction.html), accessed 2026-12-06. Session-scoped transactions with commit and rollback.
- PostgreSQL, [Explicit Locking](https://www.postgresql.org/docs/current/explicit-locking.html), [Constraints](https://www.postgresql.org/docs/current/ddl-constraints.html) and [pg_dump](https://www.postgresql.org/docs/current/app-pgdump.html), accessed 2026-12-06. Row locks, composite keys and restorable logical archives.
- Alembic, [Auto Generating Migrations](https://alembic.sqlalchemy.org/en/latest/autogenerate.html), accessed 2026-12-06. Review candidate migrations and check for model/schema drift.
- Astral, [Configuring Ruff](https://docs.astral.sh/ruff/configuration/), accessed 2026-12-06. Configure Python lint rule selection in pyproject.toml.
- Playwright, [Projects](https://playwright.dev/docs/test-projects), accessed 2026-12-06. Configure browser and viewport coverage centrally.
