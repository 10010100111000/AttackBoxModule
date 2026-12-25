# SpeedNet stack decision

**Branch:** lab/htb-speednet
**Decision date:** 2026-12-25
**Purpose:** pin the independent reconstruction base. This is not a claim about HTB's private original stack.

## 1. Evidence boundary

Public evidence confirms:
- The browser frontend is a Vite-built JavaScript bundle.
- The application exposes a GraphQL endpoint at /graphql.
- GraphQL introspection is enabled.
- The server accepts JSON-array HTTP batching.
- GraphQL aliases can invoke verifyTwoFactor repeatedly within one operation.
- The browser sends a raw JWT in the Authorization header.
- The application has a separate /emails/ mailbox surface.

Public evidence does not identify:
- The original frontend framework (React, Vue, Svelte, or vanilla).
- The original backend language/runtime.
- The original GraphQL server implementation.
- The original SQL/NoSQL database.
- Exact original package versions.

The latest detailed independent write-up explicitly says no downloadable source package was used. It documents Vite bundle discovery and successful JSON-array batching, but does not fingerprint the backend framework. Therefore no original Node/Apollo/Express/React/database version can responsibly be asserted.

## 2. Pinned reconstruction base

| Layer | Pin | Why this is selected |
|---|---|---|
| Container/runtime | node:26.15.1-bookworm-slim | Current Node 26 LTS line; Debian slim matches the project's small Debian-based target preference. |
| HTTP server | express@5.3.0 | One process can serve /graphql, the Vite static build, /emails/, and health checks. |
| GraphQL server | @apollo/server@6.0.1 | Maintained Apollo Server line; schema-first SDL and resolvers match the recovered GraphQL contract. |
| Express integration | @as-integrations/express5@2.0.0 | Apollo-maintained Express 5 integration for Apollo Server 6. |
| GraphQL implementation | graphql@17.1.0 | Required GraphQL.js line for Apollo Server 6. |
| Frontend build | vite@8.4.6 | Vite is the only frontend build tool directly evidenced by the original bundle. |
| Frontend language | typescript@7.1.2 | Reconstruction choice for a small typed SPA; no framework is assumed. |
| Password hashing | bcryptjs@3.0.3 | Password hashing for customer registration and reset flows; reconstruction choice. |
| JWT | jsonwebtoken@9.0.3 | Signs and verifies the raw Authorization token observed in the original client. |
| Persistence | better-sqlite3@13.2.0 | Small embedded persistent SQL database for one isolated target; database engine is not claimed to match the original. |

### Important Apollo configuration

Apollo Server 6 defaults HTTP JSON-array batching to disabled. The reconstruction must explicitly set allowBatchedHttpRequests: true in the ApolloServer constructor.

This is a deliberate compatibility setting, not evidence that the original used Apollo. GraphQL alias execution is part of normal GraphQL execution and must remain enabled.

### Frontend choice

Use Vite with vanilla TypeScript and browser-native DOM/history APIs for the initial portal. Do not add React or Vue until source evidence appears or the UI implementation genuinely needs a framework. This avoids turning an unknown original framework into a false fact and keeps the runtime small.

### Process and container shape

- One Debian slim Node container.
- One Express process.
- Express serves the built Vite assets, GraphQL endpoint, /emails/ mailbox UI and health endpoint.
- SQLite database stored under the container's writable data directory.
- No Nginx process: the public evidence does not require it, and Express can serve all observed HTTP surfaces.
- Mail is generated and stored as actual message records; /emails/ displays only the fixed test mailbox. Do not claim the original used MailHog/Mailpit unless new evidence identifies it.
- A request-level limiter allows 8 HTTP requests per 7-second window. This reproduces the observed HTTP-counting behavior; the exact original threshold is not conclusively established. GraphQL operations inside one HTTP body are not counted individually.

## 3. Why not use Apollo Server 3

Apollo Server 3's default HTTP batching behavior happens to resemble the observed JSON-array behavior, but Apollo Server 3 reached end-of-life on 2024-10-22. Apollo Server 4 reached end-of-life on 2026-01-26, and Apollo Server 5 was deprecated in December 2026. The reconstruction has no need to reproduce a vulnerable framework version: the intended weaknesses are application authorization, exposed reset logic and OTP rate limiting.

Apollo Server 6 preserves the required behavior with explicit batching configuration while using the current supported package line.

## 4. Reproducibility rules

- Direct dependency versions are exact, not caret ranges.
- A package-lock.json is still pending. Generate and commit it with npm before image publication; the current Docker build uses exact direct dependency pins but npm may resolve transitive ranges differently over time.
- Build and runtime use the same pinned Node major/minor/patch base.
- Pin the base image digest after the first successful build.
- Do not silently upgrade dependencies during challenge implementation.
- A version update requires a separate compatibility run for GraphQL introspection, aliases, JSON-array batching, authentication headers, frontend build and full player E2E.

## 5. Evidence references

- 2026 detailed SpeedNet analysis: https://ilias1988.me/writeups/hackthebox/challenges/web/speednet/
- 2025 Hack The System SpeedNet write-up: https://dudenation.github.io/posts/hack-the-system-bug-bounty-ctf/
- Apollo Server 6 migration and GraphQL.js v17 requirement: https://www.apollographql.com/docs/apollo-server/migration
- Apollo Server HTTP batching option: https://www.apollographql.com/docs/apollo-server/workflow/requests
- Apollo Express 5 integration: https://www.npmjs.com/package/@as-integrations/express5
- Node.js release schedule: https://github.com/nodejs/Release
- Node official image tags: https://hub.docker.com/_/node
- Vite package: https://www.npmjs.com/package/vite
- TypeScript package: https://www.npmjs.com/package/typescript
- better-sqlite3 package: https://www.npmjs.com/package/better-sqlite3
- bcryptjs package: https://www.npmjs.com/package/bcryptjs
- jsonwebtoken package: https://www.npmjs.com/package/jsonwebtoken
