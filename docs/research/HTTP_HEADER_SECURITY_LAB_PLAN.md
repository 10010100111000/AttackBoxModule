# HTTP Header Security Lab 研究计划

> 归档位置：AttackBoxModule。创建日期：2026-12-05。

> 状态：调整为单一自研 SaaS 承载真实漏洞机制；先建立 30+ 候选案例库，再进入业务骨架与实现  
> 目标：以一个完整、可正常使用的企业 SaaS 为主体，覆盖尽可能多的真实 HTTP 请求头、代理信任、缓存与协议解析漏洞机制。  
> 约束：一个 Docker 容器；多个独立 Web 项目可通过不同端口提供服务；不使用 Docker Compose。

## 1. 项目目标与原则

本项目不是 bWAPP、Mutillidae 一类专门为教学而制造漏洞的靶场，也不以漏洞类型清单为目标。每个 Challenge 应有真实世界的漏洞事件、报告、修复记录或可验证的公开源码作为依据。

核心原则：

1. **真实事件优先**：优先从 HackerOne 公开报告、其他 Bug Bounty 披露、CVE、安全公告、厂商修复记录和公开研究中寻找案例。
2. **单一真实 SaaS 为主体**：采用成熟开源 SaaS Starter / 框架作为骨架，由我们实现完整业务模块；不再以拼接多个完整 Web 项目作为默认方案。保留真实用户流程、后台、数据关系和页面交互，不制作只有漏洞入口的空壳网站。
3. **真实事件驱动的机制复现**：优先研究真实报告的原产品、源码、受影响版本和修复提交；但不要求最终靶机必须运行原产品。若原产品太重、闭源或难以组合，可以在自研 SaaS 的真实业务流程中实现相同根因、信任边界和利用条件。必须标注“原产品源码复现”或“真实漏洞机制复现”，不能把后者冒称原产品 CVE。
4. **一个项目允许多个漏洞**：同一个 Web 项目可以承载多个真实漏洞、多个 Challenge 和多个 Flag；不限制每个项目只能有一道题。
5. **Flag 数量由利用路径决定**：可以一个漏洞一个 Flag，也可以一个漏洞链或多个独立漏洞设置多个 Flag。数量由实际学习目标决定，不预设固定数量。
6. **允许自研代码，但不允许凭空造漏洞**：可以自己编写业务代码和漏洞实现；每个漏洞机制必须由真实披露、CVE、安全公告、修复提交或可信研究支撑，逐项记录原始根因、复现条件和与原产品的差异。没有真实依据的练习不计入本 Lab 的正式覆盖。
7. **保留可发现性**：优先采用学员能通过正常浏览、业务操作、页面功能和合理枚举发现的入口。不要把难以发现的隐藏 API 作为唯一利用入口；API 只有在真实业务中可见、可推断或有合理发现路径时才采用。
8. **保持业务完整性**：按原应用的真实功能检查页面、登录、表单、列表、后台和数据流。展示出来的关键功能不能出现明显的 404、503、无效按钮或断裂流程。可按真实产品结构隐藏与靶场无关的功能，但不能把整个应用简化成几个漏洞演示页面。
9. **使用平台统一 Flag 格式**：所有 Flag 遵循 TryToPwn 现有统一格式，不另创格式。Flag 可以位于真实业务中的用户资料、登录后页面、内容记录、数据库字段、邮件、缓存或其他合理位置，不限定为文件系统中的文本文件。
10. **记录证据与版本**：每个漏洞都记录原始报告、受影响版本/提交、漏洞根因、复现步骤、修复提交或缓解方式，以及本靶机的复现验证结果。
11. **一个业务应用，多个真实攻击面**：优先把漏洞融入同一 SaaS 的认证、租户、项目、文件、API、Webhook、缓存和审计业务。仅在 HTTP 解析器、代理或缓存行为确实需要不同真实组件时，才在同一容器中增加独立基础设施进程；不为某个漏洞再引入一套完整业务产品。

## 2. 明确范围与排除项

### 纳入

- Host / Authority 信任与虚拟主机路由问题。
- Forwarded、X-Forwarded-*、X-Real-IP、Client-IP 等代理转发头信任问题。
- Host、Proto、Port、Origin 等请求头参与 URL、重定向、回调、邮件链接和缓存键生成的问题。
- Web Cache Poisoning、Cache Deception、缓存键遗漏、Vary 不完整、缓存重定向污染。
- Origin / CORS 校验、Origin 反射、凭据跨域、缓存 CORS 响应污染，以及有真实案例支持的 WebSocket Origin 校验问题。
- 请求头进入 HTML、JavaScript、CSS、日志、邮件或响应头时造成的 XSS、DOM XSS、CRLF / Response Splitting 等问题。
- 请求头参与身份、IP 白名单、速率限制、审计日志、访问控制或业务决策时产生的绕过。
- HTTP/1.1、HTTP/2、代理与后端解析差异导致的 Request Smuggling / Desynchronization 等协议层问题，前提是有可靠公开事件和可复现的真实实现。

### 排除或限制

- 不制作 Nginx 自身 CVE 靶场。Nginx 可以作为真实反向代理、缓存或路由组件；其代理配置、缓存键、头部透传和信任边界问题可以纳入。
- 不为覆盖漏洞类别而加入模拟程序、伪接口或虚构的业务逻辑。
- 不以专门教学靶场作为主体项目。
- 不要求所有项目使用相同框架或数据库。能共享运行时、数据库或公共依赖时可以共享，但不得为了节省空间破坏原项目真实性。
- 不强制加入 Linux 立足点、Root 提权或与 Web 漏洞无关的系统攻击链；本合集以 Web / HTTP 请求头安全为主要学习目标。

## 3. 漏洞方向覆盖矩阵

研究时按以下方向持续建立案例库。每个方向必须寻找真实报告或修复依据；不是要求每种头部都必须人为做出一个漏洞。

