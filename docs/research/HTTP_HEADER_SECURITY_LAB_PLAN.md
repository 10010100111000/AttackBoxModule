# HTTP Header Security Lab 研究计划

> 归档位置：AttackBoxModule。创建日期：2026-12-05。

> 状态：确定采用自研轻量教学应用；以真实漏洞事件为依据，直接实现清晰、可发现、可复现的 Header 漏洞场景  
> 目标：制作一个轻量、正常业务可用的教学型企业管理应用，集中覆盖大量 HTTP 请求头、代理信任、缓存与协议解析漏洞。  
> 约束：一个 Docker 镜像、一个 Docker 容器；不使用 Docker Compose；优先单应用、单数据库、真实 Nginx Gateway。

## 1. 项目目标与原则

本项目是**自研的教学型 Web 应用**，不是商业 SaaS，也不是 bWAPP 式漏洞菜单。目标是在一个轻量、正常可用的企业管理业务中，提供大量清晰、直接、容易观察请求/响应差异的 HTTP Header 漏洞场景。

核心原则：

1. **教学优先、业务真实**：不追求复杂商业功能。只实现用户、团队/部门、项目/任务、文件分享、API、通知和审计等必要业务，让漏洞自然发生在真实流程中。
2. **可以手写漏洞实现**：不再为了复刻原产品而引入多个大型项目。我们可以直接编写简单、清晰、可控的易受攻击代码。
3. **真实案例作为依据**：正式场景尽量映射 HackerOne 报告、CVE、安全公告、厂商修复提交或可信研究；允许做教学型机制复现，但必须标注“机制复现”，不能冒称原产品源码复现或原产品 CVE。
4. **漏洞直接、明确**：每个场景应让学员能通过正常业务操作、浏览、Burp/HTTP 客户端观察和验证；不设计无意义的隐藏参数、复杂前置条件或纯猜谜式 Flag。
5. **不为漏洞牺牲正常功能**：登录、密码重置、邀请、项目、文件、API、审计等页面和操作必须真实可用。漏洞是这些业务中的实现缺陷，不是单独摆放的演示按钮。
6. **一个应用覆盖多个漏洞**：统一用户、角色、数据库、UI 和路由。每个业务模块可承载多个独立 Challenge 和 Flag。
7. **协议层使用真实组件**：HTTP/2、请求走私、代理解析差异不能靠伪造接口模拟；需要真实 Nginx/Apache/其他代理与后端组合，并作为进阶专题。
8. **漏洞与修复可对照**：每个场景保留易受攻击实现、对应的安全修复说明和关键请求/响应证据；教学版本默认运行易受攻击配置，不暴露到真实生产环境。
9. **Flag 简单稳定**：遵循 TryToPwn 现有 Flag 格式；每个场景按学习目标设置一个或多个 Flag。重启、重建后 Flag 稳定。
10. **先覆盖，再打磨**：先完成 20–30 个简单、真实机制驱动的基础场景，再扩展复杂缓存和协议专题；不先做庞大商业功能。
11. **单容器优先**：一个 Docker 镜像、一个容器，不使用 Docker Compose。默认一个 Node 应用、一个 SQLite 数据库和一个 Nginx 入口。

## 2. 明确范围与排除项

### 纳入

- Host / Authority：密码重置、邀请邮件、绝对 URL、虚拟主机和租户路由。
- Forwarded / X-Forwarded-*：Host、Proto、Port、For、Prefix，以及代理链和可信代理边界。
- IP 身份：X-Forwarded-For、X-Real-IP、Proxy-Client-IP、Client-IP 与限流、白名单、审计记录。
- Origin / CORS / Referer / Sec-Fetch：跨域信任、凭据、来源校验和 CSRF。
- Cache：缓存键遗漏、Vary 不完整、Host/Origin/Method 相关缓存污染、Cache Deception。
- Method / Path Override：X-HTTP-Method-Override、X-Original-URL、X-Rewrite-URL、X-Forwarded-Prefix。
- Header Sinks：User-Agent、Referer、Host、XFF 等进入日志、HTML、邮件或响应头产生的 XSS、日志污染和响应头注入。
- Protocol：重复头、HTTP/1.1 与 HTTP/2 转换、Content-Length / Transfer-Encoding、Request Smuggling。此类列为进阶场景，必须依赖真实协议组件。

