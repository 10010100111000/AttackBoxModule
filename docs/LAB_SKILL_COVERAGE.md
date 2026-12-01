# Lab-centric Web Skill Coverage

**Snapshot:** 2026-12-02  
**Source of truth:** `catalog/web-curriculum.json` and `catalog/web-competencies.json`

本文以 **Lab 为统计单位**：打开一台 Lab，即可查看它明确考察的细分技能、仅实现但未专项映射的技能，以及对应的完整 E2E 状态。不要把“技术在攻击链中出现”自动等同于独立考察点。

## Overall coverage

- **31** Labs in the current main snapshot.
- **29** Labs have explicit `validated_skills` mappings; **2** Labs have no granular validated-skill mapping recorded.
- **40 / 219** Academy granular skills are mapped to at least one Lab with a full E2E record.
- **69** Lab-to-skill mappings across those 40 skills.
- **14 / 31** Academy topics currently have at least one mapped skill.
- `implemented_skills` not present in `validated_skills` are shown separately and are not counted as verified coverage.
- E2E success validates the Lab's declared player path. It does not prove every possible skill variant, nor production Worker deployment.

## Coverage by Academy topic

| Topic | Mapped skills | Labs containing mapped skills |
|---|---:|---|
| SQL injection (`sqli`) | 10 / 15 | `goodgames`、`intense`、`pebbles`、`soccer`、`trick`、`union`、`usage`、`validation`、`zipping` |
| Authentication vulnerabilities (`auth_session`) | 1 / 9 | `base`、`intense` |
| Path traversal (`file_read`) | 4 / 9 | `alert`、`forge`、`inject`、`intense`、`trick`、`zipping` |
| OS command injection (`command_injection`) | 4 / 7 | `htb-headless`、`inject`、`openadmin`、`photobomb`、`precious`、`shocker`、`union` |
| Business logic vulnerabilities (`business_logic`) | 0 / 6 | — |
| Information disclosure (`information_disclosure`) | 2 / 6 | `devvortex` |
| Access control (`idor`) | 1 / 7 | `cap` |
| File upload vulnerabilities (`file_upload`) | 2 / 8 | `base`、`nibbles`、`soccer`、`usage`、`zipping` |
| Race conditions (`race_conditions`) | 0 / 6 | — |
| Server-side request forgery (SSRF) (`ssrf`) | 4 / 9 | `editorial`、`forge` |
| XML external entity injection (XXE) (`xxe`) | 1 / 7 | `bountyhunter`、`nodeblog` |
| NoSQL injection (`nosql`) | 1 / 6 | `nodeblog` |
| API testing (`api_testing`) | 0 / 7 | — |
| Web cache deception (`cache_deception`) | 0 / 5 | — |
| Cross-site scripting (XSS) (`xss`) | 6 / 12 | `alert`、`cursed-stale-policy`、`django-debug-xss`、`htb-headless`、`wondercms-xss` |
| Cross-site request forgery (CSRF) (`csrf`) | 0 / 8 | — |
| Cross-origin resource sharing (CORS) (`cors`) | 0 / 5 | — |
| Clickjacking (`clickjacking`) | 0 / 4 | — |
| DOM-based vulnerabilities (`dom_vulnerabilities`) | 0 / 8 | — |
| WebSockets (`websockets`) | 1 / 5 | `soccer` |
| Insecure deserialization (`deserialization`) | 2 / 7 | `nodeblog` |
| Web LLM attacks (`web_llm`) | 0 / 6 | — |
| GraphQL API vulnerabilities (`graphql`) | 0 / 6 | — |
| Server-side template injection (`ssti`) | 1 / 6 | `bike`、`goodgames` |
| Web cache poisoning (`cache_poisoning`) | 0 / 6 | — |
| HTTP Host header attacks (`http_host`) | 0 / 5 | — |
| HTTP request smuggling (`request_smuggling`) | 0 / 9 | — |
| OAuth authentication (`oauth`) | 0 / 6 | — |
| JWT attacks (`jwt`) | 0 / 6 | — |
| Prototype pollution (`prototype_pollution`) | 0 / 7 | — |
| Essential skills (`essential_skills`) | 0 / 6 | — |

## Lab-to-skill matrix

**Validated skills** are taken directly from each Lab's `validated_skills` and linked to its E2E evidence. **Implemented but not individually mapped** are present in `implemented_skills` but absent from `validated_skills`; they are useful audit leads, not verified coverage.