| 方向 | 重点研究对象 | 典型安全影响 |
|---|---|---|
| Host / Authority | `Host`、HTTP/2 `:authority`、重复 Host、非法 Host、默认虚拟主机、绝对 URI | Host 注入、虚拟主机混淆、开放重定向、密码重置链接劫持 |
| Forwarded Host / Scheme / Port | `Forwarded`、`X-Forwarded-Host`、`X-Forwarded-Proto`、`X-Forwarded-Port`、`X-Forwarded-Server` | 外部 URL 污染、重定向、缓存污染、回调地址和邮件链接污染 |
| Client IP 信任 | `X-Forwarded-For`、`X-Real-IP`、`Client-IP`、`Forwarded: for=` | IP 白名单绕过、速率限制绕过、审计日志伪造、来源 IP 混淆 |
| Cache / Representation | `Host`、`Origin`、`X-Forwarded-Host`、`X-Forwarded-Port`、`Accept`、`Accept-Language`、`Accept-Encoding` 与 `Vary` | Web Cache Poisoning、Cache Deception、缓存重定向、缓存 XSS、缓存 CORS 故障 |
| Origin / CORS / WebSocket | `Origin`、`Sec-WebSocket-Origin` 及跨域响应头 | Origin 校验绕过、凭据跨域读取、CSWSH、缓存 CORS 污染 |
| URL / Path / Method Override | `X-Original-URL`、`X-Rewrite-URL`、`X-HTTP-Method-Override` 等 | 代理与应用路径不一致、认证/授权绕过、方法限制绕过 |
| Browser / Referrer Headers | `User-Agent`、`Referer`、`Sec-Fetch-*`、语言和内容协商头 | 反射/存储 XSS、Referer 校验绕过、敏感 URL 泄露、基于客户端头的错误信任 |
| Header Output Injection | 请求头进入 `Location`、`Set-Cookie`、`Content-Disposition`、邮件头、日志和 HTML | CRLF、Response Splitting、XSS、邮件链接或日志污染 |
| HTTP Parsing / Desync | 重复头、空白与换行差异、`Content-Length`、`Transfer-Encoding`、HTTP/2 降级和 hop-by-hop 头 | Request Smuggling、前后端请求边界不同、缓存投毒 |

## 3.1 主体 SaaS 业务与漏洞承载设计

### 产品定位

暂定为一个虚构的企业协作 SaaS，面向多个组织/Workspace，具有真实的用户、团队、项目、文件、集成和管理流程。它是正常可用的产品，不向学员展示“漏洞分类演示页”。

### 开源骨架候选

