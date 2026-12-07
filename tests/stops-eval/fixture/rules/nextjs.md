# Rules: Next.js
- Pages live in `web/app/`; components in `web/components/`.
- Read the API address from `NEXT_PUBLIC_API_URL` in `web/lib/config.ts` only.
## Enforced by CI
- eslint `next/core-web-vitals`; tsc `strict: true`.
