# Heal source and behavior lock

This file records the original machine's observable components and the behavior the reconstruction must preserve. It is not a walkthrough.

## Locked component baseline

| Component | Original baseline | Reconstruction |
|---|---|---|
| OS | Ubuntu 22.04 | Ubuntu 22.04 |
| Nginx | 1.18.0 | Jammy package |
| OpenSSH | 8.9p1 | Jammy package |
| Ruby | 3.3.5 | Exact Ruby release |
| Rails | 7.1.4 | Exact Rails release |
| SQLite | 3.x | Jammy package used by the pinned Rails sqlite3 gem |
| PHP | 8.1 | Jammy PHP runtime for LimeSurvey |
| React | 18.3.1 / ReactDOM 18.3.1 | Exact frontend version restored |
| React Router | 6.24.1 | Exact frontend version restored |
| React Scripts | 3.0.1 | Exact frontend version restored |
| Axios | 1.7.2 | Exact frontend version restored |
| LimeSurvey | 6.6.4 | Upstream release source |
| PostgreSQL | 14 series | Jammy package |
| Consul | 1.19.2 | Pinned official binary |

## Original service topology

- `heal.ttp`: React resume-builder frontend.
- `api.heal.ttp`: Rails API.
- `take-survey.heal.ttp`: LimeSurvey 6.6.4.
- Public ports: HTTP 80 and SSH 22.
- Internal services: PostgreSQL and Consul Agent API on loopback.

## Intended player path

1. Register a normal resume-builder account and use the real resume export/download workflow.
2. Discover the authenticated file disclosure in the Rails download handler. The disclosed Rails SQLite database contains the Ralph account's bcrypt hash.
3. Audit the hash with a small, controlled password list. The recovered password is reused for the LimeSurvey administrator account.
4. The original LimeSurvey flow uploads, installs, and activates a plugin through PluginManager, then requests its uploaded PHP file directly. The current HealProof E2E fixture does not yet reproduce this: it skips activation and returns JSON containing UID, Flag, and config. This is a test shortcut, not accepted evidence of the original player path.
5. Read the LimeSurvey application configuration and identify the database password. That password is reused by the local SSH account `ron`.
6. The original Root PoC uses Consul `PUT /v1/agent/service/register` with a service `Check.Args` command, waits for execution, then deregisters the service. The current E2E instead calls `/v1/agent/check/register`; although it exercises script-check execution, it is not the original PoC path and must not be treated as exact parity. The legacy ACL default policy is allow; the `encrypt` value is a gossip-encryption key, not an ACL token.

## Accuracy constraints

- The Rails download weakness is an application-level path traversal/file disclosure, not a named Rails CVE.
- LimeSurvey's relevant path is authenticated plugin upload and installation through the real PluginManager. The uploaded PHP file is directly requested below the installed plugin directory; plugin activation is not required for this file-execution behavior. Do not mislabel it as an unauthenticated vulnerability or claim CVE-2021-44967 affects 6.6.4.
- CVE-2021-41805 concerns a Consul Enterprise namespace ACL privilege escalation and is not the Consul Community Edition 1.19.2 script-check path used by this machine. The Root path is the exposed local Agent API plus `enable_script_checks` and the permissive default ACL policy.
- Do not substitute a custom PHP upload endpoint for LimeSurvey's real plugin manager.
- Preserve the real Consul 1.19.2 Agent API, legacy ACL datacenter/default-policy behavior, exposed gossip key, and script-check execution. Do not replace it with a mock API, a scheduled shell script, or a synthetic SUID shortcut.
- The original SQLite `users` schema has `fullname`, `username`, and `is_admin`; it also has a `token_blacklists` table. The current Rails reconstruction substitutes `role` for `fullname` and omits token blacklisting; this remains a normal-business parity gap.
- The original React bundle uses React/ReactDOM 18.3.1, React Router 6.24.1, React Scripts 3.0.1, and Axios 1.7.2. Its source map identifies `App`, `Error`, `Home`, `Profile`, `ResumeForm`, and `TakeSurvey`; the frontend now restores `Error`, `Home`, and `Profile`, React Router navigation, API-backed profile/resume loading, and logout.
- The User account is `ron`; the Rails/LimeSurvey administrator is `ralph`.
- The original survey ID is `552933`; the reconstruction now pins that ID.
- Each Challenge starts from a fresh copy of the same single-container Lab and accumulates all earlier Flags.

## Source references

- https://writeups.csirt.muni.cz/content/htb/Machines/Heal/writeup/
- https://blog.ryuki.dev/ctf/htb/machines/heal
- https://github.com/LimeSurvey/LimeSurvey/tree/6.6.4%2B240923
- https://developer.hashicorp.com/consul/docs/agent/config/cli-flags#_enable_script_checks
