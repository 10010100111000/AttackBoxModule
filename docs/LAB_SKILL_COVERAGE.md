# Lab-centric Web Skill Coverage

<!-- GENERATED FILE: edit the source JSON, then run scripts/generate_lab_skill_coverage.py -->

**Snapshot:** 2026-12-10  
**Source of truth:** `catalog/web-curriculum.json` and `catalog/web-competencies.json`

本文以 **Lab 为统计单位**：打开一台 Lab，即可查看它明确考察的细分技能、仅实现但未专项映射的技能，以及对应的 E2E 状态。不要把“技术在攻击链中出现”自动等同于独立考察点。

## Overall coverage

- **70** Labs in the current catalog: **68 Web Labs** and **2 non-Web/service Labs**.
- **65 / 68** Web Labs declare `validated_skills`; **3** Web Labs have no granular validated-skill mapping recorded.
- Non-Web/service Labs are intentionally excluded from the 31-topic Web Academy mapping audit.
- **90 / 222** Academy granular skills map to at least one Lab with a passing scoped E2E (full-chain or independently verified stages).
- **200** passing Lab-to-skill mappings across those 90 skills.
- **26 / 31** Academy topics currently have at least one verified skill mapping.
- `implemented_skills` not present in `validated_skills` are shown separately and are not counted as verified coverage.
- E2E success validates the Lab's declared scope, which may be a complete chain or independently verified stages. It does not prove every possible skill variant or Worker deployment.

## Coverage by Academy topic

| Topic | Verified skills | Labs containing verified skills |
|---|---:|---|
| SQL injection (`sqli`) | 12 / 15 | `cat`、`cronos`、`gavel`、`goodgames`、`health`、`intense`、`pebbles`、`shared`、`soccer`、`trick`、`union`、`usage`、`validation`、`yummy`、`zipping` |
| Authentication vulnerabilities (`auth_session`) | 5 / 10 | `base`、`environment`、`facts`、`intense`、`nocturnal`、`previous`、`previse`、`race`、`soulmate` |
| Path traversal (`file_read`) | 7 / 9 | `alert`、`caption`、`code`、`forge`、`guardian`、`imagery`、`inject`、`intense`、`overgraph`、`pollution`、`previous`、`titanic`、`trick`、`yummy`、`zipping` |
| OS command injection (`command_injection`) | 5 / 7 | `caption`、`cronos`、`down`、`environment`、`htb-headless`、`imagery`、`inject`、`nocturnal`、`oouch`、`openadmin`、`photobomb`、`precious`、`previse`、`sau`、`shocker`、`union` |
| Business logic vulnerabilities (`business_logic`) | 1 / 6 | `delivery` |
| Information disclosure (`information_disclosure`) | 4 / 7 | `artificial`、`boardlight`、`caption`、`cat`、`code`、`codeparttwo`、`codify`、`delivery`、`devvortex`、`dog`、`environment`、`era`、`facts`、`forgot`、`guardian`、`hacknet`、`health`、`nocturnal`、`oouch`、`outbound`、`perfection`、`previse`、`principal`、`race`、`shared`、`soulmate`、`titanic` |
| Access control (`idor`) | 4 / 7 | `cap`、`era`、`facts`、`guardian`、`ledger`、`nocturnal` |
| File upload vulnerabilities (`file_upload`) | 5 / 8 | `base`、`environment`、`nibbles`、`soccer`、`soulmate`、`usage`、`zipping` |
| Race conditions (`race_conditions`) | 0 / 6 | — |
| Server-side request forgery (SSRF) (`ssrf`) | 5 / 9 | `caption`、`down`、`editorial`、`forge`、`health`、`overgraph`、`sau` |
| XML external entity injection (XXE) (`xxe`) | 3 / 7 | `bountyhunter`、`nodeblog`、`pollution` |
| NoSQL injection (`nosql`) | 1 / 6 | `nodeblog`、`overgraph` |
| API testing (`api_testing`) | 1 / 7 | `facts` |
| Web cache deception (`cache_deception`) | 2 / 5 | `forgot` |
| Cross-site scripting (XSS) (`xss`) | 7 / 12 | `alert`、`caption`、`cat`、`cursed-stale-policy`、`django-debug-xss`、`guardian`、`htb-headless`、`imagery`、`overgraph`、`wondercms-xss` |
| Cross-site request forgery (CSRF) (`csrf`) | 2 / 8 | `guardian`、`oouch`、`overgraph` |
| Cross-origin resource sharing (CORS) (`cors`) | 0 / 5 | — |
| Clickjacking (`clickjacking`) | 0 / 4 | — |
| DOM-based vulnerabilities (`dom_vulnerabilities`) | 2 / 8 | `overgraph` |
| WebSockets (`websockets`) | 1 / 5 | `soccer` |
| Insecure deserialization (`deserialization`) | 3 / 7 | `artificial`、`hacknet`、`nodeblog`、`outbound` |
| Web LLM attacks (`web_llm`) | 0 / 6 | — |
| GraphQL API vulnerabilities (`graphql`) | 2 / 6 | `overgraph` |
| Server-side template injection (`ssti`) | 4 / 6 | `bike`、`goodgames`、`hacknet`、`perfection`、`race` |
| Web cache poisoning (`cache_poisoning`) | 2 / 6 | `caption` |
| HTTP Host header attacks (`http_host`) | 3 / 5 | `boardlight`、`forgot` |
| HTTP request smuggling (`request_smuggling`) | 1 / 9 | `caption` |
| OAuth authentication (`oauth`) | 4 / 6 | `oouch` |
| JWT attacks (`jwt`) | 2 / 7 | `principal`、`yummy` |
| Prototype pollution (`prototype_pollution`) | 2 / 7 | `pollution` |
| Essential skills (`essential_skills`) | 0 / 6 | — |