| Lab | Category | Validated skill IDs | Implemented, not individually mapped | E2E |
|---|---|---|---|---|
| **alert** | xss, file_read, auth_session | `xss.stored`<br>`xss.cross-user-action`<br>`file_read.path-traversal` | — | E2E 通过 |
| **base** | auth_session, file_upload | `auth_session.login-bypass`<br>`file_upload.unrestricted-upload` | — | E2E 通过 |
| **bashed** | exposed_interface | `exposed_interface.webshell-discovery` | — | E2E 通过 |
| **bike** | ssti | `ssti.object-access` | — | E2E 通过 |
| **bountyhunter** | xxe | `xxe.file-read` | — | E2E 通过 |
| **cap** | idor, auth_session | `idor.direct-object-access` | — | E2E 通过 |
| **cursed-stale-policy** | xss, http_protocol | `xss.stored`<br>`xss.csp-bypass`<br>`xss.blind`<br>`xss.cross-user-action` | — | E2E 通过 |
| **devvortex** | cms_vulnerability, auth_session | `information_disclosure.config-leak`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **editorial** | ssrf | `ssrf.basic`<br>`ssrf.internal-enumeration` | — | E2E 通过 |
| **goodgames** | sqli, ssti, auth_session | `sqli.auth-bypass`<br>`ssti.object-access` | — | E2E 通过 |
| **nibbles** | file_upload, cms_vulnerability | `file_upload.unrestricted-upload`<br>`cms_vulnerability.plugin-rce` | — | E2E 通过 |
| **openadmin** | command_injection, cms_vulnerability | `command_injection.basic-rce`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **pebbles** | sqli, cms_vulnerability | `sqli.file-operations`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **photobomb** | command_injection, auth_session | `command_injection.basic-rce`<br>`command_injection.environment-manipulation` | — | E2E 通过 |
| **precious** | command_injection | `command_injection.basic-rce` | — | E2E 通过 |
| **shocker** | command_injection, exposed_interface | `command_injection.shellshock` | — | E2E 通过 |
| **union** | sqli, command_injection | `sqli.union`<br>`sqli.file-operations`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **validation** | sqli, auth_session | `sqli.second-order`<br>`sqli.union`<br>`sqli.file-operations` | — | E2E 通过 |
| **funnel** | service_pivot | 未建立 validated_skills 映射 | `service_pivot.ftp-discovery`<br>`service_pivot.ssh-tunneling`<br>`service_pivot.db-service` | E2E 通过 |
| **django-debug-xss** | xss | `xss.reflected` | — | E2E 通过 |
| **wondercms-xss** | xss, auth_session | `xss.reflected-attribute` | — | E2E 通过 |
| **usage** | sqli, file_upload, auth_session | `sqli.boolean-blind`<br>`sqli.time-blind`<br>`sqli.db-enumeration`<br>`file_upload.unrestricted-upload` | `auth_session.password-reset`<br>`file_upload.polyglot`<br>`file_upload.extension-bypass` | E2E 通过 |
| **nodeblog** | nosql, xxe, deserialization | `nosql.operator-auth-bypass`<br>`xxe.file-read`<br>`deserialization.unsafe-parse`<br>`deserialization.dependency-gadget` | — | E2E 通过 |
| **zipping** | file_read, sqli, file_upload, command_injection | `file_upload.parser-mismatch`<br>`file_read.path-traversal`<br>`sqli.union`<br>`sqli.filter-bypass`<br>`sqli.file-operations`<br>`file_read.file-to-rce` | — | E2E 通过 |
| **soccer** | websockets, sqli, file_upload | `websockets.blind-sqli`<br>`sqli.boolean-blind`<br>`file_upload.unrestricted-upload` | — | E2E 通过 |
| **trick** | file_read, sqli, service_pivot | `sqli.auth-bypass`<br>`sqli.boolean-blind`<br>`sqli.file-operations`<br>`file_read.nested-traversal`<br>`file_read.lfi` | — | E2E 通过 |
| **intense** | sqli, auth_session, file_read | `sqli.error-based`<br>`sqli.conditional-error`<br>`auth_session.login-bypass`<br>`file_read.path-traversal` | — | E2E 通过 |
| **inject** | file_read, command_injection | `file_read.path-traversal`<br>`file_read.lfi`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **htb-headless** | xss, command_injection | `xss.blind`<br>`xss.cross-user-action`<br>`command_injection.basic-rce`<br>`command_injection.argument-injection` | — | E2E 通过 |
| **forge** | ssrf, file_read, information_disclosure | `ssrf.redirect-bypass`<br>`ssrf.internal-service-chain`<br>`file_read.path-traversal` | — | E2E 通过 |
| **race** | ssti, auth_session, information_disclosure, file_read | 未建立 validated_skills 映射 | — | E2E 通过 |

## Labs needing mapping review

These Labs have a passing E2E but no explicit `validated_skills` mapping. Their actual Challenge/writeup content should be reviewed before assigning granular skill IDs.

- **Funnel** — catalog records FTP discovery, SSH tunneling and database-service pivot in `implemented_skills`; this is primarily a Network/Service Pivot lab, not necessarily a Web Academy topic.
- **Race** — the integrated path includes information disclosure, password-reset workflow, Twig SSTI and Linux TOCTOU; its Web and Linux Challenge boundaries should be mapped explicitly where they match the 31-topic skill taxonomy. TOCTOU is Linux privilege escalation, not Web business-logic race coverage.

## Cross-cutting tags outside the 31 Academy topics

The following catalog skill IDs are supplemental tags, not part of the 219 granular Academy skills. They remain visible in the Lab matrix but are not included in the 43-skill Academy coverage count:

- `cms_vulnerability.*`
- `exposed_interface.*`
- `service_pivot.*`
- `http_protocol.*`

## Interpretation rules

1. A Lab can cover multiple skills; a skill can be covered by multiple Labs.
2. One Lab may back multiple Challenges. This table describes Lab-level coverage; Challenge-level learning objectives remain in their own Challenge files.
3. Only `validated_skills` plus a passing E2E count as verified mapping.
4. `implemented_skills` without an explicit validated mapping remain visible as audit candidates.
5. Never infer UNION column-count/type probing, CSRF, CORS, JWT, API authorization, or business-logic race coverage merely because a Lab has adjacent functionality.
6. When a Lab is added or its attack path changes, update `catalog/web-curriculum.json` first, then regenerate this matrix and synchronize the competency status.