### 排除或限制

- 不制作 Nginx 自身 CVE；Nginx 仅作为真实代理、缓存和协议入口。
- 不制作 bWAPP 式“漏洞分类目录页”或只有一个按钮的假业务。
- 不要求完整复刻某个商业 SaaS；不实现支付、计费、复杂 SSO、多微服务等与学习目标无关的功能。
- 不把仅有理论可能、缺乏公开依据或无法稳定复现的 Header 变体计为正式漏洞。
- 不将机制复现冒称为原始产品的 CVE。
- 不把 HTTP Request Smuggling 简化成普通 Express 路由漏洞；需要真实代理和后端解析差异。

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

## 3.1 自研教学应用设计

### 产品定位

暂定名称：**HeaderLab**。这是一个虚构企业内部协作/运维管理平台，具有可正常使用的用户和管理员流程。界面以中文为主，方便学员理解业务；漏洞利用请求和响应保留原始 HTTP 语义。

### 技术栈（第一版锁定方向）

- **Node.js 26 LTS**：使用受支持的 LTS 运行时，不采用 Alpha 版本。
- **Node.js 原生 `node:http`**：直接处理请求行、请求头、路由和响应，减少框架中间层，便于学员看懂漏洞根因。
- **Node.js 原生 `node:sqlite`**：不额外部署数据库或引入 ORM；一个本地数据库文件，初始化简单，适合单容器。Node 26 中该 API 为 Release Candidate，第一版只使用基础 Database/Statement API，并通过 CI 固定版本验证。
- **原生 HTML 模板函数**：服务端直接渲染页面，不拆 React/Vue 前后端，不引入 EJS 等模板依赖。
- **Nginx**：真实反向代理、Host/Forwarded 头透传、缓存和协议入口；不制作 Nginx 自身 CVE。
- **Bootstrap / Tabler 风格的本地静态 UI**：以现成样式为主，避免把时间花在复杂前端工程。
- 所有依赖固定版本和 lockfile；最终版本以构建验证时的稳定版本为准。

