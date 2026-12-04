# Lab-centric Web Skill Coverage

<!-- GENERATED FILE: edit the source JSON, then run scripts/generate_lab_skill_coverage.py -->

**Snapshot:** 2026-12-05  
**Source of truth:** `catalog/web-curriculum.json` and `catalog/web-competencies.json`

本文以 **Lab 为统计单位**：打开一台 Lab，即可查看它明确考察的细分技能、仅实现但未专项映射的技能，以及对应的 E2E 状态。不要把“技术在攻击链中出现”自动等同于独立考察点。

## Overall coverage

- **51** Labs in the current catalog: **49 Web Labs** and **2 non-Web/service Labs**.
- **49 / 49** Web Labs declare `validated_skills`; **0** Web Labs have no granular validated-skill mapping recorded.
- Non-Web/service Labs are intentionally excluded from the 31-topic Web Academy mapping audit.
- **62 / 220** Academy granular skills map to at least one Lab with a passing scoped E2E (full-chain or independently verified stages).
- **137** passing Lab-to-skill mappings across those 62 skills.
- **16 / 31** Academy topics currently have at least one verified skill mapping.
- `implemented_skills` not present in `validated_skills` are shown separately and are not counted as verified coverage.
- E2E success validates the Lab's declared scope, which may be a complete chain or independently verified stages. It does not prove every possible skill variant or Worker deployment.

## Coverage by Academy topic

| Topic | Verified skills | Labs containing verified skills |
|---|---:|---|
| SQL injection (`sqli`) | 12 / 15 | `cat`、`cronos`、`gavel`、`goodgames`、`health`、`intense`、`pebbles`、`soccer`、`trick`、`union`、`usage`、`validation`、`zipping` |
| Authentication vulnerabilities (`auth_session`) | 5 / 10 | `base`、`delivery`、`environment`、`health`、`intense`、`nocturnal`、`previous`、`race` |
| Path traversal (`file_read`) | 6 / 9 | `alert`、`code`、`forge`、`health`、`imagery`、`inject`、`intense`、`previous`、`trick`、`zipping` |
| OS command injection (`command_injection`) | 5 / 7 | `conversor`、`cronos`、`down`、`environment`、`htb-headless`、`imagery`、`inject`、`nocturnal`、`openadmin`、`photobomb`、`precious`、`shocker`、`union` |
| Business logic vulnerabilities (`business_logic`) | 1 / 6 | `delivery` |
| Information disclosure (`information_disclosure`) | 3 / 6 | `artificial`、`boardlight`、`cat`、`code`、`conversor`、`delivery`、`devvortex`、`dog`、`environment`、`era`、`health`、`imagery`、`nocturnal`、`perfection`、`race` |
| Access control (`idor`) | 4 / 7 | `cap`、`era`、`ledger`、`nocturnal` |
| File upload vulnerabilities (`file_upload`) | 5 / 8 | `base`、`conversor`、`environment`、`nibbles`、`soccer`、`strutted`、`usage`、`zipping` |
| Race conditions (`race_conditions`) | 0 / 6 | — |
| Server-side request forgery (SSRF) (`ssrf`) | 5 / 9 | `down`、`editorial`、`forge`、`health` |
| XML external entity injection (XXE) (`xxe`) | 1 / 7 | `bountyhunter`、`nodeblog` |
| NoSQL injection (`nosql`) | 1 / 6 | `nodeblog` |
| API testing (`api_testing`) | 0 / 7 | — |
| Web cache deception (`cache_deception`) | 0 / 5 | — |
| Cross-site scripting (XSS) (`xss`) | 6 / 12 | `alert`、`cat`、`cursed-stale-policy`、`django-debug-xss`、`htb-headless`、`imagery`、`wondercms-xss` |
| Cross-site request forgery (CSRF) (`csrf`) | 0 / 8 | — |
| Cross-origin resource sharing (CORS) (`cors`) | 0 / 5 | — |
| Clickjacking (`clickjacking`) | 0 / 4 | — |
| DOM-based vulnerabilities (`dom_vulnerabilities`) | 0 / 8 | — |
| WebSockets (`websockets`) | 1 / 5 | `soccer` |
| Insecure deserialization (`deserialization`) | 2 / 7 | `artificial`、`nodeblog` |
| Web LLM attacks (`web_llm`) | 0 / 6 | — |
| GraphQL API vulnerabilities (`graphql`) | 0 / 6 | — |
| Server-side template injection (`ssti`) | 4 / 6 | `bike`、`goodgames`、`perfection`、`race` |
| Web cache poisoning (`cache_poisoning`) | 0 / 6 | — |
| HTTP Host header attacks (`http_host`) | 1 / 5 | `boardlight` |
| HTTP request smuggling (`request_smuggling`) | 0 / 9 | — |
| OAuth authentication (`oauth`) | 0 / 6 | — |
| JWT attacks (`jwt`) | 0 / 6 | — |
| Prototype pollution (`prototype_pollution`) | 0 / 7 | — |
| Essential skills (`essential_skills`) | 0 / 6 | — |