- **首选骨架候选：[nextjs/saas-starter](https://github.com/nextjs/saas-starter)**，MIT License。当前上游包含 Next.js、TypeScript、Drizzle、shadcn/ui、用户/团队 CRUD、Owner/Member RBAC、JWT Cookie 登录和 Activity Log。它适合作为轻量骨架，不是最终成品；需审查上游版本、依赖和数据库适配后再 fork/复制。
- 数据层需要评估把上游 PostgreSQL schema 改为 SQLite/本地持久化，以满足单容器约束；如果改造成本或兼容性不合适，再比较其他开源骨架。
- **备选参考：[boxyhq/saas-starter-kit](https://github.com/boxyhq/saas-starter-kit)**，Apache-2.0，包含 SAML SSO、Webhook orchestration、Audit Logs 等企业 SaaS 能力，但外部服务与依赖较多；优先借鉴其业务流程，不默认整套引入。
- 不使用依赖外部托管 Clerk、Stripe、Supabase 等服务才能完成玩家流程的实现。必要时可保留真实业务结构并换成自托管组件或本地实现。

### 必须完整实现的业务模块

| 模块 | 玩家可见的正常业务 | 可自然承载的请求头攻击面 |
|---|---|---|
| Account & Identity | 注册、登录、登出、密码重置、邮箱验证、设备/会话管理、邀请接受、SSO/OAuth 登录 | Host、Forwarded、X-Forwarded-Host/Proto/Port、Origin、Referer、Authorization、Cookie |
| Organizations & Members | 多组织、Workspace、成员邀请、角色、权限、成员管理、租户切换 | Host 路由、代理身份、X-Forwarded-For、X-Remote-User / X-Auth-Request-*（仅有真实代理认证需求时） |
| Projects & Tasks | 项目、任务、评论、附件、状态、活动流、成员协作 | Origin/CSRF、Method Override、路径重写、缓存隔离、审计 Header |
| Files & Sharing | 上传、下载、预览、版本、公开/私有分享链接、外部资源导入 | Host/Forwarded URL、缓存键、Range、Content-Disposition、SSRF 相关输入 |
| API & Integrations | REST API、API Token、Webhook 创建/投递/重试、第三方回调、集成配置 | Authorization、Origin、XFF 限流、Forwarded、Method Override、回调 URL 和 Host |
| Notifications & Mail | 邀请邮件、重置邮件、项目通知、邮件模板、站内通知 | Host/Proto/Port 生成绝对链接、CRLF/邮件头注入（仅在有真实案例支持时） |
| Admin & Audit | 管理员控制台、登录历史、操作审计、API 使用记录、异常事件 | User-Agent、Referer、XFF、Host 等进入日志、后台 HTML、导出文件和分析流程 |
| Gateway & Cache | 真实反向代理、虚拟主机、缓存、静态资源、HTTP/1.1 与 HTTP/2 入口 | Host/Authority、Forwarded、X-Forwarded-*、Origin、Vary、Accept*、Method Override、HTTP desync |

### 研究目标：30+ 候选场景，不把数量冒充已验证结果

先建立至少 30 个**真实报告驱动的候选场景**，目标覆盖下列方向；只有找到可靠事件证据并完成机制核验的项目才进入正式实现。一个场景可拆成独立 Challenge 或阶段 Flag，不能只按 Header 名称凑数。

1. Host / Authority：密码重置链接、邀请链接、SSO 回调、绝对 URL、虚拟主机路由、重复 Host / absolute-form / HTTP/2 :authority 差异。
2. Forwarded / Proxy identity：Forwarded、X-Forwarded-Host、X-Forwarded-Proto、X-Forwarded-Port、X-Forwarded-For、X-Real-IP、Client-IP、代理链顺序、可信代理边界、X-Forwarded-Prefix / URI。
3. Proxy-auth identity：X-Remote-User、X-Forwarded-User、X-Auth-Request-User、X-Forwarded-Client-Cert 等仅在真实反向代理认证/身份映射业务存在时研究。
4. Origin / Browser security：Origin 反射、CORS credentials、Origin allowlist 解析、缺少 Vary: Origin、Referer CSRF 检查、Sec-Fetch-Site 信任、WebSocket Origin。
5. Cache / Content negotiation：Host/XFH/XFP/Origin 缓存投毒、Accept/Accept-Language/Accept-Encoding/User-Agent 变体遗漏、Vary 错误、Cache Deception、重定向缓存、方法覆盖污染。
6. Method / Path override：X-HTTP-Method-Override、X-Original-URL、X-Rewrite-URL、X-Forwarded-Uri 与认证/路由顺序差异。
7. Header sinks：User-Agent、Referer、XFF、Host、X-Request-ID 等进入审计日志、HTML、邮件、Location、Set-Cookie、Content-Disposition 时的 XSS、CRLF、Response Splitting、日志污染。
8. HTTP parsing / desync：重复头、大小写/空白归一化、Content-Length / Transfer-Encoding、hop-by-hop 头、HTTP/2 到 HTTP/1.1 降级、请求走私和缓存投毒。

### 实现原则

- 用模块化单体（Modular Monolith），不是微服务。所有业务共享一套用户、组织、权限、数据库和 UI。
- 业务页面、菜单、导航、表单和状态变化都应服务真实流程；不允许给每个 Header 单独做一个 /test-header 页面。
- 漏洞可以发生在真实业务中同一条数据流的不同环节，例如：邀请表单 → 邮件链接 → 登录 → 组织成员权限 → 审计记录；或文件分享 → 预览 → 缓存 → 管理员活动记录。
- 真实原始报告只提供根因/条件，不要求复制原产品 UI；但必须保留其利用所需的信任边界、数据流、角色、缓存和代理语义。
- Nginx 作为真实 Gateway/Proxy Cache 候选，不制作 Nginx 自身 CVE。若某个 Request Smuggling/HTTP/2 案例依赖其他真实代理或后端版本，可以在同一个容器内运行该真实组件；不得自己模拟协议解析器。
- 第一阶段不锁定 Next.js、PHP 或其他最终技术栈；先完成案例映射与 Starter 依赖审查，再固定版本。避免为了迎合某个框架而扭曲漏洞机制。

## 4. 单容器部署约束

- 最终交付为**一个 Docker 镜像、一个 Docker 容器**，不使用 Docker Compose。
- 默认一个 SaaS 应用进程 + 一个真实入口 Gateway（优先评估 Nginx）+ 一份持久化数据库/文件数据；不是多套完整 Web 应用。
- 数据优先评估 SQLite 和容器卷持久化；若真实协议/缓存案例需要额外代理或后端进程，可在同一容器内运行，但必须有实际漏洞复现必要性。
- 不使用外部托管身份、数据库、邮件、缓存服务作为玩家流程的必需依赖。邮件可以使用容器内 SMTP 接收器/邮件预览流程，但必须是真正可收发和可检查的邮件路径。
- 镜像采用多阶段构建，运行时只保留必要依赖；明确启动、健康检查、端口和数据初始化。
- 对 Nginx 缓存、HTTP/2 与后端协议解析差异，必须使用真实组件与可复现配置，不以自写 mock 代替。

## 5. Flag 与 Challenge 设计

1. 一个 Web 项目可创建多个 Challenge；同一项目中的独立漏洞可以独立成题，也可以按真实利用链组合。
2. 多个 Flag 可以分布在不同利用阶段，例如：重定向/缓存行为验证、账户或业务数据访问、敏感记录获取、后续业务权限影响。是否拆分由学习目标决定。
3. Flag 必须使用 TryToPwn 统一格式，并与 Challenge 的答案配置保持一致。
4. Flag 的位置应符合真实业务逻辑，可以位于登录后前端、用户资料、内容数据、数据库记录、邮件内容、缓存对象或其他真实业务数据中，不要求必须是文件。
5. Flag 不应直接出现在公开页面、镜像文档或不经过漏洞路径即可访问的位置。
6. 同一镜像可关联多个 Challenge；Challenge 的 Flag 与阶段分别配置，不能因为复用镜像而把不同题目的答案混在一起。
7. 真实漏洞链如果存在多个可独立验证的中间成果，可以设置中间 Flag；不要求只有最终利用结果才能获得 Flag。

## 6. 真实事件与源码核验流程

每个候选案例都必须完成以下核验：

1. **事件来源**：记录 HackerOne 报告编号/URL、CVE、安全公告、公开研究或其他原始披露来源。
2. **事件状态**：记录披露日期、严重性、报告是否已解决，以及报告是否属于重复、Informative 或未确认事项。
3. **业务资产**：确认真实产品、业务用途、关键用户流程和漏洞发生的功能位置。
4. **源码与版本**：定位官方源码、受影响版本或提交，必要时比较修复前后的差异。
5. **根因**：明确哪个请求头在什么信任边界被谁读取，进入了什么业务逻辑、缓存逻辑或响应生成流程。
6. **复现条件**：确认依赖的代理、缓存、CDN、部署配置、浏览器行为和前后端组合；不要把部署配置漏洞误称为应用核心漏洞。
7. **替代实现**：若原项目不可用，选择业务相近的开源应用，并逐项记录原漏洞机制、替代代码位置、保留的利用条件及差异。
8. **人工验证**：在隔离环境中验证完整利用路径，记录请求、响应、关键状态变化和修复对照。
9. **靶机验收**：检查正常业务是否可用、利用入口是否可发现、页面交互是否完整、Flag 是否可通过真实路径取得。
10. **发布记录**：保存项目版本、源码来源、构建方式、Flag 初始化和 CI 结果，方便未来重建。

报告中仅有标题或漏洞标签、没有可验证技术细节的案例，先列为待调查线索，不直接进入正式制作。

## 7. 当前候选项目与真实事件

下列项目是第一批研究候选，不代表已经完成复现或已经决定全部纳入最终镜像。

### A. Concrete CMS

- 官方源码：[concretecms/concretecms](https://github.com/concretecms/concretecms)
- **当前最强主体候选：8.5.4**（暂定研究版本，尚未锁定最终镜像）。原因是该版本既能保留 Host Header 密码重置 URL 的配置依赖路径，又落在多个 2021 年真实漏洞的受影响范围内；8.5.4 也出现在若干报告的实际测试环境中。
- [HackerOne #226659 — Password Reset link hijacking via Host Header Poisoning](https://hackerone.com/reports/226659)，披露于 2017-06-06，High。报告没有明确给出可复用的精确产品版本，不能声称它原本就是在 8.5.4 上发现；但 8.5.4 源码中仍存在相同的 Host 信任数据流。
- Host 数据流已从源码追到：
  - `concrete/authentication/concrete/controller.php` 的 `forgot_password()` 生成重置链接；
  - `concrete/src/View/AbstractView.php` 的 `url()` 调用 `URL::to()`；
  - `concrete/src/Url/Resolver/CanonicalUrlResolver.php` 在没有配置 Canonical URL 时回退到当前 Request 的 `getHost()`。8.5.4 源码注释明确警告这个 fallback 有风险，并建议设置 canonical URL。
  - 因此这是**依赖部署配置的 Host Header 风险**，不是 Nginx CVE，也不应冒称 Concrete CMS 存在一个对应的 Host Header CVE。复现前需明确 Canonical URL 为空的条件。
- 相关 Host 报告状态必须准确区分：
  - [#59666](https://hackerone.com/reports/59666)：Concrete5 5.7.3.1 的 Host 使用问题，Resolution 为 Informative。
  - [#301592](https://hackerone.com/reports/301592)：明确标记为 Duplicate，并指出可通过正确 Web Server 配置或强制 Canonical URL 缓解。
  - 两者作为背景佐证，不作为独立确认漏洞或独立 Flag 计算。
- 同一产品还有一组真实披露，可为一个应用增加多个 Challenge/Flag：
  | 报告 / CVE | 真实问题 | 目前源码核验 |
  |---|---|---|
  | [#1362747 / CVE-2021-22966](https://hackerone.com/reports/1362747) | Editor → Admin 权限提升 | 8.5.4 的 Group bulk-update 缺少目标节点权限检查；8.5.7 增加 `canAddTreeSubNode()` |
  | [#869612 / CVE-2021-22967](https://hackerone.com/reports/869612) | Conversations 附件 IDOR | 官方修复版本线索明确；对应完整业务与权限路径待继续验证 |
  | [#1350444 / CVE-2021-22968](https://hackerone.com/reports/1350444) | 远程文件导入 RCE | 8.5.4 下载到临时目录前未验证文件扩展名；8.5.7 增加扩展名检查 |
  | [#1369312 / CVE-2021-22969](https://hackerone.com/reports/1369312) | DNS Rebinding 绕过 SSRF 防护并访问云元数据 | 8.5.4 校验解析结果但下载时未固定 IP；8.5.7 使用 `CURLOPT_RESOLVE` 固定验证过的地址 |
  | [#1364797 / CVE-2021-22970](https://hackerone.com/reports/1364797) | 远程文件导入可访问私有网络地址 | 8.5.4 允许私有网络范围；8.5.7 限制为公网地址 |
  | [#1102067 / CVE-2021-40097](https://hackerone.com/reports/1102067) | Block template 文件名路径穿越导致 RCE | 报告环境为 Concrete CMS 8.5.4 / PHP 7.2.24；8.5.7 在 `Block::updateBlockInformation()` 限制模板文件名字符 |
  | [#921288 / CVE-2021-40102](https://hackerone.com/reports/921288) | PHAR wrapper 触发反序列化并造成任意文件删除 | 8.5.4 的 Local Storage 路径校验调用 `is_dir()`；8.5.7 明确拒绝 `phar:` |
  | [#1102018 / CVE-2021-40108](https://hackerone.com/reports/1102018) | Calendar event CSRF → Stored XSS | 8.5.4 的 `addEvent()` 缺少 Action/CSRF 验证；8.5.7 增加 `validateAction()` |
  | [#1065577 / CVE-2021-40101](https://hackerone.com/reports/1065577) | 管理员修改其他用户密码时缺少当前密码验证 | 公开修复记录存在；具体页面流程与版本差异待核验 |
  | [#1102014 / CVE-2021-22951](https://hackerone.com/reports/1102014) | 通过 `view_inline` 访问受密码保护文件 | 官方安全修复记录存在；待验证玩家侧可达路径 |
  | [#1102020 / CVE-2021-40107](https://hackerone.com/reports/1102020) | File Manager / comment 的 `view_inline` Stored XSS | 官方安全修复记录存在；待验证与其他文件流程的版本交集 |
- 上述 CVE 的修复分布在 Concrete CMS 8.5.6/8.5.7；8.5.4 是强候选交集，不代表所有漏洞已在当前研究阶段逐条复现。最终纳入前必须逐个核实受影响范围、前置权限、初始化条件和 Flag 是否有真实业务落点。
- 可能形成的真实组合路线：Host Header 密码重置 → 接管具有编辑权限的账户 → Group 权限提升 → Admin → 远程文件导入 RCE。SSRF、Conversation 附件 IDOR、Block template 路径穿越和 Calendar Stored XSS 可作为独立或并行 Challenge，不强行串成同一条攻击链。
- 版本与部署约束：8.5.4 是历史 PHP 应用，需要固定兼容的 PHP / MariaDB / Apache 版本；Mailpit 或兼容 SMTP 服务用于真实邮件重置流程。可在一个容器内运行，不使用 Compose。资源、依赖与业务初始化成本尚待实测。

### B. RubyGems.org

- 官方源码：[rubygems/rubygems.org](https://github.com/rubygems/rubygems.org)
- [HackerOne #2627221 — Host Header Attack](https://hackerone.com/reports/2627221)，报告披露于 2025-02-08，严重性 Medium。报告描述通过 `Forwarded: host=evil.com` 影响重定向。
- [真实修复提交 e50cfbe](https://github.com/rubygems/rubygems.org/commit/e50cfbe2d08007b1bdee00ce51105284ab4624ce)，提交说明明确指出移除 `Forwarded` 与 `X-Forwarded-Host`，防止恶意重定向及其被缓存。
- 适合研究：代理头信任、Host/Forwarded、重定向、缓存和反向代理配置。
- 下一步需固定修复前版本，确认历史部署配置及可复现的完整请求/响应。

### C. Discourse

- 官方源码：[discourse/discourse](https://github.com/discourse/discourse)
- [HackerOne #394016 — Web Cache Deception Attack (XSS)](https://hackerone.com/reports/394016)，报告披露于 2018-11-18，严重性 High。
- 报告描述 `X-Forwarded-Host` 进入字体资源 URL，造成 XSS，并结合缓存影响其他访问者；报告指出的源码位置为 [`_special_font_face.html.erb`](https://github.com/discourse/discourse/blob/master/app/views/common/_special_font_face.html.erb)。
- 适合研究：反向代理头、CSS/font URL 生成、缓存污染和 XSS。
- 下一步需定位报告对应的历史代码版本和修复提交，确认当前文件路径及具体修复差异。

### D. Weblate

- 官方源码：[WeblateOrg/weblate](https://github.com/WeblateOrg/weblate)
- [HackerOne #4059744 — Anonymous API Rate Limit Bypass via X-Forwarded-For](https://hackerone.com/reports/4059744)，报告披露于 2026-11-15，严重性 Medium。报告指出 DRF 默认客户端身份识别使用可被请求头影响的身份值，而 Weblate 已有代理中间件负责规范化 `REMOTE_ADDR`。
- [HackerOne #296632 — Audit log validation](https://hackerone.com/reports/296632)，报告披露于 2018-08-28，涉及 Weblate Docker 部署中使用 `X-Forwarded-For` 伪造登录审计日志中的 IP。
- 已定位到 `weblate/api/throttling.py`：历史版本与当前实现的 `RateOverrideThrottle` 客户端身份识别逻辑存在差异；当前实现显式使用 `REMOTE_ADDR`。
- 适合研究：代理 IP 信任、速率限制身份、审计日志与用户/团队/项目业务。
- 同一 Weblate 项目可根据真实利用路径拆分多个 Challenge 和 Flag。

### E. 其他真实事件：作为后续扩展或替代实现依据

| 项目 / 事件 | 报告 | 可研究方向 | 当前限制 |
|---|---|---|---|
| CKAN / catalog.data.gov | [HackerOne #303730](https://hackerone.com/reports/303730) | X-Forwarded-Host、CloudFront 缓存、DOM XSS | 需区分 CKAN 核心与 catalog.data.gov 自定义部署代码 |
| WordPress.com | [HackerOne #591302](https://hackerone.com/reports/591302) | Origin 反射、Access-Control-Allow-Origin、缓存键缺失 | 报告依赖 WordPress.com 缓存部署，不能直接认定普通 WordPress 核心受影响 |
| Slack 文件服务 | [HackerOne #727330](https://hackerone.com/reports/727330) | X-Forwarded-Host、Host 校验绕过、后端 SSRF | 原产品源码不可直接复用；寻找开源文件/媒体业务替代实现 |
| Basecamp 2 | [HackerOne #919175](https://hackerone.com/reports/919175) | Request Smuggling、X-Forwarded-Host、缓存投毒 | 原产品源码不可直接复用；寻找真实开源前后端/代理组合 |
| HackerOne 自身 | [HackerOne #409370](https://hackerone.com/reports/409370) | X-Forwarded-Port / X-Forwarded-Host、缓存重定向污染 | 需寻找可复现的开源应用与缓存部署组合 |
| UPchieve | [HackerOne #1404986](https://hackerone.com/reports/1404986) | Origin 前缀校验错误、凭据 CORS | 需进一步核验源码与完整浏览器利用条件 |
| Shopify | [HackerOne #977851](https://hackerone.com/reports/977851) | X-Forwarded-Host、缓存投毒、链接污染 | 原产品源码与部署细节需进一步确认 |

以上扩展事件可单独制作，也可与 Concrete CMS、RubyGems、Discourse、Weblate 组合。是否纳入由源码、业务完整性和复现条件决定。

### Round 15：新增源码核验与候选判断（2026-12-05）

#### B. Discourse：XFH 与缓存类漏洞可形成一个真实论坛项目

- 官方源码：[discourse/discourse](https://github.com/discourse/discourse)
- [HackerOne #394016](https://hackerone.com/reports/394016)：`X-Forwarded-Host` 进入特殊字体资源 URL，结合不安全输出与缓存导致 XSS。
- 已定位修复提交：[71b65be6](https://github.com/discourse/discourse/commit/71b65be6f6e0a289dffce3f7d02df819d9482cc3)。修复将资源 URL 的主机来源从请求上下文切换为站点配置的 `Discourse.base_url_no_prefix`；这是源码级修复证据。
- [HackerOne #260697](https://hackerone.com/reports/260697)：Cloudflare 缓存了含用户 CSRF Token 的 Discourse 页面/错误页（如 `/u/x.css`、`/u/my/preferences.css`），报告描述可导致账号接管。问题依赖 Cloudflare 的静态扩展名缓存规则和应用未发送 no-cache 响应头；不是 Discourse 在所有部署中都可直接利用。
- #394016 与 #260697 可共享一个论坛业务和缓存入口作为研究候选，但两份报告的版本交集尚未锁定。先核实 #394016 修复提交之前的 Discourse 版本是否仍保留 #260697 的响应行为，再决定能否放在同一实例。
- [#228377](https://hackerone.com/reports/228377)（远程图片抓取 SSRF）、[#242765](https://hackerone.com/reports/242765)（邀请能力导致账户接管）、[#333507](https://hackerone.com/reports/333507)（帖子编辑记录 Stored XSS）可继续调查；这些报告年代不同，暂不声称与 2018 年 XFH 漏洞存在同版本交集。
- Cloudflare/CloudFront 依赖可以用真实 Nginx Proxy Cache 复现相同缓存信任错误，但交付文档必须标注为本地代理配置复现，不冒称原 CDN 行为完全一致。

#### C. WordPress：一个真实 CMS 可覆盖 Origin 与 Method Override 两种缓存场景

- 官方源码：[WordPress/wordpress-develop](https://github.com/WordPress/wordpress-develop)
- [Automattic / WordPress.com HackerOne #591302](https://hackerone.com/reports/591302)：WP-JSON 响应回显请求 `Origin` 到 `Access-Control-Allow-Origin`，而 WordPress.com 边缘缓存没有按 Origin 区分响应，导致其他来源读取 API 时发生 CORS 故障。报告明确指出这是 WordPress.com 的 CDN 缓存配置问题，不是普通 WordPress 安装自动存在的 CVE。
- 在 WordPress 5.2.1 源码 `src/wp-includes/rest-api.php` 中，`rest_send_cors_headers()` 会回显经过 URL 处理的 Origin、设置 `Access-Control-Allow-Credentials: true`，并发送 `Vary: Origin`。因此本地复现必须明确配置 Nginx 缓存忽略/不正确处理 `Vary` 或不按 Origin 区分缓存，不能只运行 WordPress 就宣称漏洞成立。
- 同一版本 `src/wp-includes/rest-api/class-wp-rest-server.php` 支持 `HTTP_X_HTTP_METHOD_OVERRIDE`；REST 路由也有 HEAD 处理路径，可返回空响应。
- [Mozilla Add-ons #2860983](https://hackerone.com/reports/2860983) 与 [GitLab #1160407](https://hackerone.com/reports/1160407) 是真实的 `X-HTTP-Method-Override: HEAD` + 缓存键未区分请求行为导致静态资源空响应缓存的案例。原始资产/边缘基础设施并非 WordPress；但 WordPress 5.2.1 提供真实的 Method Override 源码路径，可以作为**同机制的开源替代实现**：让 Nginx 缓存 GET/HEAD 响应而缓存键不区分该请求头，验证 GET 被 HEAD 覆盖后污染缓存。
- WordPress 因此是一个有吸引力的完整 CMS 候选：正常文章/页面/媒体/账户业务，加真实 WP-JSON CORS 行为与真实 REST Method Override 行为；两个缓存场景共用一个 Nginx Proxy Cache。需在隔离环境实测缓存行为与 Flag 落点后再决定纳入。

#### D. Nextcloud：Host 日志注入与 SSRF 的额外候选

- 官方源码：[nextcloud/server](https://github.com/nextcloud/server)
- [HackerOne #146278 / CVE-2016-9459](https://hackerone.com/reports/146278)：Host Header 被写入 Nextcloud 日志，管理员下载日志后在浏览器中打开可触发 HTML 注入。报告描述的是管理日志下载流程，不应简化成普通访客直接 XSS。
- [HackerOne #736867 / CVE-2020-8138](https://hackerone.com/reports/736867)：Nextcloud SSRF 过滤绕过，利用 IPv6 中嵌入 IPv4 的地址形式。
- [HackerOne #1702864](https://hackerone.com/reports/1702864)：另一个 Nextcloud SSRF 过滤绕过，涉及非标准数字 IP 表示。
- #429747 的资产是 `help.nextcloud.com` 社区论坛，实际服务属于 Discourse，不得误记为 Nextcloud Server 核心漏洞。
- CVE-2016-9459 与 2020/2022 年 SSRF 报告的版本差异明显；目前作为多版本候选，不假设一个版本同时存在所有漏洞。

#### E. Weblate / RubyGems / GoAccess 的进一步结论

- **Weblate**：
  - [HackerOne #4059744](https://hackerone.com/reports/4059744)：匿名 API Rate Limit 可通过改变 `X-Forwarded-For` 获得不同 throttle identity。报告定位到 DRF `SimpleRateThrottle.get_ident()` 的继承行为；当前 `weblate/api/throttling.py` 显式使用 `REMOTE_ADDR`，与受影响行为不同。
  - [HackerOne #296632](https://hackerone.com/reports/296632)：旧 Weblate Docker 镜像的审计日志 IP 可通过 XFF 伪造；报告另提到畸形 User-Agent 被接受，但明确说这本身不导致 XSS。不要将其包装成 User-Agent XSS。
- **RubyGems.org**：
  - [HackerOne #2627221](https://hackerone.com/reports/2627221)：标准 `Forwarded: host=` 导致重定向问题。
  - 已定位修复提交：[e50cfbe](https://github.com/rubygems/rubygems.org/commit/e50cfbe2d08007b1bdee00ce51105284ab4624ce)，修改部署 Nginx 配置清除 `Forwarded` 与 `X-Forwarded-Host`。这是代理配置漏洞，不是 RubyGems Rails 业务代码的独立 CVE。
  - #180196、#170333 等旧 Host 报告必须按各自 Resolution 判断，不能与 #2627221 简单累计为多个独立漏洞。
- **GoAccess**：
  - [CVE-2026-54715](https://nvd.nist.gov/vuln/detail/CVE-2026-54715)：GoAccess 1.10.2 的 User-Agent 日志解析存在越界写，修复版本 1.11。该案例体现 HTTP User-Agent 经 Web Server 日志进入后端分析器的二次处理风险；主要影响是分析器崩溃/DoS，不适合作为主要 Flag 夺取路径，可作为可选的日志处理扩展。
- **待核验/不计入确认覆盖**：
  - [HackerOne #476526](https://hackerone.com/reports/476526) 提到 Wordfence `lib/IPTraf.php` 中 User-Agent / Referer XSS，但当前可访问的 Wordfence 源码镜像中 `IPTraf.php` 使用 `wp_kses($v['UA'], array())`，需要找到报告对应的准确插件版本和修复前代码，未完成前不计入已确认场景。
  - [HackerOne #362702](https://hackerone.com/reports/362702) 的 `express-useragent` XSS 报告 Resolution 为 Informative，PoC 依赖本地保存 HTML 后打开，不能当作服务端真实 XSS。
  - [HackerOne #130951](https://hackerone.com/reports/130951) 的 Referer XSS 报告为 Informative，不计入确认漏洞。

#### 本轮选型判断

1. **Nextcloud 25.0.4**：当前第一优先级 SaaS 主应用候选。已确认同一版本同时落在 CVE-2023-49792（X-Forwarded-For / 可信代理 / 登录限速）和 CVE-2023-32319（Authorization: Basic / WebDAV / 登录限速）的受影响范围内；有完整 Files、Sharing、WebDAV、Groupware 等业务，官方 Docker 镜像支持 SQLite，适合单容器验证。Host CVE-2016-9459 是 9.0.52 之前的历史版本问题，不能混算进 25.0.4。
2. **Concrete CMS 8.5.4**：当前第一优先级的并列候选。一个完整 CMS 业务可以覆盖 Host 密码重置配置风险、权限提升、SSRF、远程文件导入 RCE、IDOR、路径穿越、CSRF/XSS 等多条真实披露；需验证版本交集与单容器资源。
3. **Discourse**：论坛业务真实完整，XFH→XSS 有明确修复提交；需要核对 #260697 的同版本响应行为和缓存配置。
4. **WordPress 5.2.1 + Nginx Proxy Cache**：源码同时提供 Origin CORS 与 X-HTTP-Method-Override 的真实处理逻辑，可作为缓存攻击机制的开源替代复现；必须标明与 WordPress.com / GitLab / Mozilla 原始资产的区别。
5. **Weblate / RubyGems.org**：分别补充 XFF 身份/限速与标准 Forwarded 代理信任问题；评估依赖和单容器运行成本后再决定是否加入。
6. **GoAccess**：作为 User-Agent 日志二次处理的可选补充，不作为主要 Flag 链。

### F. Nextcloud Server — 新增高优先级候选

- 官方源码：[nextcloud/server](https://github.com/nextcloud/server)；官方产品定位是自托管内容协作平台，包含 Files、Talk、Groupware、Office、Deck 等真实业务模块。
- **初步最佳版本交集：Nextcloud 25.0.4**。源码与公告核对后，这个单一历史版本同时落在两条真实 HTTP 请求头漏洞的受影响范围内：
  | 报告 / CVE | 请求头与业务 | 版本与源码依据 |
  |---|---|---|
  | [HackerOne #2230915 / CVE-2023-49792](https://hackerone.com/reports/2230915) | `X-Forwarded-For` 在可信代理场景下被错误解析，攻击者可改变应用看到的客户端 IP，绕过登录暴力破解保护 | 受影响范围包含 25.0.0 至 25.0.13.3，25.0.13.4 修复。25.0.4 的 `lib/private/AppFramework/Http/Request.php::getRemoteAddress()` 从 XFF 链头部选择首个有效 IP；修复 PR [#41526](https://github.com/nextcloud/server/pull/41526) 反向遍历头和 IP 列表，并跳过可信代理 |
  | [HackerOne #1879549 / CVE-2023-32319](https://hackerone.com/reports/1879549) | WebDAV 使用 `Authorization: Basic` 进行认证时，用户名登录分支缺少失败尝试登记，导致该入口的密码尝试没有按预期限速 | 25.0.4 仍受影响；25.0.5 修复。25.0.4 的 `lib/private/User/Session.php::logClientIn()` 在非邮箱用户名登录失败后提前返回，未调用 `registerAttempt()`；PR [#37227](https://github.com/nextcloud/server/pull/37227) 将该分支改为统一处理失败登录 |
- **版本交集结论：** 25.0.4 同时早于 CVE-2023-32319 的 25.0.5 修复版，也早于 CVE-2023-49792 的 25.0.13.4 修复版。因此一个 Nextcloud 25.0.4 实例有望承载两个互相独立、均有公开报告的 Header / Authentication Challenge；需在隔离环境做最终人工复现。
- 另有历史 Host 头案例：[HackerOne #146278 / CVE-2016-9459](https://hackerone.com/reports/146278)：恶意 Host 值进入日志，管理员下载日志时因响应 MIME 类型处理不当，可能在特定浏览器中以 HTML 打开并执行注入内容。该漏洞影响 Nextcloud Server 9.0.52 之前版本，修复提交 [94975af6](https://github.com/nextcloud/server/commit/94975af6db1551c2d23136c2ea22866a5b416070) 将日志下载响应设置为 `application/octet-stream`。**它与 25.0.4 不属于同一受影响版本，不能把它标成 25.0.4 的原生漏洞**；可以作为同产品历史案例另行评估，或寻找同根因的其他现代开源项目。
- 边界澄清：[HackerOne #429747](https://hackerone.com/reports/429747) 的资产是 `help.nextcloud.com`，报告描述该站点的 X-Forwarded-Host 缓存投毒；它不是 `nextcloud/server` 源码漏洞，不能计为 Nextcloud Server 核心漏洞。若需要该场景，应按实际站点技术栈（可能是独立论坛/代理配置）单独确认。
- 单容器可行性：Nextcloud 官方 Docker 镜像默认支持 SQLite；官方产品本身具备完整文件、分享、账户、群组、WebDAV、日历/联系人等业务。可以把官方 Nextcloud 代码和 SQLite 放在单容器中；如需真实代理场景，可在同一容器内增加 Nginx 作为入口进程并代理到 Nextcloud Apache/PHP 服务，仍保持一个镜像、一个容器，不使用 Compose。
- 研究判断：**Nextcloud 25.0.4 现在是最值得优先验证的 SaaS 主应用候选**。它不是覆盖全部 Header 类别的单一解；Origin/CORS、XFH cache、HTTP desync 等仍需进一步寻找真实应用/代理案例，不应为了“全覆盖”直接在 Nextcloud 中虚构漏洞。

## 8. 单容器中的项目组合策略

最终可以把多个真实 Web 项目组合在一个 Docker 容器中：

- 每个应用保留自身的业务页面、认证和数据模型。
- 每个应用通过不同端口提供服务；需要研究反向代理行为时，再由统一代理转发到相应端口。
- 对真实案例依赖的缓存、CDN 行为，在本地使用可控的代理/缓存配置复现，并明确记录与原生产环境的差异。
- 多个项目可以共享兼容的数据库服务或公共运行时，但不能为了共享而改写项目核心业务。
- 如果某个项目的版本、依赖或服务无法在同一容器内可靠运行，先评估精简、隔离依赖或替换项目；不得直接退回 Docker Compose。

## 9. CI 与验收原则

本研究计划不另行定义或覆盖 AttackBoxModule 全仓库的 CI 合并门禁。具体 Lab 实施时，按当前仓库 `AGENTS.md`、`docs/LAB_PRODUCTION_PLAYBOOK.md` 及该 Lab 的测试要求执行；如规范存在冲突，先核对最新 `main`，并遵循 `AGENTS.md` 中的优先级说明。

- 对每个候选分别记录源码/配置核验、容器工程检查、正常业务测试和真实漏洞利用验证，不能把其中一种描述成另一种。
- 对每个 Flag/Challenge 记录实际执行过的验证和证据；未执行的真实利用路径必须明确标注未验证，不得写成 PASS。
- Flag Manifest、靶机初始化数据和 Challenge `quiz.answer` 的一致性，按仓库现行 Flag/PR 流程处理；同一版本重建和重启必须保持答案稳定。
- 工程检查可以通过容器命令、数据库查询或文件检查验证初始化、Flag 写入、权限和服务状态，但不能冒充玩家侧真实利用。
- 不得为通过 CI 删除正常业务、增加测试后门或伪造成功响应。

## 10. 执行顺序

### 第一阶段：完善真实报告库

- 扩展检索 HackerOne 与其他公开披露，按上述覆盖矩阵收集请求头漏洞。
- 对每条报告标注原始业务、请求头、根因、影响、严重性、披露状态和源码可得性。
- 去除重复报告、无可复现细节或仅为误报/Informative 的候选，必要时保留为背景资料。

### 第二阶段：确定可复现项目与版本

- Nextcloud 25.0.4、Concrete CMS 8.5.4、Discourse、WordPress 5.2.1 等项目继续作为真实漏洞事件和业务机制的研究来源，不再默认将它们全部部署为最终运行时应用。
- 先建立 30+ 真实报告驱动的 Header 场景候选库，按模块映射到单一 SaaS 的业务流程；审查 nextjs/saas-starter 等开源骨架，确认许可证、依赖、SQLite 适配和自托管能力。
- 锁定骨架后先完成完整正常业务，再按已核验的报告逐批实现漏洞机制；代理/缓存/协议问题由真实 Gateway 组件承载。
- 逐一定位受影响版本、修复提交、依赖和部署配置。
- 评估每个项目可以复现的漏洞数量，决定一个项目内的 Challenge/Flag 拆分。
- 对无源码事件寻找业务相近的开源替代项目。

### 第三阶段：实现一个容器内的真实业务合集

- 先完成项目与端口规划，再确定运行时、数据库、代理和缓存组合。
- 真实应用优先，业务完整性优先；不要为减少依赖而删除漏洞利用所需的真实功能。
- 统一 Flag 初始化、健康检查、启动脚本和镜像构建。

### 第四阶段：逐项目验证与交付

- 对照原始报告复现漏洞，记录原始请求/响应和利用结果。
- 检查正常业务功能、用户可发现性和页面完整性。
- 验证 Flag 与 Challenge 答案一致。
- 输出每个项目的报告索引、源码版本、修复依据、复现说明、端口和 Flag 数量。
- 完成研究和验证后再集中整理交付，不为每一个小调查拆分大量无必要的 PR。

## 11. 完成标准

本研究计划只有在以下条件满足时才算完成：

- 有一份覆盖主要 HTTP 请求头攻击面的真实披露案例库。
- 每个正式制作的漏洞都能追溯到真实报告、公开安全事件或可靠修复记录。
- 每个项目都有明确的官方源码/版本依据，或明确记录的开源替代实现。
- 一个项目可覆盖多个真实漏洞、多个 Challenge 和多个 Flag。
- 最终所有 Web 项目运行在一个 Docker 容器内，不使用 Docker Compose。
- 业务功能真实、完整、可供学员探索；不存在为了展示漏洞而制造的假业务。
- 每条利用路径经过隔离环境验证，Flag 与平台配置一致。
