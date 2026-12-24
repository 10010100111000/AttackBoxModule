# TryToPwn Challenge 分类规范

**状态：** 第一阶段采用；分类可随内容方向扩展，不是永久封闭枚举。产品侧规范同步维护于 [AttackBox 内容规范](https://github.com/10010100111000/attackbox/blob/main/docs/challenge-taxonomy.md)，本文作为靶机与 Challenge 制作时的执行约定。

**规范入口：** [新 Lab 的玩家题面与 Writeup 规范](CHALLENGE_AUTHORING.md)；[平台导入目录、Quiz 格式与旧题兼容约定](CHALLENGE_AUTHORING_STANDARD.md)。若旧版写法与新制作标准不同，新建 Challenge 采用前者，解析字段以平台实际代码为准。

## 设计原则

主分类（Category）描述用户想学习的较大方向或能力目标；Tag 则进一步细分到本题实际考核的漏洞、权限机制、协议或技能点。用户先通过主分类找到学习方向，再用更具体的 Tag 缩小范围。**Category 与 Tag 是两个层级，不可互相替代。**

例如，`Web Security` 是 Category，不是 Tag；Web 题不能只贴一个泛化的 `Web` Tag。应根据真实考点选择 `SQLi`、`Path Traversal`、`SSTI`、`SSRF`、`File Upload` 等细分标签。Linux Privilege Escalation 题则可使用 `SUID`、`Sudo`、`Capabilities` 等实际机制 Tag。

- 每个 Challenge 只设置一个主分类。
- 同一个 Lab 可以被多个 Challenge 复用；不同 Challenge 有各自唯一的 Challenge slug、可自由命名的显示名称和主分类，通过同一个 YAML `lab` 字段共享靶机。**Flag 也可以复用**，不要求每道 Challenge 都有独立 Flag。
- 分类以 Challenge 的主要学习目标为准。综合攻击链如果最终目标是 Linux Root，可以归入 Linux Privilege Escalation；其中独立的 Web 攻击目标可以另建 Web Security Challenge。
- 不因为一个 Challenge 使用 Linux/Windows 主机，就自动决定分类；也不因为它包含 Web 入口，就一定归入 Web Security。
- 主分类由内容规划维护。未来出现新的稳定学习方向时可以新增分类，不限制在当前六类。

## 第一阶段主分类

| Category | 主要学习目标 | 内容范围示例 |
|---|---|---|
| Web Security | Web 应用发现、漏洞分析与利用 | SQLi、XSS、SSTI、SSRF、IDOR、文件上传、认证与访问控制 |
| Linux Fundamentals | Linux 主机基础、枚举与初始访问 | 文件系统、权限、进程、服务、SSH、SMB/FTP 等服务枚举与利用 |
| Linux Privilege Escalation | 从低权限 Linux 用户提升到更高权限 | Sudo、SUID、Capabilities、Cron、环境变量、Kernel、TOCTOU |
| Windows Fundamentals | Windows 主机基础、枚举与初始访问 | 用户/组、文件与服务、PowerShell、SMB、RDP、凭据发现 |
| Windows Privilege Escalation | Windows 本地权限提升 | UAC、服务权限、Token、SeImpersonate、计划任务、Kernel |
| Active Directory | Windows 域环境与企业身份基础设施 | 域枚举、Kerberos、ACL、ADCS、Delegation、Trust、横向移动 |

## 分类边界

- **Web Security**：主要目标是发现并利用 Web 应用漏洞，取得 Web 数据、账户或 Web 服务端执行权限。即使底层运行在 Linux，也不因此改归 Linux。
- **Linux Fundamentals**：主要目标是理解 Linux 主机、枚举服务、发现凭据或取得初始用户访问；没有把本地提权作为核心考核目标。
- **Linux Privilege Escalation**：主要目标是从已有低权限立足点突破本地权限边界。若综合靶机包含前置 Web 链，可按最终核心学习目标归类；若 Web 阶段本身也有独立训练价值，可为同一 Lab 增加一个 Web Security Challenge。
- **Windows Fundamentals / Windows Privilege Escalation**：采用与 Linux 对应的边界。
- **Active Directory**：独立于 Windows 本机基础与本地提权，因为域身份、票据、委派、证书服务和横向移动构成独立学习方向。
- 网络服务不是独立主分类。SMB、FTP、SSH、DNS、SNMP、MSSQL 等根据题目的主要目标归入 Web、Linux Fundamentals、Windows Fundamentals 或其他适当方向；必要时用 Tag 表达服务类型。

## Tag 规范：以筛选质量为准

**Web Security 是大分类，不是一个 Tag。** Web Security 分类下的 Tag 应使用业内公认的具体漏洞类型或确实独立考核的技术主题，统一为一套固定显示名称；例如 SQLi 就叫 `SQLi`，XSS 就叫 `XSS`，不使用单独的 `Web` Tag。 不把同一种漏洞拆成多个玩家筛选项，不用 AI 自创的“Browser Security”“Cookie Security”“Browser Automation”之类模糊标签替代具体漏洞。

### 标准来源与边界

- **优先参考**：[PortSwigger Web Security Academy · All topics](https://portswigger.net/web-security/all-topics) 与 [OWASP Web Security Testing Guide（WSTG）](https://wstg.owasp.org/)。前者有面向训练的具体漏洞主题，后者包含有明确测试目标的安全测试条目。
- **辅助参考**：[OWASP Top 10:2025](https://top10.owasp.org/) 是宏观风险分类，例如 Injection 和 Broken Access Control；它不适合直接充当所有靶机的具体 Tag 名称。可在 Writeup 中标明相应 CWE/WSTG/OWASP 参考，但不把它们机械叠加为玩家 Tag。
- **说明**：下表是 **trytopwn 为稳定筛选而选定的显示名称**，参考行业标准术语，并非宣称 OWASP 或 PortSwigger 官方强制采用 `SQLi`、`NoSQLi` 等缩写。
- Web 题目优先选择下面的**漏洞类别/可独立练习的技术类别**；Linux、Windows、AD 题目依照本节非 Web 规范。未来确有新类型，可依据官方或广泛接受的名称扩展，但**不得由 AI 自由起新词**。

### Web Security 分类下的细分 Tag 规范名称（新 Challenge 按此写）

| 唯一显示 Tag | 行业对应的漏洞或训练主题 | 不再另建的同义/细分 Tag |
|---|---|---|
| `SQLi` | SQL Injection | SQL Injection、SQL注入、Blind SQLi、Union SQLi、Time-based SQLi |
| `NoSQLi` | NoSQL Injection | NoSQL Injection、MongoDB Injection |
| `XSS` | Cross-Site Scripting | Cross-Site Scripting、Stored XSS、Reflected XSS、DOM XSS、Blind XSS |
| `CSRF` | Cross-Site Request Forgery | Cross-Site Request Forgery |
| `SSRF` | Server-Side Request Forgery | Server-Side Request Forgery、Blind SSRF |
| `SSTI` | Server-Side Template Injection | Server-Side Template Injection、Template Injection |
| `XXE` | XML External Entity Injection | XXE Injection、XML External Entity |
| `IDOR` | Insecure Direct Object References | BOLA、Insecure Direct Object Reference（本题库统一归 IDOR 筛选） |
| `Open Redirect` | Client-side or server-side redirection to an untrusted destination | Open Redirection、Unvalidated Redirects and Forwards |
| `Mass Assignment` | Mass Assignment Vulnerabilities（服务端将未授权的请求字段批量绑定到对象属性） | Mass Assignment |
| `Path Traversal` | Path Traversal | Directory Traversal、路径遍历 |
| `LFI` | Local File Inclusion | Local File Inclusion（与 Path Traversal 根因/考点不同才另用） |
| `RFI` | Remote File Inclusion | Remote File Inclusion |
| `Command Injection` | OS Command Injection | OS Command Injection、Shell Command Injection |
| `Argument Injection` | Injection of attacker-controlled arguments or options into a program invocation (CWE-88), without requiring shell command separators. | OS Command Argument Injection、Parameter Injection |
| `PHP Code Injection` | PHP application code injection that causes attacker-controlled PHP to be interpreted/executed; use for vulnerabilities such as Dolibarr CVE-2023-30253. | PHP injection、PHP code injection |
| `Expression Language Injection` | Injection of attacker-controlled expressions into an expression-language interpreter (for example, Spring Expression Language / SpEL); use for CWE-917. | Expression Language Injection、SpEL Injection、Spring Expression Language Injection |
| `Eval Injection` | Attacker-controlled input is evaluated as code or an expression by an `eval`-like interpreter; use for CWE-95. | Eval Injection、Unsafe eval、Dynamically evaluated code injection |

`Expression Language Injection` is used when untrusted input is evaluated as an expression by an EL/SpEL interpreter (CWE-917), such as Spring Cloud Function CVE-2022-22963; it names the vulnerability mechanism, not the resulting RCE. See [GitLab Advisory CVE-2022-22963](https://advisories.gitlab.com/pkg/maven/org.springframework.cloud/spring-cloud-function-context/CVE-2022-22963/).

`XSLT Injection` is used when an attacker can control a server-side XSLT stylesheet or transformation. Depending on the processor and enabled extensions, this can enable file reads/writes or code execution. It is distinct from XXE and XPath Injection. The name is used by [OWASP ZAP's XSLT Injection alert](https://www.zaproxy.org/docs/alerts/90017/) and described in [OWASP WSTG — Server-side Document Rendering Injection](https://wstg.owasp.org/latest/11-Injection/14-Server-side_Document_Rendering_Injection/).

`Eval Injection` is used when attacker-controlled data reaches a language-level `eval`-style evaluator (CWE-95), such as the unsafe Python expression evaluation in [pymatgen CVE-2024-23346](https://nvd.nist.gov/vuln/detail/CVE-2024-23346) and its [upstream security advisory](https://github.com/materialsproject/pymatgen/security/advisories/GHSA-vgv8-5cpj-qj2f). It is distinct from OS `Command Injection`: the injected input is evaluated by the language runtime, even when the resulting code later invokes operating-system functionality.

`PHP Code Injection` is retained as a distinct, narrowly scoped Web tag because the Dolibarr CVE-2023-30253 advisory describes authenticated code injection through PHP-tag case manipulation (see [GitHub Advisory GHSA-9wqr-5jp4-mjmh](https://github.com/advisories/GHSA-9wqr-5jp4-mjmh) and [0xdf BoardLight analysis](https://0xdf.gitlab.io/2024/09/28/htb-boardlight.html)). Do not use it for generic RCE or OS Command Injection; it describes PHP source being injected into an application page and interpreted by PHP.
| `Sandbox Escape` | Escape from an application/runtime sandbox into the host language or operating-system execution context; use only when the sandbox boundary itself is the tested weakness. Example: [NVD CVE-2024-28397](https://nvd.nist.gov/vuln/detail/CVE-2024-28397) | JavaScript sandbox escape、Python bridge sandbox escape |
| `File Upload` | File Upload Vulnerabilities | File Upload Vulnerabilities、Unrestricted File Upload |
| `XSLT Injection` | Injection into a server-side XSLT stylesheet or transformation engine; may enable file access, file writes or code execution depending on processor features. | XSLT Injection |
| `Web Shell` | A web-accessible command shell exposed through a browser interface; use when the exposed shell itself is the assessed entry point. | PHP web shell、browser-based shell |

`Argument Injection` 与 `Command Injection` 不同：前者利用输入被拼接为程序参数/选项（例如为 `nc` 增加额外选项），不要求 shell 元字符被解释；后者利用 shell 命令语法执行额外命令。Down 的 TCP 诊断路径属于前者，依据 [CWE-88](https://cwe.mitre.org/data/definitions/88.html)，不得标为 `Command Injection`。

`Web Shell` 的命名依据：上游 [Arrexel/phpbash](https://github.com/Arrexel/phpbash) 将其定义为可通过浏览器访问的 semi-interactive web shell；Kali 的 [工具收录请求](https://bugs.kali.org/view.php?id=5077) 也使用 `phpbash webshell` 名称。该 Tag 仅用于靶题确实考核暴露的 Web Shell 入口，不用于仅仅在服务端使用 PHP 或其他 Web 技术的题目。

| `Insecure Deserialization` | Insecure Deserialization | Deserialization、PHP Deserialization |
| `HTTP Request Smuggling` | HTTP Request Smuggling | Request Smuggling、CL.TE、TE.CL |
| `Web Cache Poisoning` | Web Cache Poisoning | Cache Poisoning |
| `Web Cache Deception` | Web Cache Deception | Cache Deception |
| `CORS` | Cross-Origin Resource Sharing Misconfiguration | CORS Misconfiguration |
| `Clickjacking` | Clickjacking | UI Redressing |
| `Prototype Pollution` | Prototype Pollution | Client-side Prototype Pollution、Server-side Prototype Pollution |
| `Race Conditions` | Race Conditions（并发竞态漏洞） | Web Race Condition、Single-packet Race |
| `Authentication Bypass` | Authentication Bypass | Auth Bypass、Login Bypass；普通登录功能不算考点 |
| `Session Hijacking` | Reuse of an exposed or stolen live session identifier/token to impersonate an authenticated principal; distinct from session fixation. | Session Hijacking、Session Token Theft；仅在真实会话标识泄露并被复用时使用 |
| `Business Logic` | Business Logic Vulnerabilities | Business Logic Flaw、Logic Abuse |
| `HTTP Host Header` | HTTP Host Header Attacks | Host Header Injection |
| `OAuth` | OAuth Authentication Vulnerabilities | OAuth Misconfiguration、OAuth Bypass |
| `JWT` | JWT Attacks | JWT Forgery、JWT Misconfiguration（确实考核 JWT 安全时） |

**只使用一个主漏洞名**：一个 SQLi 题无论涉及 UNION、布尔盲注、时间盲注还是读文件，均统一用 `SQLi`；一个 XSS 题无论反射型、存储型还是 DOM 型，均统一用 `XSS`。具体手法和细分考点放在 `catalog/web-competencies.json`、`catalog/web-curriculum.json` 及 Writeup 中，不另建筛选标签。确有**两种不同漏洞**且都被实际考核时，可同时标注 `SQLi` 和 `XSS`。

**不要以结果或组件代替漏洞**：`RCE`（结果）、`Info Disclosure`（结果/泛类）、`Authentication`、`Access Control`（宽泛领域）、`Browser Security`、`Cookie Security`、`Browser Automation`、`Web`、`Redis`、`Docker`、`MySQL` 默认不应作为 Web 漏洞 Tag。已经能用 `IDOR` 或 `Authentication Bypass` 准确表达时，就不再额外加 `Access Control`；已经能用 `SSTI` 表达时，不再用 `RCE` 重复标注结果。个别确实以信息泄露或业务权限控制本身为核心、无法归入更明确类型的题，可依据 PortSwigger 的 `Information Disclosure` 或 `Access Control` 主题做有依据的例外，不能作为凑数兜底。

`CSP`、`WebSockets` 等是**安全机制/技术方向而非漏洞名称**：只有在它本身是明确学习目标（例如理解 CSP 策略的作用与安全边界、实际分析 WebSocket 消息安全）且现有漏洞类 Tag 不足以体现考点时，才允许作为辅 Tag；单纯应用使用 CSP 或 WebSocket 并不构成贴标签的理由。不要用 `Nonce Reuse`、Payload、隐藏路径等特定利用细节作为 Tag。

### 非 Web 题目的规范命名

OWASP Web 安全分类不适合直接套到 Linux、Windows、AD 提权上。仍以**实际考核机制**选择短、常用且稳定的行业名称：

| 范围 | 规范候选示例 | 使用条件 |
|---|---|---|
| Linux | `Sudo`、`SUID`、`Capabilities`、`Cron`、`TOCTOU`、`PATH Hijacking` | 确实考核对应权限边界，不因系统存在 cron 就标注 |
| Windows / AD | `Kerberos`、`ADCS`、`Delegation`、`ACL`、`UAC`、`Token Impersonation` | 确实参与认证、委派、权限控制或提权考核 |
| 网络与服务 | `DNS`、`SMB`、`FTP`、`SSH`、`Consul`、`PCAP Analysis` | 服务或协议的枚举/利用是具体考点，而不是仅仅端口开放 |

没有适用名称时应核对可信技术分类或正式资料后再扩充此表，不盲目改用宽泛自造词。

`Consul` 用于实际考核 HashiCorp Consul Agent/HTTP API、服务注册、健康检查或 ACL 配置的 Lab；仅仅在主机上安装 Consul 不足以使用该 Tag。术语与功能边界参照 [Consul 官方文档](https://developer.hashicorp.com/consul/docs/agent)。

### AI 选取流程与验收

1. **确定考点**：对照该 Challenge 的 Quiz/Flag 和已经实现的利用阶段，选它实际考核的漏洞；不按整台 Lab 的所有组件选，不因 Web 使用 Linux 就自动增加 Linux 类 Tag。
2. **从规范表中选择唯一名称**：先查 Web 表/非 Web 表和已有题库，统一大小写及缩写；不允许 `SQLi`、`SQL Injection`、`SQL注入` 共存，也不额外创建 `Stored XSS` 等同义或细分筛选项。
3. **同一漏洞只标一次，不凑标签数**：新 Challenge 至少 1 个；平台最多支持 **8 个**、每个 **1–32 字符**，不重复。通常 1–4 个准确 Tag 比 8 个泛标签更有筛选价值。前 4 个以**核心漏洞/学习目标**优先排序。
4. **多题复用合理**：同一 Lab 的专项题只标当前考核点；多阶段/综合题可以包含各个**确实考核**的漏洞 Tag，重复 Flag 不产生新的标签种类。八个标签不足以覆盖全部细分技能时，不创造组合词，细分点留在课程 catalog。
5. **防剧透不等于不标漏洞名**：既然 Tag 用于按知识点筛题，`SQLi`、`XSS` 等漏洞大类可以公开；不得出现精确参数、隐藏后台、凭据、Payload、Flag 具体位置、特定绕过条件。
6. **名称必须可追溯**：新增此表尚未涵盖的**新漏洞类别**时，必须引用 PortSwigger/WSTG/其他行业权威资料并补充唯一名称及别名，不由 AI 临时发明。它是可扩展的受控词表，不是永久封闭白名单。
7. **线上展示要核对**：本规范约束新制作的 Challenge，不自动批量修改旧题。平台解析器对 Tag 执行大小写不敏感的字面合并，**不会自动合并同义词**；且后台手动覆盖的 Tag 不会随 Git YAML 自动变更，不能只检查提交就认定线上筛选已统一。

**提交前必须能回答**：每个 Tag 对应哪个真正考察的漏洞/学习目标？命名是否为本规范中的唯一名称？用户按它筛选时是否能练习到所选漏洞？字段是否为 1–8 个、不重复、长度合法？若答案不能确定，就先修正 Tag 再交付。

## Race 分类示例

Race 使用同一套 Lab 镜像，拆分为两个不同学习目标：

| Challenge | Category | Tags | Objective |
|---|---|---|---|
| Race Web | Web Security | SSTI | 从 phpSysInfo 与 Grav 业务流程发现凭据、恢复账户并利用 Twig sandbox bypass，取得 Web Flag；Tag 优先呈现实际漏洞而不是笼统的 Info Disclosure |
| Race | Linux Privilege Escalation | TOCTOU | 在完整前置链之后，从 max 利用 FIFO/TOCTOU 取得 Root Flag；保留 User/Root 两阶段 |

两个 Challenge 通过 lab 字段复用同一个 Race 镜像，不复制应用或容器。Web Challenge 在 www-data 阶段结束；综合 Race Challenge 继续验证 SSH 立足点和 Linux Root 提权。

## 未来扩展

当前六类是第一阶段的实际内容组织方式，不是产品能力上限。只有当某个方向形成稳定内容规模和独立学习目标时，再新增专门主分类；不为尚未计划的 Mobile、Cloud、Pwn、Reverse 等方向预留空分类。


### 新增非 Web Tag

| Tag | 使用条件 |
|---|---|
| `Password Cracking` | 真实离线密码哈希恢复是该 Challenge 的独立考核环节。 |
| `Credential Reuse` | 已发现的凭据或口令在另一身份/服务边界被复用，且该行为参与实际攻击链。 |
| `Memory Corruption` | 原生程序中的越界访问、无效指针读写或内存布局破坏构成实际考核的权限边界。具体根因仍须在 Writeup 中映射到对应 CWE。 |


**新增名称的依据：** `Open Redirect` 对应 OWASP Web Security Testing Guide 的 Client-side URL Redirect（WSTG-CLNT-04），见 [OWASP WSTG Stable](https://owasp.github.io/www-project-web-security-testing-guide/stable/4-Web_Application_Security_Testing/11-Client-side_Testing/04-Testing_for_Client-side_URL_Redirect)。`Memory Corruption` 是非 Web 原生程序训练的宽泛筛选名；具体缺陷仍须依据实际读写行为映射 CWE，例如 [CWE-119](https://cwe.mitre.org/data/definitions/119.html) 和 [CWE-787](https://cwe.mitre.org/data/definitions/787.html)，不得以宽泛标签代替根因分析。