## Lab-to-skill matrix

**Validated skills** are taken from each Lab's `validated_skills`. **Implemented but not individually mapped** are present in `implemented_skills` but absent from `validated_skills`; they are audit leads, not verified coverage.

| Lab | Category | Learning focus | Validated skill IDs | Implemented, not individually mapped | E2E |
|---|---|---|---|---|---|
| **alert** | xss, file_read, auth_session | Stored XSS and loopback-only administrator browser capability with real filesystem traversal; distinct from reflected WonderCMS | `xss.stored`<br>`xss.cross-user-action`<br>`file_read.path-traversal` | — | E2E 通过 |
| **base** | auth_session, file_upload | PHP type juggling, file upload execution, credential reuse and sudo GTFOBins privilege escalation | `auth_session.login-bypass`<br>`file_upload.unrestricted-upload` | — | E2E 通过 |
| **bashed** | exposed_interface | 主要训练 Web 暴露入口，而非普通命令注入表单 | `exposed_interface.webshell-discovery` | — | E2E 通过 |
| **bike** | ssti | 需要补原版 Handlebars 利用的独立验收 | `ssti.object-access` | — | E2E 通过 |
| **boardlight** | cms_vulnerability, http_host, auth_session, information_disclosure, service_pivot | Website CMS code injection plus honest normal web business workflows, credential reuse, SSH and local permissions in one target | `http_host.host-recon`<br>`exposed_interface.default-credentials`<br>`cms_vulnerability.dolibarr-website-code-injection`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **bountyhunter** | xxe | 与反序列化不同，不以 eval 当反序列化覆盖 | `xxe.file-read` | — | E2E 通过 |
| **cap** | idor, auth_session | IDOR 对象授权场景 | `idor.direct-object-access` | — | E2E 通过 |
| **code** | exposed_interface, information_disclosure, file_read, service_pivot | Authentic editor account/snippet business features with Python execution, SQLAlchemy model exposure and a real Go backup program rather than mock Web endpoints | `file_read.path-traversal`<br>`file_read.nested-traversal`<br>`file_read.prefix-validation`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **conversor** | file_upload, command_injection, information_disclosure, service_pivot | Three separate Challenges on one target: real Web file-write/cron foothold, database credential recovery/SSH pivot, and Python environment trust flaw in a privileged system maintenance utility. | `file_upload.path-override`<br>`command_injection.basic-rce`<br>`command_injection.environment-manipulation`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **cronos** | sqli, command_injection, service_pivot | Real DNS/VHost reconnaissance, PHP/MySQL authentication injection, network diagnostic execution, and root cron writable-script privilege escalation in a single Linux container; four independent Flag checkpoints and five reusable Challenges. | `sqli.auth-bypass`<br>`command_injection.basic-rce` | `command_injection.argument-injection` | E2E 通过 |
| **cursed-stale-policy** | xss, http_protocol | 不将存在 CSP 代码当成功绕过 | `xss.stored`<br>`xss.csp-bypass`<br>`xss.blind`<br>`xss.cross-user-action` | — | E2E 通过 |
| **devvortex** | cms_vulnerability, auth_session | CMS version fingerprinting, unauthenticated configuration disclosure and authenticated template modification | `information_disclosure.config-leak`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **django-debug-xss** | xss | Contrasts WonderCMS attribute-context admin-session XSS by exercising a framework technical-500 error-page XSS inside an authenticated editorial browser | `xss.reflected` | — | E2E 通过 |
| **dog** | cms_vulnerability, information_disclosure, service_pivot | Real Backdrop CMS pet blog with native content, search and account management; historical HTTP Git configuration disclosure, native CMS administrator module installation, Linux SSH user and sudo Bee privilege boundary validated. | `information_disclosure.config-leak`<br>`cms_vulnerability.plugin-rce`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **down** | ssrf, information_disclosure, command_injection, service_pivot | Single original Down Web-to-root chain with four distinct graded objectives: curl local-file read (Flag01), www-data native netcat argument injection (Flag02), upstream PSWM credential recovery and real SSH aleks (User), then native sudo root (Root). One Lab image is reused by five Challenges; Web flags share UID and are not artificially locked; SSH and Root Flags enforce real Unix access boundaries. | `ssrf.basic`<br>`ssrf.blacklist-bypass`<br>`command_injection.argument-injection`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **editorial** | ssrf | 与 URL 校验绕过或 Blind SSRF 不同 | `ssrf.basic`<br>`ssrf.internal-enumeration` | — | E2E 通过 |
| **environment** | auth_session, file_upload, information_disclosure, command_injection | A progressive three-Flag path combines Web authentication, real package upload validation, credential recovery, SSH foothold and Linux environment-variable privilege escalation. | `auth_session.login-bypass`<br>`file_upload.polyglot`<br>`file_upload.extension-bypass`<br>`information_disclosure.chain-credential`<br>`command_injection.environment-manipulation` | — | E2E 通过 |
| **era** | idor, auth_session, information_disclosure, service_pivot | Real PHP/SQLite file IDOR and backup disclosure, account recovery authorization, genuine FTP and SSH2 services, and a group-writable signed ELF executed by root cron. Five distinct Flag targets have stage-specific CI proofs and explicit Challenge locations; avoid claiming one continuous full attack-chain E2E. | `idor.direct-object-access`<br>`information_disclosure.backup-files` | `idor.horizontal`<br>`idor.vertical`<br>`information_disclosure.chain-credential` | E2E 通过 |
| **forge** | ssrf, file_read, information_disclosure | Four independently completable learning stages: SSRF and internal vhost access; protocol pivot and FTP file read; SSH key-based foothold; Python debugger privilege escalation. Five Challenges share one target image, and the Web learner can stop after the SSRF Flag without completing FTP, SSH or Root. | `ssrf.redirect-bypass`<br>`ssrf.internal-service-chain`<br>`file_read.path-traversal` | — | E2E 通过 |
| **funnel** | service_pivot | Network Services / Service Pivot only: anonymous FTP discovery, credential recovery, SSH access, local port forwarding and loopback-only PostgreSQL access. It is intentionally outside the 31-topic Web Academy taxonomy. | — | `service_pivot.ftp-discovery`<br>`service_pivot.ssh-tunneling`<br>`service_pivot.db-service` | E2E 通过 |
| **gavel** | sqli, information_disclosure, exposed_interface, service_pivot | One coherent PHP-to-root chain combines a non-obvious PDO emulated-prepare SQLi, real dynamic PHP function creation, a local-user pivot, and native Unix-socket peer-credential/protocol analysis with a PHP CLI configuration trust-boundary flaw. Four cumulative Challenges share one target. | `sqli.where-hidden`<br>`sqli.db-enumeration` | `exposed_interface.admin-console`<br>`service_pivot.db-service` | E2E 通过 |
| **goodgames** | sqli, ssti, auth_session | Combines authentication SQLi with a distinct stored server-side template sink and keeps the final scope at the unprivileged Web account | `sqli.auth-bypass`<br>`ssti.object-access` | — | E2E 通过 |
| **htb-headless** | xss, command_injection | Adds blind XSS with a real cross-user browser reviewer, browser-session trust boundary, command injection, and a distinct sudo relative-path privilege escalation. User and Root goals are separate Challenges over one target image. | `xss.blind`<br>`xss.cross-user-action`<br>`command_injection.basic-rce`<br>`command_injection.argument-injection` | — | E2E 通过 |
| **inject** | file_read, command_injection | File disclosure as dependency reconnaissance followed by a genuine Java/Spring SpEL remote-code-execution vulnerability. One Web objective; no unrelated SSH or Linux privilege escalation. | `file_read.path-traversal`<br>`file_read.lfi`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **intense** | sqli, auth_session, file_read | Combines SQL error-based extraction and conditional-error blind inference with a separate cryptographic session-forgery step and final authenticated file read in one coherent Web application | `sqli.error-based`<br>`sqli.conditional-error`<br>`auth_session.login-bypass`<br>`file_read.path-traversal` | — | E2E 通过 |
| **ledger** | idor, business_logic | A realistic invoice and inventory workflow with three distinct object/tenant and role authorization failures, all exercised through normal business pages and persistent records. | `idor.horizontal`<br>`idor.tenant-boundary`<br>`idor.vertical` | — | E2E 通过 |
| **nibbles** | file_upload, cms_vulnerability | 与 Base 的无限制上传处于不同授权边界 | `file_upload.unrestricted-upload`<br>`cms_vulnerability.plugin-rce` | — | E2E 通过 |
| **nocturnal** | idor, auth_session, command_injection, information_disclosure, service_pivot | Four independently graded stages from Web broken object authorization and username enumeration through command injection, Linux credential reuse and SSH, then authenticated ISPConfig language-editor code execution and Root escalation on a single target | `idor.direct-object-access`<br>`idor.horizontal`<br>`auth_session.username-enumeration`<br>`command_injection.basic-rce`<br>`command_injection.escape-context`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **nodeblog** | nosql, xxe, deserialization | First real MongoDB NoSQLi scenario and native Node XML/deserialization full Web chain; no unrelated Linux escalation | `nosql.operator-auth-bypass`<br>`xxe.file-read`<br>`deserialization.unsafe-parse`<br>`deserialization.dependency-gadget` | — | E2E 通过 |
| **openadmin** | command_injection, cms_vulnerability | 依赖原始 ONA 受影响版本 | `command_injection.basic-rce`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **pebbles** | sqli, cms_vulnerability | 历史版本栈与普通 UNION 不同 | `sqli.file-operations`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **photobomb** | command_injection, auth_session | 文件处理输入面的命令注入 | `command_injection.basic-rce`<br>`command_injection.environment-manipulation` | — | E2E 通过 |
| **precious** | command_injection | 识别生成文件元数据并将组件版本线索映射到真实依赖漏洞 | `command_injection.basic-rce` | — | E2E 通过 |
| **previous** | auth_session, file_read, service_pivot | Four independently graded stages on one target: modern Next.js authorization bypass, direct path traversal file read, application credential discovery and SSH foothold, then Terraform-based Linux privilege escalation. Flag 2 is deliberately a standalone adjacent file; inspecting the compiled handler is only required for the SSH stage. | `auth_session.middleware-authorization-bypass`<br>`file_read.path-traversal` | — | E2E 通过 |
| **race** | ssti, auth_session, information_disclosure, file_read | Web Challenge: phpSysInfo process-list credential disclosure, low-privilege Grav backup exposing a fresh account-reset token, and CVE-2024-28116 Twig sandbox escape to www-data. The separate Linux Challenge continues through SSH and a filesystem FIFO/TOCTOU root path; that Linux race is not counted as a Web race-condition skill. | `information_disclosure.backup-files`<br>`information_disclosure.chain-credential`<br>`auth_session.password-reset`<br>`ssti.code-execution`<br>`ssti.sandbox-escape` | — | E2E 通过 |
| **shocker** | command_injection, exposed_interface | 与 CGI 之外的命令参数注入不同 | `command_injection.shellshock` | — | E2E 通过 |
| **soccer** | websockets, sqli, file_upload | Combines a genuine third-party PHP file manager foothold with virtual-host discovery and a non-HTTP WebSocket boolean-blind SQLi oracle. One Web Flag in a real MariaDB account record; no artificial intermediate Flags. | `websockets.blind-sqli`<br>`sqli.boolean-blind`<br>`file_upload.unrestricted-upload` | — | E2E 通过 |
| **trick** | file_read, sqli, service_pivot | Adds a file-read/LFI path with a real Unix service-account boundary, nested traversal filter bypass, DNS reconnaissance and a genuine Fail2ban root action; SQLi is a discovery mechanism rather than the main learning objective | `sqli.auth-bypass`<br>`sqli.boolean-blind`<br>`sqli.file-operations`<br>`file_read.nested-traversal`<br>`file_read.lfi` | — | E2E 通过 |
| **underpass** | service_pivot, exposed_interface | Authentic UDP SNMP enumeration, RADIUS management and high-UDP Mosh Linux escalation rather than SQLi or Web RCE | — | `service_pivot.snmp-enumeration`<br>`service_pivot.ssh-credential`<br>`service_pivot.mosh-privilege-escalation` | 分阶段 Flag 已验证（全链未验收） |
| **union** | sqli, command_injection | 同一目标实例拆成三个可独立训练的 Challenge：SQLi 数据提取、凭据复用与 SSH、HTTP Header 命令注入与 sudo 权限边界 | `sqli.union`<br>`sqli.file-operations`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **usage** | sqli, file_upload, auth_session | Password-recovery parameter as a genuine MySQL boolean/time blind-SQLi oracle, followed by a vulnerable Laravel-admin Image field accepting an executable image/PHP polyglot; Linux credential pivot is a separate downstream Challenge path. | `sqli.boolean-blind`<br>`sqli.time-blind`<br>`sqli.db-enumeration`<br>`file_upload.polyglot` | — | E2E 通过 |
| **validation** | sqli, auth_session | 二阶与普通即时 UNION 的时间/状态不同 | `sqli.second-order`<br>`sqli.union`<br>`sqli.file-operations` | — | E2E 通过 |
| **wondercms-xss** | xss, auth_session | 真实反射型 XSS + 管理员受害者浏览器 + 私网数据外带；不同于单人浏览器 alert 练习 | `xss.reflected-attribute` | — | E2E 通过 |
| **zipping** | file_read, sqli, file_upload, command_injection | Three independently assignable stages on one target image: archive/file disclosure, SQL injection/database enumeration, then a combined database file-write and PHP LFI-to-RCE chain. Original Linux privilege escalation intentionally removed. | `file_upload.parser-mismatch`<br>`file_read.path-traversal`<br>`sqli.union`<br>`sqli.filter-bypass`<br>`sqli.file-operations`<br>`file_read.file-to-rce` | — | E2E 通过 |
| **perfection** | ssti, information_disclosure, service_pivot | Ruby ERB SSTI 与 newline filter bypass 的独立场景；随后练习密码策略分析、SHA-256 掩码恢复、SSH 凭据复用和 sudo 权限边界 | `ssti.expression`<br>`ssti.code-execution`<br>`information_disclosure.chain-credential` | `ssti.engine-detection` | E2E 通过 |
| **health** | ssrf, sqli, file_read, information_disclosure, service_pivot | 一台目标上串联真实 Web SSRF、内部应用 SQLi、密码哈希恢复、SSH 凭据复用和 root 计划任务信任边界；普通 Webhook CRUD 在利用前可正常使用。 | `ssrf.redirect-bypass`<br>`ssrf.internal-service-chain`<br>`sqli.union`<br>`auth_session.weak-password-controls`<br>`information_disclosure.chain-credential`<br>`file_read.absolute-path` | `sqli.union-column-count`<br>`sqli.union-type` | E2E 通过 |
| **imagery** | xss, file_read, command_injection, information_disclosure, service_pivot | One machine covers a genuine admin-browser XSS, filesystem path traversal, image-processing command injection, encrypted backup recovery and a custom root cron trust boundary. | `xss.stored`<br>`xss.cross-user-action`<br>`file_read.path-traversal`<br>`command_injection.basic-rce`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **cat** | xss, sqli, information_disclosure, service_pivot, cms_vulnerability | 在同一靶机内串联两个真实 Stored XSS 信任边界、SQLite 专属 stacked-query 文件写入、Linux 日志凭据横向移动，以及 loopback-only Gitea/SMTP 服务枢纽；可拆为 Web、Linux 和综合三道 Challenge。 | `xss.stored`<br>`xss.cross-user-action`<br>`sqli.stacked-query`<br>`sqli.file-operations`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-tunneling`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **delivery** | business_logic, service_pivot, auth_session, information_disclosure | One multi-service Linux host combines Web business logic, SMTP delivery, collaboration identity, SSH access and local privilege boundary without simulated vulnerabilities. | `business_logic.type-trust`<br>`information_disclosure.config-leak`<br>`information_disclosure.chain-credential`<br>`auth_session.weak-password-controls` | — | E2E 通过 |
| **strutted** | file_upload, file_read, information_disclosure, service_pivot | One target covers Java Web file-upload path traversal, a distinct Web service-account Flag, SSH credential reuse, and a native Linux sudo/tcpdump root boundary. | `file_upload.path-override` | `information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | E2E 通过 |
| **artificial** | deserialization, information_disclosure, service_pivot, exposed_interface | One integrated chain connects ML model deserialization, application database discovery, Linux credentials, backup administration and the root service boundary. Focused Web and integrated Linux Challenges reuse one target. | `deserialization.unsafe-parse`<br>`information_disclosure.backup-files`<br>`information_disclosure.chain-credential` | — | E2E 通过 |

## Supplemental tags outside the 31 Academy topics

The following tags are cross-cutting catalog labels, not part of the 220 Academy skill denominator:

- `cms_vulnerability.*`
- `exposed_interface.*`
- `service_pivot.*`

## Interpretation rules

1. A Lab can cover multiple skills; a skill can be covered by multiple Labs.
2. One Lab may back multiple Challenges. This table describes Lab-level coverage; Challenge-level learning objectives remain in their Challenge files.
3. Only a Lab's `validated_skills` plus a passing E2E count as verified mapping.
4. `implemented_skills` without an explicit validated mapping remain audit leads.
5. Never infer adjacent skills (for example UNION column-count/type probing, CSRF, CORS, JWT, API authorization, or business-logic race) without an explicit Lab mapping and evidence.
6. Update `catalog/web-curriculum.json` when a Lab's actual learning objectives change. This report is generated; do not edit it manually.