Node 26 在 2026-10 已进入 LTS；Node 官方提供 `node:http` 与 `node:sqlite`，无需额外 Web 框架、模板引擎、ORM 或数据库驱动。`node:sqlite` 在 Node 26 为 Release Candidate，必须在目标镜像和 CI 中固定 Node 26 小版本并验证。参考：[Node.js Releases](https://nodejs.org/en/about/previous-releases)、[Node.js SQLite API](https://nodejs.org/api/sqlite.html)。

### 业务模块（控制在教学所需范围）

| 模块 | 正常功能 | 主要 Header 攻击面 |
|---|---|---|
| 账户与登录 | 登录、登出、密码重置、会话、登录保护 | Host、X-Forwarded-Host/Proto、XFF、Origin、Referer、Cookie、Authorization |
| 团队与权限 | 部门、成员、角色、管理员、成员邀请 | Host、Forwarded、代理身份头、XFF、Method/Path Override |
| 项目与任务 | 项目列表、任务、评论、附件 | Origin、Referer、Method Override、缓存 |
| 文件与分享 | 上传、下载、预览、公开分享链接 | Host、Forwarded、Range、Content-Disposition、Cache |
| API 与 Webhook | API Token、API 查询、Webhook 配置与回调 | Origin、Authorization、XFF 限流、Forwarded、Method Override |
| 通知与邮件 | 邀请邮件、重置邮件、站内通知 | Host、X-Forwarded-Proto/Port、CRLF（仅纳入有依据的场景） |
| 审计与管理 | 登录历史、操作日志、管理员查看、日志导出 | User-Agent、Referer、Host、XFF、X-Request-ID |

不做多租户 SaaS 的复杂计费、第三方托管登录、微服务、独立消息队列等功能。先保证上述页面和业务操作完整。

### 目标场景规模

第一阶段目标为 **20–30 个清晰的基础场景**，第二阶段再扩展至 30+。数量是实现目标，不代表已确认漏洞数。正式场景必须在证据表中标注来源和复现状态。

初步拆分：

1. Host / URL 生成：重置链接 Host 投毒、邀请链接 Host 投毒、X-Forwarded-Host 污染绝对 URL、X-Forwarded-Proto HTTPS 判断错误、X-Forwarded-Port 重定向/缓存污染。
2. 代理 IP 信任：XFF 限流绕过、XFF 审计 IP 伪造、X-Real-IP 优先级错误、Proxy-Client-IP 信任、代理链解析错误。
3. Origin / Referer：任意 Origin 反射、凭据 CORS 错误、Origin allowlist 匹配错误、缺少 Vary: Origin、Referer CSRF 校验绕过。
4. Cache：Host/XFH 缓存键遗漏、Origin 缓存污染、XFP/Port 缓存污染、Method Override 导致 HEAD 空响应污染、Cache Deception、Accept-Language 变体遗漏。
5. Method / Path：X-HTTP-Method-Override 绕过方法限制、X-Original-URL 认证路径不一致、X-Rewrite-URL 路由混淆、X-Forwarded-Prefix 路径生成错误。
6. Header Sink：User-Agent 管理日志 Stored XSS、Referer 审计记录 Stored XSS、Host 日志 HTML 注入、XFF 日志伪造、X-Request-ID 输出注入。
7. 进阶协议：重复请求头解析差异、HTTP/2 :authority 与 Host 不一致、CL/TE 请求走私、代理与后端 Content-Length 解释差异。需要独立的真实代理/后端组合和单独验收。

以上每一项均为候选。若找不到真实报告/可信研究或无法稳定复现，应降级为补充练习，不冒充真实事件。

### 教学体验要求

- 每个漏洞都落在正常业务路径中，不提供“点击这里触发漏洞”的专用按钮。
- 学员可以从页面、表单、正常功能、前端资源或 API 文档合理发现入口。
- 关键页面必须有真实列表、详情、创建/编辑/删除和正常状态变化；不允许关键按钮点击后 404/503。
- 每个场景都提供可重置的数据和稳定 Flag，不能依赖外网、真实邮件服务或第三方 API。
- 教学文档说明漏洞原理、请求头作用、预期观察点和修复方向；不直接把利用答案暴露在应用首页。

## 4. 单容器部署约束

- 一个 Docker 镜像、一个 Docker 容器，不使用 Docker Compose。
- Node/Express 应用监听容器内部端口（例如 3000），Nginx 监听对外端口（例如 80）并代理到应用。
- SQLite 数据库、上传文件和 Flag 初始化数据存放在明确的数据目录；使用 Docker volume 保留需要持久化的数据。
- 默认只对外暴露 Gateway 端口；不把后端调试端口或绕过代理的端口暴露给学员。
- Nginx、Node 应用由容器入口脚本统一启动和停止；确保子进程退出时容器状态正确。
- 使用多阶段构建；运行镜像仅保留 Node 运行时、Nginx、应用产物和必要静态资源。
- HTTP/2 / Request Smuggling 等进阶场景只有在确实需要时才加入真实后端组件，不为它们提前堆叠复杂服务。
- Healthcheck 检查 Nginx、Express 关键路由和数据库读写；Flag 初始化在重启/重建时保持稳定。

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

> 本节中的 Concrete CMS、Nextcloud、Discourse、WordPress、Weblate、RubyGems 等项目仅作为真实漏洞事件与源码研究来源，不代表最终靶机需要部署这些完整项目。最终运行主体为 HeaderLab 自研教学应用。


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

## 8. 最终运行结构

本项目不再部署 Nextcloud、Concrete CMS、Discourse、WordPress、Weblate 等多套完整产品。它们保留为真实漏洞事件、源码和修复机制的研究来源。

最终运行结构：

- 一个 HeaderLab 教学型应用（Express + EJS）。
- 一个 SQLite 数据库文件。
- 一个真实 Nginx Gateway，承载代理头、Host 路由、缓存和协议入口。
- 需要进阶协议复现时，可在同一容器内增加真实的后端 HTTP 组件；必须记录其版本和配置。
- 一个 Docker 镜像、一个 Docker 容器，不使用 Compose。
- 不把不同漏洞写成几十个独立微服务；它们共享真实业务页面、用户、角色、日志和数据。

## 9. CI 与验收原则

本研究计划不另行定义或覆盖 AttackBoxModule 全仓库的 CI 合并门禁。具体 Lab 实施时，按当前仓库 `AGENTS.md`、`docs/LAB_PRODUCTION_PLAYBOOK.md` 及该 Lab 的测试要求执行；如规范存在冲突，先核对最新 `main`，并遵循 `AGENTS.md` 中的优先级说明。

- 对每个候选分别记录源码/配置核验、容器工程检查、正常业务测试和真实漏洞利用验证，不能把其中一种描述成另一种。
- 对每个 Flag/Challenge 记录实际执行过的验证和证据；未执行的真实利用路径必须明确标注未验证，不得写成 PASS。
- Flag Manifest、靶机初始化数据和 Challenge `quiz.answer` 的一致性，按仓库现行 Flag/PR 流程处理；同一版本重建和重启必须保持答案稳定。
- 工程检查可以通过容器命令、数据库查询或文件检查验证初始化、Flag 写入、权限和服务状态，但不能冒充玩家侧真实利用。
- 不得为通过 CI 删除正常业务、增加测试后门或伪造成功响应。

## 10. 执行顺序

### 第一阶段：建立教学场景清单

- 从已研究的 HackerOne、CVE 和开源修复记录中筛选 20–30 个简单、明确的请求头漏洞机制。
- 为每个场景记录真实来源、漏洞根因、业务入口、需要的角色、请求/响应观察点、Flag 位置和修复方法。
- 区分“原产品源码复现”“真实机制复现”和“进阶协议专题”。

### 第二阶段：搭建 HeaderLab 正常业务

- 初始化 Express + EJS + SQLite 项目。
- 完成登录、用户/角色、团队、项目/任务、文件分享、API/Webhook、通知和审计页面。
- 使用真实 Nginx 作为入口，配置基础代理和健康检查。
- 先确认正常流程完整，再植入漏洞。

### 第三阶段：逐批植入漏洞

- 按 Host / Forwarded / IP / Origin / Cache / Method-Path / Audit 顺序实现。
- 每批场景单独保留易受攻击代码、复现说明和修复对照。
- 直接、清晰地实现漏洞根因，但保持正常业务上下文；不要为每个场景创建单独假页面。
- 复杂的 HTTP/2 / Request Smuggling 放到最后，使用真实组件。

### 第四阶段：验证和交付

- 验证正常业务流程、页面导航和关键表单。
- 对每个场景记录实际请求/响应、利用结果、Flag 和复位方式。
- 验证镜像构建、容器启动、Healthcheck、端口、SQLite 持久化和 Flag 稳定性。
- 完成一批后集中整理提交和文档，不为每个小场景拆分大量 PR。

## 11. 完成标准

- 有一份 20–30 个基础场景、并可扩展至 30+ 的请求头漏洞清单。
- 每个正式场景都记录真实报告/安全研究依据，或明确标注为机制复现。
- HeaderLab 的用户、团队、项目、文件、API、通知和审计业务可正常使用。
- 漏洞入口来自正常业务流程，不是独立漏洞演示按钮或空壳接口。
- 所有场景可以在隔离环境中稳定复现，Flag 与平台配置一致。
- Nginx / HTTP 协议相关场景使用真实组件，不使用伪造解析器。
- 最终一个 Docker 镜像、一个 Docker 容器，不使用 Docker Compose。
- 镜像精简、健康检查有效、关键页面没有明显 404/503、重启后数据和 Flag 按设计保留。



本研究计划只有在以下条件满足时才算完成：

- 有一份覆盖主要 HTTP 请求头攻击面的真实披露案例库。
- 每个正式制作的漏洞都能追溯到真实报告、公开安全事件或可靠修复记录。
- 每个项目都有明确的官方源码/版本依据，或明确记录的开源替代实现。
- 一个项目可覆盖多个真实漏洞、多个 Challenge 和多个 Flag。
- 最终所有 Web 项目运行在一个 Docker 容器内，不使用 Docker Compose。
- 业务功能真实、完整、可供学员探索；不存在为了展示漏洞而制造的假业务。
- 每条利用路径经过隔离环境验证，Flag 与平台配置一致。
