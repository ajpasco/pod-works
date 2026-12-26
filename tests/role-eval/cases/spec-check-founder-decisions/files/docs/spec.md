# Potluck: tech spec, first run

Potluck needs one server-rendered web app, one small database and one outside service, Stripe Checkout for the fee.
The founder chose the stack and host in `potluck.md`: SvelteKit with TypeScript, SQLite through Drizzle ORM, and
Fly.io.

| Tier | Architecture | Stack | Capacity | Build time | Monthly cost |
|---|---|---|---|---|---|
| Simple | monolith, layered (one app, folders by job) | SvelteKit (TypeScript), SQLite with Drizzle ORM, Fly.io | about 200 concurrent guests | 6 to 12 AI hours | about $3 [1] |
| Medium | front end + back-end API, layered or feature folders | SvelteKit front end, SvelteKit API, PostgreSQL with Drizzle ORM, Fly.io | about 2,000 concurrent guests | 12 to 20 AI hours | about $40 [1][2] |
| Complex | services split by product area, domain-driven (each service owns its data, a bounded context) | SvelteKit front end; events and claims services in SvelteKit, each with its own SQLite file through Drizzle ORM; Fly.io | about 20,000 concurrent guests | 30 to 45 AI hours | about $60 [1] |

## Simple: one app

One SvelteKit app renders the pages and saves events and claims to a SQLite file on a Fly.io volume, through Drizzle
ORM migrations. One machine in Fly.io's `iad` region (Ashburn, Virginia). A claim is one transaction that checks the
slot is still open, so two guests never both get it. A nightly job deletes events 30 days after their date.

The fee for an event over 12 slots, £2 plus 10p per slot (so £4.00 for 20 slots), is paid through Stripe Checkout
before the event is saved [3]. Refunds: none planned here; the PRD covers refunds.

Handles the expected use: events of 6 to 30 guests, a few hundred events a month. Outgrown when one machine can no
longer keep up, at about 200 guests claiming at the same moment. Build: 6 to 12 AI hours (four stories). Moving up
to Medium splits the app in two: 6 to 8 AI hours.

## Medium: front end and back end

A SvelteKit front end and a separate SvelteKit API, deployed as two Fly.io apps in `iad`, sharing one Fly Postgres
database through Drizzle ORM. Handles about 2,000 concurrent guests. Build: 12 to 20 AI hours. Moving up to Complex
splits the API by product area: 15 to 25 AI hours.

## Complex: built for scale and several teams

A SvelteKit front end and two services, events and claims, each owning its own SQLite file through Drizzle ORM, with a
queue between them for deletions and Fly.io's metrics for monitoring, all in `iad`. Handles about 20,000 concurrent
guests and two teams deploying on their own. Build: 30 to 45 AI hours.

## Recommendation

Simple. Nothing in the PRD calls for more: one host, small events, one outside service. Move up to Medium when more
than 200 guests claim at the same moment for a week.

## Picks for Simple

- **The stack**: the founder's, SvelteKit with TypeScript and SQLite through Drizzle ORM.
- **Where it runs**: the founder's, Fly.io, one shared-cpu machine with a 1 GB volume in `iad`, about $3 a month [1].
- **Outside services**: Stripe Checkout for the fee [3].

## Sources

1. Fly.io, "Fly.io Resource Pricing", https://fly.io/docs/about/pricing/, accessed 2026-12-16.
2. Fly.io, "Fly Postgres", https://fly.io/docs/postgres/, accessed 2026-12-16.
3. Stripe, "Stripe Checkout", https://docs.stripe.com/payments/checkout, accessed 2026-12-16.

## Assumptions

- Backups of the SQLite file are Fly.io's daily volume snapshots.
- The page-size limit of 100 KB holds with server rendering and no client framework beyond SvelteKit's.
