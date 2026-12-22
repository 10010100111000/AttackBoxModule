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
| React | Create React App | React frontend with development source maps |
| SockJS client | 1.4.0 | Exact frontend dependency |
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
4. Use LimeSurvey's actual plugin manager to upload and install a ZIP extension. The package contains a PHP file below the installed plugin directory; requesting that file directly makes Apache/PHP execute it as the web application user. Plugin activation is not required for this direct PHP file execution.
5. Read the LimeSurvey application configuration and identify the database password. That password is reused by the local SSH account `ron`.
6. Enumerate local services and inspect the Consul 1.19.2 configuration. The root-owned agent exposes its HTTP API on loopback, enables script checks, and uses the permissive legacy ACL settings (`acl_default_policy = "allow"`). Registering an agent script check without an ACL token causes its configured program to run as the agent's OS user. The `encrypt` value is a gossip-encryption key for agent-to-agent communication; it is not an API ACL token and is not required for this request.

## Accuracy constraints

- The Rails download weakness is an application-level path traversal/file disclosure, not a named Rails CVE.
- LimeSurvey's relevant path is authenticated plugin upload and installation through the real PluginManager. The uploaded PHP file is directly requested below the installed plugin directory; plugin activation is not required for this file-execution behavior. Do not mislabel it as an unauthenticated vulnerability or claim CVE-2021-44967 affects 6.6.4.
- CVE-2021-41805 concerns a Consul Enterprise namespace ACL privilege escalation and is not the Consul Community Edition 1.19.2 script-check path used by this machine. The Root path is the exposed local Agent API plus `enable_script_checks` and the permissive default ACL policy.
- Do not substitute a custom PHP upload endpoint for LimeSurvey's real plugin manager.
- Preserve the real Consul 1.19.2 Agent API, legacy ACL datacenter/default-policy behavior, exposed gossip key, and script-check execution. Do not replace it with a mock API, a scheduled shell script, or a synthetic SUID shortcut.
- The User account is `ron`; the Rails/LimeSurvey administrator is `ralph`.
- Each Challenge starts from a fresh copy of the same single-container Lab and accumulates all earlier Flags.

## Source references

- https://writeups.csirt.muni.cz/content/htb/Machines/Heal/writeup/
- https://blog.ryuki.dev/ctf/htb/machines/heal
- https://github.com/LimeSurvey/LimeSurvey/tree/6.6.4%2B240923
- https://developer.hashicorp.com/consul/docs/agent/config/cli-flags#_enable_script_checks
