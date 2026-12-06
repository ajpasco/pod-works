# Tech spec: Todo

## Tiers

### Simple (recommended)
One Next.js app for the screens and one FastAPI service for the API, with one PostgreSQL database. Runs as two containers and a managed database, or on your own machine. Handles a few hundred members and 100 concurrent users; outgrown past about 1,000 concurrent users. Build: 8 to 14 AI hours. Running cost: about $0 to $25 a month (estimate, no source). Moving up keeps everything and adds parts.

### Medium
Simple plus a Redis cache and a background worker for email. For about 10,000 concurrent users. Build: 14 to 22 AI hours. Running cost: about $40 to $90 a month (estimate, no source). Moving up from Simple: 4 to 6 AI hours.

### Complex
Separate services for accounts and tasks, each deployed on its own, behind a gateway. For several teams. Build: 30 to 45 AI hours. Running cost: $150 a month and up (estimate, no source).

Recommendation: Simple. No PRD requirement calls for more. Move up when sign-ins pass 1,000 concurrent users.

### Picks for Simple
- **Stack**: Next.js front end, FastAPI back end, PostgreSQL. Alternatives: Django with templates; Rails.
- **Where it runs**: your choice; you said you will deploy it yourself.
- **Outside services**: an email sender for password resets (any SMTP service). Alternatives: Postmark, Amazon SES.

### Values only you know
- The sender address for password-reset emails.

## Assumptions
- One PostgreSQL database holds accounts and tasks.
- Password reset email goes through an SMTP service you choose.
