# Tech spec: Todo

## Tiers

| Tier | Architecture | Stack | Capacity | Build | Monthly cost |
|---|---|---|---|---|---|
| Simple | monolith, layered (one app, folders by job) | not offered with your stack | - | - | - |
| Medium (recommended) | front end + back-end API, layered or feature folders | Next.js, FastAPI, PostgreSQL | about 2,000 concurrent users | 3 to 10 AI hours | $0 to $25 (estimate, no source) |
| Complex | services split by product area, domain-driven (each service owns its data, a bounded context) | Next.js, FastAPI services, PostgreSQL per service | 50,000+ concurrent users, several teams | 20 to 40 AI hours | $150 and up (estimate, no source) |

### Simple
Not offered: your stack is a separate Next.js front end and FastAPI API, which cannot be a single app.

### Medium (recommended)
A Next.js front end and a FastAPI API service, deployed separately, sharing one PostgreSQL database. Runs as two containers and a managed database, or on your own machine. Handles about 2,000 concurrent users; outgrown when a second team needs to deploy on its own. Build: 3 to 10 AI hours (4 stories at 30 minutes to 2 AI hours each, plus setup). Running cost: about $0 to $25 a month (estimate, no source).

### Complex
An accounts service and a tasks service (FastAPI), each owning its PostgreSQL database, behind a gateway, with a queue for reset emails, a Redis cache and monitoring. The Next.js front end calls the gateway. For several teams. Build: 20 to 40 AI hours. Running cost: $150 a month and up (estimate, no source). Moving up from Medium: 16 to 24 AI hours.

Recommendation: Medium. Your words name a separate Next.js front end and FastAPI back end ("a Next.js front end, a FastAPI back end and PostgreSQL"), which Simple's one app cannot hold. Move up when a second team needs to deploy on its own.

### Picks for Medium
- **Stack**: your Next.js front end, FastAPI back end and PostgreSQL.
- **Where it runs**: your choice; you said you will deploy it yourself.
- **Outside services**: an email sender for password resets (any SMTP service). Alternatives: Postmark, Amazon SES.

### Values only you know
- The sender address for password-reset emails.

## Assumptions
- One PostgreSQL database holds accounts and tasks.
- Password reset email goes through an SMTP service you choose.
