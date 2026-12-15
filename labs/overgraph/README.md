# OverGraph — Web coverage Lab

**Lab profile:** Linux / Hard  
**Scope:** one Linux Docker target with a continuous Web-to-system progression  
**Status:** the historical single-instance four-Flag player path, authorization controls, normal browser UI regression and restart-persistence checks passed in CI run 48174360253. This audit branch changes the four Challenge briefs and expands acceptance to four separate clean target instances; that revised acceptance is pending. No PR or main merge is part of this audit.

## Overview
OverGraph is a fictional enterprise Graph Management environment with a public site, authenticated SPA, GraphQL workflows, administrator console, media processing, SSH account and localhost-only reporting service. It uses real services and browser behavior, not payload-matching mocks.

## Application surfaces
- Public company site and redirect flow.
- Graph Management SPA: registration, login, Dashboard, Inbox, Profile and Tasks.
- OneGraph API Explorer at the API host's `/graphql` page, backed by the live GraphQL schema and introspection.
- Admin Sign-in and Admin Console routes in the same SPA.
- Database-backed notices, reports and media management.
- Media upload, SSH access and target-local reporting service.

The Admin Console is a TryToPwn teaching extension using the existing SPA and session model. The fixed Operations Review record is created through its real frontend form. The administrator credential is runtime-generated and is not a Flag.

## Player DNS / hosts
- `graph.trytopwn.test` — public company site and redirect.
- `internal.graph.trytopwn.test` — Graph Management SPA.
- `internal-api.graph.trytopwn.test` — GraphQL and application API.

Add all three names to the player's hosts file, pointing to the target IP. The `.test` suffix requires no public DNS record.

## Runtime boundaries
- One target container; player-facing TCP ports are 22 and 80 only.
- MongoDB binds to loopback.
- Admin browser, database, media worker and reporting listener are not directly player-facing.
- Reporting service is reachable only through SSH-local forwarding.
- No privileged container, Docker socket, host mounts, host networking, NET_ADMIN, nested Docker or container escape.
- Web app, admin bot and SSH account use separate service identities and file permissions.

## Component lock
Exact versions, source commits, licenses and reconstruction boundaries are in `source-lock.json`. Node.js 26.14.0 LTS and maintained Express, MongoDB-driver, Multer and Playwright releases are used for the surrounding application. AngularJS 1.8.3 and the signed, unmodified FFmpeg 2.8.4 release are the two intentionally vulnerable teaching components. SSH host keys and administrator credentials are generated per container instance.

## Progressive Challenges

One target image backs four progressive Challenges. Each Challenge starts from the public company site on a clean target and repeats all required earlier stages itself. The Flags are cumulative, but no prior Challenge completion, browser session, or filesystem state is required:

1. **Account Registration** — complete onboarding and retrieve the private Inbox Flag.
2. **Operations Review** — repeat onboarding, then retrieve the private Operations Review record; includes the first Flag.
3. **Media Processing** — repeat onboarding and Operations Review, then retrieve the SSH account Flag; includes the first two Flags.
4. **System Integrity** — repeat the complete public-to-SSH path, then retrieve the final system-level Flag; includes all four Flags.

Challenge answers are synchronized with the versioned release Manifest by the Lab validation step. Historical single-instance acceptance: [Run 48174360253](https://github.com/10010100111000/AttackBoxModule/actions/runs/48174360253). Target image: 434,039,205 bytes; steady-state runtime: 423.2 MiB / 198 PIDs. The new audit acceptance must separately prove each Challenge from a fresh target.

## Acceptance
The independent attacker in `tests/Dockerfile.attacker` and `tests/player_e2e.py` verifies release Flags using only player-facing HTTP and SSH. The audit workflow runs a separate normal desktop UI target, then starts four new targets for Account Registration, Operations Review, Media Processing and System Integrity. The player-path attacker receives no runtime administrator token; it must recover the required authorization through the player path. Only the separate desktop UI smoke receives a runtime token for ordinary management-route checks. Health checks do not substitute for player E2E. No PR or main merge until build, each independent player path, business checks, Flag consistency and regression all pass.


## Normal business and UI acceptance

| Surface | Entry | Expected behavior |
|---|---|---|
| Public company site | `graph.trytopwn.test/` | Landing page, section navigation and employee-portal link |
| GraphQL API Explorer | `internal-api.graph.trytopwn.test/graphql` | Runs a live introspection query against the real GraphQL schema |
| Employee SPA | `internal.graph.trytopwn.test/` | Registration request, login, profile read/update and persistence, Tasks query, Inbox rendering |
| Management SPA | `/admin`, `/admin/notices`, `/admin/notices/new`, `/admin/reports` | Server-authorized overview, notice create/delete and report retrieval |
| Upload interfaces | `/uploads`, `/admin/media` | Upload forms render; the independent player path exercises the actual media-processing endpoint |
| SSH | TCP/22 | The independent player uses the recovered account credential; the final internal component remains loopback-only |

The browser acceptance checks these ordinary routes and actions in addition to the independent four-Flag attack path. Empty Tasks results are verified as a real authenticated query, not treated as a loading-state success.