## Lab-to-skill matrix

**Validated skills** are taken from each Lab's `validated_skills`. **Implemented but not individually mapped** are present in `implemented_skills` but absent from `validated_skills`; they are audit leads, not verified coverage.

| Lab | Category | Learning focus | Validated skill IDs | Implemented, not individually mapped | E2E |
|---|---|---|---|---|---|
| **alert** | xss, file_read, auth_session | Stored XSS and loopback-only administrator browser capability with real filesystem traversal; distinct from reflected WonderCMS | `xss.stored`<br>`xss.cross-user-action`<br>`file_read.path-traversal` | — | E2E 通过 |
| **artificial** | deserialization, information_disclosure, jwt, service_pivot | 真实 HDF5 反序列化与备份管理平台的 JWT、快照恢复和命令执行边界 | `deserialization.unsafe-parse`<br>`information_disclosure.backup-files`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **base** | auth_session, file_upload | PHP type juggling, file upload execution, credential reuse and sudo GTFOBins privilege escalation | `auth_session.login-bypass`<br>`file_upload.unrestricted-upload` | — | E2E 通过 |
| **bashed** | exposed_interface | 主要训练 Web 暴露入口，而非普通命令注入表单 | `exposed_interface.webshell-discovery` | — | E2E 通过 |
| **bike** | ssti | 需要补原版 Handlebars 利用的独立验收 | `ssti.object-access` | — | E2E 通过 |
| **boardlight** | cms_vulnerability, http_host, auth_session, information_disclosure, service_pivot | Website CMS code injection plus honest normal web business workflows, credential reuse, SSH and local permissions in one target | `http_host.host-recon`<br>`exposed_interface.default-credentials`<br>`cms_vulnerability.dolibarr-website-code-injection`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **bountyhunter** | xxe | 与反序列化不同，不以 eval 当反序列化覆盖 | `xxe.file-read` | — | E2E 通过 |
| **cap** | idor, auth_session | IDOR 对象授权场景 | `idor.direct-object-access` | — | E2E 通过 |
| **caption** | http_protocol, xss, ssrf, file_read, command_injection, service_pivot, information_disclosure | A single connected hard machine teaches cross-user cache poisoning and browser-side XSS, HTTP/2 cleartext request tunneling, SSRF to an internal file service, encoded path traversal, SSH pivoting, and a real Thrift command-injection privilege boundary. | `cache_poisoning.unkeyed-headers`<br>`cache_poisoning.cross-user-poison`<br>`xss.blind`<br>`request_smuggling.request-tunneling`<br>`ssrf.internal-service-chain`<br>`file_read.path-traversal`<br>`command_injection.escape-context`<br>`service_pivot.ssh-tunneling`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **cat** | xss, sqli, information_disclosure, service_pivot | 把 Stored XSS、SQLite 多语句文件写入、日志凭据泄露与真实内部 Gitea 漏洞串成单靶机连续链 | `xss.stored`<br>`xss.cross-user-action`<br>`sqli.stacked-query`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **chemistry** | command_injection, file_read, service_pivot, information_disclosure | One machine links a real scientific file parser vulnerability, credential recovery, SSH pivoting, local port forwarding and a separate internal static-file traversal boundary. | — | — | E2E 通过 |
| **code** | exposed_interface, information_disclosure, file_read, service_pivot | Authentic editor account/snippet business features with Python execution, SQLAlchemy model exposure and a real Go backup program rather than mock Web endpoints | `file_read.path-traversal`<br>`file_read.nested-traversal`<br>`file_read.prefix-validation`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **codeparttwo** | exposed_interface, information_disclosure, service_pivot | Adds an explicit Web execution checkpoint before the original User and Root boundaries. Three progressively cumulative Challenges reuse one real application and one container; Root is retrieved through authentic backup semantics rather than a fake API or forced root shell. | `sandbox_escape.js2py-interpreter-bridge`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential`<br>`service_pivot.npbackup-snapshot-read` | — | E2E 通过 |
| **codify** | exposed_interface, information_disclosure, service_pivot | A JavaScript runtime sandbox boundary distinct from SSTI, generic command injection and container escape, followed by offline bcrypt recovery, SSH credential pivot and a Bash glob / process-argument trust-boundary escalation. | `sandbox_escape.vm2-js-runtime`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **conversor** | file_upload, file_read, command_injection, service_pivot | 真实 XSLT/文件写入、cron Web 执行、SQLite 凭据恢复、SSH 与 needrestart Root 提权的连续链 | — | `file_upload.path-override` | E2E 通过 |
| **cronos** | sqli, command_injection, service_pivot | Real DNS/VHost reconnaissance, PHP/MySQL authentication injection, network diagnostic execution, and root cron writable-script privilege escalation in a single Linux container; four independent Flag checkpoints and five reusable Challenges. | `sqli.auth-bypass`<br>`command_injection.basic-rce` | `command_injection.argument-injection` | E2E 通过 |
| **cursed-stale-policy** | xss, http_protocol | 不将存在 CSP 代码当成功绕过 | `xss.stored`<br>`xss.csp-bypass`<br>`xss.blind`<br>`xss.cross-user-action` | — | E2E 通过 |
| **delivery** | business_logic, information_disclosure, service_pivot, auth_session | 以真实业务邮件投递和工单线程暴露为核心，而非单一 CVE；练习身份信任、邮件与 Linux 凭据边界 | `business_logic.workflow-bypass`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **devvortex** | cms_vulnerability, auth_session | CMS version fingerprinting, unauthenticated configuration disclosure and authenticated template modification | `information_disclosure.config-leak`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **django-debug-xss** | xss | Contrasts WonderCMS attribute-context admin-session XSS by exercising a framework technical-500 error-page XSS inside an authenticated editorial browser | `xss.reflected` | — | E2E 通过 |
| **dog** | cms_vulnerability, information_disclosure, service_pivot | Real Backdrop CMS pet blog with native content, search and account management; historical HTTP Git configuration disclosure, native CMS administrator module installation, Linux SSH user and sudo Bee privilege boundary validated. | `information_disclosure.config-leak`<br>`cms_vulnerability.plugin-rce`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **down** | ssrf, information_disclosure, command_injection, service_pivot | Single original Down Web-to-root chain with four distinct graded objectives: curl local-file read (Flag01), www-data native netcat argument injection (Flag02), upstream PSWM credential recovery and real SSH aleks (User), then native sudo root (Root). One Lab image is reused by five Challenges; Web flags share UID and are not artificially locked; SSH and Root Flags enforce real Unix access boundaries. | `ssrf.basic`<br>`ssrf.blacklist-bypass`<br>`command_injection.argument-injection`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **editorial** | ssrf | 与 URL 校验绕过或 Blind SSRF 不同 | `ssrf.basic`<br>`ssrf.internal-enumeration` | — | E2E 通过 |
| **environment** | auth_session, file_upload, information_disclosure, command_injection | A progressive three-Flag path combines Web authentication, real package upload validation, credential recovery, SSH foothold and Linux environment-variable privilege escalation. | `auth_session.login-bypass`<br>`file_upload.polyglot`<br>`file_upload.extension-bypass`<br>`information_disclosure.chain-credential`<br>`command_injection.environment-manipulation` | — | E2E 通过 |
| **era** | idor, auth_session, information_disclosure, service_pivot | Real PHP/SQLite file IDOR and backup disclosure, account recovery authorization, genuine FTP and SSH2 services, and a group-writable signed ELF executed by root cron. Five distinct Flag targets have stage-specific CI proofs and explicit Challenge locations; avoid claiming one continuous full attack-chain E2E. | `idor.direct-object-access`<br>`information_disclosure.backup-files` | `idor.horizontal`<br>`idor.vertical`<br>`information_disclosure.chain-credential` | E2E 通过 |
| **facts** | api_testing, auth_session, idor, information_disclosure, cms_vulnerability, service_pivot | 在真实 CMS Mass Assignment、受保护的配置凭据读取、S3 对象枚举、SSH 私钥离线口令恢复与 Facter 特权扩展机制之间建立可验证的阶段链；同一 Linux Docker 目标提供三个真实 Flag 和七道阶段问答，不涉及容器逃逸。 | `api_testing.mass-assignment`<br>`auth_session.password-change`<br>`idor.vertical`<br>`information_disclosure.config-leak`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **forge** | ssrf, file_read, information_disclosure | Four independently completable learning stages: SSRF and internal vhost access; protocol pivot and FTP file read; SSH key-based foothold; Python debugger privilege escalation. Five Challenges share one target image, and the Web learner can stop after the SSRF Flag without completing FTP, SSH or Root. | `ssrf.redirect-bypass`<br>`ssrf.internal-service-chain`<br>`file_read.path-traversal` | — | E2E 通过 |
| **forgot** | http_host, cache_deception, information_disclosure, service_pivot | A connected Host-header and password-reset flow leading to Web Cache Deception, cross-user authenticated response disclosure, credential reuse and a genuine Web-to-SSH-to-root chain. This is cache deception, not Caption's unkeyed-header cache poisoning. | `http_host.password-reset-poisoning`<br>`http_host.cache-interaction`<br>`cache_deception.sensitive-response`<br>`cache_deception.multi-user`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **funnel** | service_pivot | Network Services / Service Pivot only: anonymous FTP discovery, credential recovery, SSH access, local port forwarding and loopback-only PostgreSQL access. It is intentionally outside the 31-topic Web Academy taxonomy. | — | `service_pivot.ftp-discovery`<br>`service_pivot.ssh-tunneling`<br>`service_pivot.db-service` | E2E 通过 |
| **gavel** | sqli, information_disclosure, exposed_interface, service_pivot | One coherent PHP-to-root chain combines a non-obvious PDO emulated-prepare SQLi, real dynamic PHP function creation, a local-user pivot, and native Unix-socket peer-credential/protocol analysis with a PHP CLI configuration trust-boundary flaw. Four cumulative Challenges share one target. | `sqli.where-hidden`<br>`sqli.db-enumeration` | `exposed_interface.admin-console`<br>`service_pivot.db-service` | E2E 通过 |
| **goodgames** | sqli, ssti, auth_session | Combines authentication SQLi with a distinct stored server-side template sink and keeps the final scope at the unprivileged Web account | `sqli.auth-bypass`<br>`ssti.object-access` | — | E2E 通过 |
| **guardian** | idor, information_disclosure, xss, csrf, file_read, service_pivot | A complete Web-to-Linux progression across business-object authorization, source and credential disclosure, offline password recovery, real browser session theft, same-site CSRF, PHP include abuse, SSH authentication and two distinct Linux privilege boundaries. All seven exact Flags are retrieved by one independent non-root player. | `idor.direct-object-access`<br>`information_disclosure.chain-credential`<br>`xss.stored`<br>`csrf.xss-combination`<br>`file_read.wrapper-abuse`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **hacknet** | ssti, deserialization, cache_poisoning, information_disclosure, service_pivot | 同一社交网络应用串联模板注入、缓存反序列化、密钥口令恢复与历史数据库快照取证 | `ssti.code-execution`<br>`deserialization.unsafe-parse`<br>`information_disclosure.backup-files` | — | E2E 通过 |
| **health** | ssrf, sqli, information_disclosure, service_pivot | 将 SSRF 与真实内部 Git 服务 SQLi、凭据恢复及 Root 计划任务数据边界组合 | `ssrf.redirect-bypass`<br>`sqli.union`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **htb-headless** | xss, command_injection | Adds blind XSS with a real cross-user browser reviewer, browser-session trust boundary, command injection, and a distinct sudo relative-path privilege escalation. User and Root goals are separate Challenges over one target image. | `xss.blind`<br>`xss.cross-user-action`<br>`command_injection.basic-rce`<br>`command_injection.argument-injection` | — | E2E 通过 |
| **imagery** | xss, file_read, command_injection, service_pivot | 将浏览器受害者、路径遍历、图像处理命令注入和本地计划任务串联在单目标中 | `xss.stored`<br>`file_read.path-traversal`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **inject** | file_read, command_injection | File disclosure as dependency reconnaissance followed by a genuine Java/Spring SpEL remote-code-execution vulnerability. One Web objective; no unrelated SSH or Linux privilege escalation. | `file_read.path-traversal`<br>`file_read.lfi`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **intense** | sqli, auth_session, file_read | Combines SQL error-based extraction and conditional-error blind inference with a separate cryptographic session-forgery step and final authenticated file read in one coherent Web application | `sqli.error-based`<br>`sqli.conditional-error`<br>`auth_session.login-bypass`<br>`file_read.path-traversal` | — | E2E 通过 |
| **ledger** | idor, business_logic | A realistic invoice and inventory workflow with three distinct object/tenant and role authorization failures, all exercised through normal business pages and persistent records. | `idor.horizontal`<br>`idor.tenant-boundary`<br>`idor.vertical` | — | E2E 通过 |
| **nibbles** | file_upload, cms_vulnerability | 与 Base 的无限制上传处于不同授权边界 | `file_upload.unrestricted-upload`<br>`cms_vulnerability.plugin-rce` | — | E2E 通过 |
| **nocturnal** | idor, auth_session, command_injection, information_disclosure, service_pivot | Four independently graded stages from Web broken object authorization and username enumeration through command injection, Linux credential reuse and SSH, then authenticated ISPConfig language-editor code execution and Root escalation on a single target | `idor.direct-object-access`<br>`idor.horizontal`<br>`auth_session.username-enumeration`<br>`command_injection.basic-rce`<br>`command_injection.escape-context`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **nodeblog** | nosql, xxe, deserialization | First real MongoDB NoSQLi scenario and native Node XML/deserialization full Web chain; no unrelated Linux escalation | `nosql.operator-auth-bypass`<br>`xxe.file-read`<br>`deserialization.unsafe-parse`<br>`deserialization.dependency-gadget` | — | E2E 通过 |
| **oouch** | oauth, csrf, information_disclosure, service_pivot, command_injection | 将两个真实 OAuth CSRF 信任缺陷、OAuth 资源接口中的 SSH 私钥泄露、双身份 SSH 跳转、uWSGI Unix Socket 权限边界和 root-owned D-Bus Shell 注入串成一条可验证的权限链；与普通单点 OAuth 登录绕过题不同，重点是账户关联、授权确认、凭据暴露和本机 IPC 的连续信任边界。 | `oauth.auth-code-flow`<br>`oauth.account-linking`<br>`oauth.state-csrf`<br>`oauth.redirect-uri`<br>`csrf.no-defenses`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **openadmin** | command_injection, cms_vulnerability | 真实旧版 PHP 应用的 xajax 命令注入、数据库配置凭据复用、SSH 横向移动、SSH 本地端口转发、内部应用信任边界、SSH 私钥与 sudo 交互式编辑器提权 | `command_injection.basic-rce`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **outbound** | deserialization, information_disclosure, service_pivot | 把 Webmail Session、邮件协议与 Linux sudo 文件权限漏洞串成真实四阶段攻击链 | `deserialization.magic-methods`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **overgraph** | graphql, nosql, xss, csrf, dom_vulnerabilities, ssrf, file_read, service_pivot | A connected hard Web-to-Linux scenario covering GraphQL introspection and resolver authorization, NoSQL operator semantics, browser-origin boundaries, AngularJS CSTI, media-parser SSRF/local file disclosure, SSH pivoting and a native memory-corruption boundary. | `graphql.introspection`<br>`graphql.idor`<br>`nosql.operator-auth-bypass`<br>`xss.client-template`<br>`dom_vulnerabilities.client-template`<br>`csrf.xss-combination`<br>`dom_vulnerabilities.open-redirect`<br>`ssrf.basic`<br>`file_read.wrapper-abuse` | — | E2E 通过 |
| **pebbles** | sqli, cms_vulnerability | 历史版本栈与普通 UNION 不同 | `sqli.file-operations`<br>`cms_vulnerability.versioned-cve` | — | E2E 通过 |
| **perfection** | ssti, information_disclosure, service_pivot | Ruby ERB SSTI 与 newline filter bypass 的独立场景；随后练习密码策略分析、SHA-256 掩码恢复、SSH 凭据复用和 sudo 权限边界 | `ssti.expression`<br>`ssti.code-execution`<br>`information_disclosure.chain-credential` | `ssti.engine-detection` | E2E 通过 |
| **photobomb** | command_injection, auth_session | 文件处理输入面的命令注入 | `command_injection.basic-rce`<br>`command_injection.environment-manipulation` | — | E2E 通过 |
| **pollution** | xxe, file_read, prototype_pollution, auth_session, service_pivot | Combines blind OOB XXE, offline recovery of an Apache APR1 credential, Redis Session tampering, PHP Filter Chain, a real FastCGI Pool identity boundary and a Node.js server-side child_process Gadget in one connected business scenario. | `xxe.file-read`<br>`xxe.parameter-entity`<br>`xxe.blind-oob`<br>`file_read.lfi`<br>`file_read.wrapper-abuse`<br>`prototype_pollution.json-source`<br>`prototype_pollution.server-side`<br>`service_pivot.fastcgi-pool` | — | E2E 通过 |
| **precious** | command_injection | 识别生成文件元数据并将组件版本线索映射到真实依赖漏洞 | `command_injection.basic-rce` | — | E2E 通过 |
| **previous** | auth_session, file_read, service_pivot | Four independently graded stages on one target: modern Next.js authorization bypass, direct path traversal file read, application credential discovery and SSH foothold, then Terraform-based Linux privilege escalation. Flag 2 is deliberately a standalone adjacent file; inspecting the compiled handler is only required for the SSH stage. | `auth_session.middleware-authorization-bypass`<br>`file_read.path-traversal` | — | E2E 通过 |
| **principal** | auth_session, information_disclosure, service_pivot | A connected Web-to-Linux trust chain: nested JWE signature-validation failure, API configuration disclosure, cross-service credential reuse, Linux group/file permissions, and SSH user-certificate authority abuse | `jwt.claim-validation`<br>`jwt.nested-signature-validation`<br>`information_disclosure.chain-credential` | — | E2E 通过 |
| **race** | ssti, auth_session, information_disclosure, file_read | Web Challenge: phpSysInfo process-list credential disclosure, low-privilege Grav backup exposing a fresh account-reset token, and CVE-2024-28116 Twig sandbox escape to www-data. The separate Linux Challenge continues through SSH and a filesystem FIFO/TOCTOU root path; that Linux race is not counted as a Web race-condition skill. | `information_disclosure.backup-files`<br>`information_disclosure.chain-credential`<br>`auth_session.password-reset`<br>`ssti.code-execution`<br>`ssti.sandbox-escape` | — | E2E 通过 |
| **sau** | ssrf, command_injection | A focused Web-to-Linux user foothold that demonstrates server-side loopback access followed by a genuine application-level command injection, without adding an artificial Root stage | `ssrf.basic`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **shared** | sqli, information_disclosure, service_pivot | Combines a real Cookie-based UNION SQLi with offline credential recovery, a scheduled cross-user IPython startup boundary, and a Debian-specific Redis Lua sandbox escape. It is not a boolean-blind SQLi scenario. | `sqli.union`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential`<br>`service_pivot.ssh-tunneling`<br>`service_pivot.db-service`<br>`sandbox_escape.redis-lua-cve` | — | E2E 通过 |
| **shocker** | command_injection, exposed_interface | 与 CGI 之外的命令参数注入不同 | `command_injection.shellshock` | — | E2E 通过 |
| **soccer** | websockets, sqli, file_upload | Combines a genuine third-party PHP file manager foothold with virtual-host discovery and a non-HTTP WebSocket boolean-blind SQLi oracle. One Web Flag in a real MariaDB account record; no artificial intermediate Flags. | `websockets.blind-sqli`<br>`sqli.boolean-blind`<br>`file_upload.unrestricted-upload` | — | E2E 通过 |
| **soulmate** | auth_session, file_upload, information_disclosure, service_pivot | 真实文件传输管理服务与 Web 应用共享宿主文件系统的边界：认证绕过、VFS 映射、PHP 上传、服务配置凭据复用、SSH 隧道与 Erlang SSH 预认证 RCE。 | `auth_session.login-bypass`<br>`file_upload.put-method`<br>`information_disclosure.config-leak`<br>`information_disclosure.chain-credential`<br>`service_pivot.ssh-credential` | — | E2E 通过 |
| **strutted** | file_upload, service_pivot, command_injection | 真实 Struts 文件上传漏洞与 sudo tcpdump 权限边界；目前按分阶段验证记录，不把独立阶段冒称完整链 | — | `file_upload.path-override`<br>`service_pivot.ssh-credential` | E2E 已配置 |
| **titanic** | file_read, information_disclosure, service_pivot | Four progressive objectives: absolute-path traversal into a sensitive business archive; live SQLite credential extraction and Gitea PBKDF2 recovery; authenticated private repository access and cross-service credential reuse; SSH user access; AppImage dynamic-library search-path privilege escalation. | `file_read.absolute-path`<br>`information_disclosure.chain-credential`<br>`information_disclosure.authenticated-private-resource` | — | E2E 通过 |
| **trick** | file_read, sqli, service_pivot | Adds a file-read/LFI path with a real Unix service-account boundary, nested traversal filter bypass, DNS reconnaissance and a genuine Fail2ban root action; SQLi is a discovery mechanism rather than the main learning objective | `sqli.auth-bypass`<br>`sqli.boolean-blind`<br>`sqli.file-operations`<br>`file_read.nested-traversal`<br>`file_read.lfi` | — | E2E 通过 |
| **underpass** | service_pivot, exposed_interface | Authentic UDP SNMP enumeration, RADIUS management and high-UDP Mosh Linux escalation rather than SQLi or Web RCE | — | `service_pivot.snmp-enumeration`<br>`service_pivot.ssh-credential`<br>`service_pivot.mosh-privilege-escalation` | 分阶段 Flag 已验证（全链未验收） |
| **union** | sqli, command_injection | 同一目标实例拆成三个可独立训练的 Challenge：SQLi 数据提取、凭据复用与 SSH、HTTP Header 命令注入与 sudo 权限边界 | `sqli.union`<br>`sqli.file-operations`<br>`command_injection.basic-rce` | — | E2E 通过 |
| **usage** | sqli, file_upload, auth_session | Password-recovery parameter as a genuine MySQL boolean/time blind-SQLi oracle, followed by a vulnerable Laravel-admin Image field accepting an executable image/PHP polyglot; Linux credential pivot is a separate downstream Challenge path. | `sqli.boolean-blind`<br>`sqli.time-blind`<br>`sqli.db-enumeration`<br>`file_upload.polyglot` | — | E2E 通过 |
| **validation** | sqli, auth_session | 二阶与普通即时 UNION 的时间/状态不同 | `sqli.second-order`<br>`sqli.union`<br>`sqli.file-operations` | — | E2E 通过 |
| **wondercms-xss** | xss, auth_session | 真实反射型 XSS + 管理员受害者浏览器 + 私网数据外带；不同于单人浏览器 alert 练习 | `xss.reflected-attribute` | — | E2E 通过 |
| **yummy** | jwt, file_read, sqli, information_disclosure, auth_session | Combines authenticated file disclosure, asymmetric JWT key weakness, stacked SQLi and database file operations with a real Linux service-identity chain. Cron scheduling is not Web Race Conditions coverage. | `file_read.path-traversal`<br>`sqli.file-operations`<br>`sqli.stacked-query`<br>`jwt.claim-validation` | — | E2E 通过 |
| **zipping** | file_read, sqli, file_upload, command_injection | Three independently assignable stages on one target image: archive/file disclosure, SQL injection/database enumeration, then a combined database file-write and PHP LFI-to-RCE chain. Original Linux privilege escalation intentionally removed. | `file_upload.parser-mismatch`<br>`file_read.path-traversal`<br>`sqli.union`<br>`sqli.filter-bypass`<br>`sqli.file-operations`<br>`file_read.file-to-rce` | — | E2E 通过 |
| **previse** | auth_session, information_disclosure, command_injection, essential_skills, service_pivot | Beginner Web-to-Host progression with five independent Flags and seven short factual Quizzes. Teaches HTTP response handling, authentication boundary, backup/config disclosure, PHP command execution and credential chaining; Linux User/Root remain separate cumulative Challenges. | `auth_session.login-bypass`<br>`information_disclosure.backup-files`<br>`information_disclosure.config-leak`<br>`information_disclosure.chain-credential`<br>`command_injection.basic-rce`<br>`service_pivot.ssh-credential` | `essential_skills.http-recon`<br>`essential_skills.proxy-repeater` | E2E 通过 |

## Supplemental tags outside the 31 Academy topics

The following tags are cross-cutting catalog labels, not part of the 222 Academy skill denominator:

- `cms_vulnerability.*`
- `exposed_interface.*`
- `sandbox_escape.*`
- `service_pivot.*`

## Interpretation rules

1. A Lab can cover multiple skills; a skill can be covered by multiple Labs.
2. One Lab may back multiple Challenges. This table describes Lab-level coverage; Challenge-level learning objectives remain in their Challenge files.
3. Only a Lab's `validated_skills` plus a passing E2E count as verified mapping.
4. `implemented_skills` without an explicit validated mapping remain audit leads.
5. Never infer adjacent skills (for example UNION column-count/type probing, CSRF, CORS, JWT, API authorization, or business-logic race) without an explicit Lab mapping and evidence.
6. Update `catalog/web-curriculum.json` when a Lab's actual learning objectives change. This report is generated; do not edit it manually.
