# Web Injection Teaching Lab — 漏洞点与页面规划
> 状态：PHP-01 至 PHP-09 第一轮、Apache CVE-2024-38475 / CVE-2024-38474 / CVE-2024-38476 / CVE-2023-25690，以及 SQL Injection 前六批均已实现。十个 MariaDB profile 的列级授权、行级访问边界和越权字段回归已通过专属 Docker Smoke。当前重点转为集成回归、依赖可复现性与发布前审查；Lab 仍未发布。
> 开发分支：`feat/web-injection-teaching-lab`
> 项目性质：自主设计的集中式教学 Lab，不是对某台 HTB / PG / THM 靶机的完整复刻。
> 当前不设计 Flag、Quiz 或玩家题面；SQL 专题已进入利用边界与数据暴露范围复核。
## 1. 项目边界
- 一个 Lab、一个 Linux/amd64 Docker 镜像、一个容器；不使用 Docker Compose，不拆分 Web 与数据库容器。
- 当前 PHP 基线固定为 PHP 7.4 + Apache。PHP 7.4 是教学兼容性选择，已结束官方支持；Apache 也固定为可复现的 Debian 包版本。镜像仅在隔离教学环境运行，不作为生产服务，不直接暴露公网。Apache 既是 PHP 前面的请求处理层，也是独立攻击面；通过现有商城路由、图片、文档、模板、CGI 和配置呈现，不拆成第二个靶场。
- 当前镜像包含 Apache、PHP 7.4.33 和 MariaDB 10.11.18，仍为单镜像、单容器，由容器内进程管理器统一管理，不使用 Docker Compose。PHP 漏洞场景的业务种子数据使用容器外不可直接访问的 JSON 文件；SQL 场景使用同容器内 MariaDB。
- 前端复用 Tabler 的必要静态组件。页面根据真实业务功能选择，不做完整商城，不要求所有实验共用一个页面模板。
- 不设 BASE 分类。HTTP 请求、Apache/PHP 执行身份、PHP 类型转换、文件权限、PDO/MySQLi、数据库权限等知识直接放进相关业务页面观察。
- Python、Node.js 暂不进入当前实现；只有后续知识点确实需要其原生运行时，才评估同容器扩展进程，不提前加入。
- PortSwigger、OWASP、PHP 官方手册及公开安全研究用于确定知识点和核对机制；不复制其练习页面、题面或完整答案。
## 2. 设计方法：从真实开发错误出发
每个漏洞点先回答以下问题，再决定页面：
1. 现实中用户为什么会使用这个功能？
2. 用户可控数据从哪个 HTTP 输入源进入？
3. PHP 代码中哪一行/哪类 API 将数据交给了哪个解释器或组件？
4. 漏洞的语法上下文和必要配置是什么？
5. 正常功能是否仍然真实可用？
6. 能否用可观察行为验证根因，并给出对应的安全实现？
参考依据优先级：官方源码/文档与固定版本 → CVE/厂商安全公告 → 公开源码审计和真实事故分析 → 可信安全研究。自设训练场景可以原创，但必须标注为教学设计，不冒称 CVE。找不到自然业务场景或真实执行路径的点先列为候选，不为了凑数量硬做。
## 3. 第一部分：PHP 应用与 PHP 生态漏洞
PHP-01 至 PHP-09 已完成第一轮实现；SQL 专题复用现有商城、账户、订单、报表和库存业务页面。各漏洞保持独立数据流，不为堆叠数量改变原有根因。
### 当前代码实现范围（第一轮）
已在 `labs/web-injection-teaching-lab/` 建立单容器应用骨架；当前代码状态以分支和对应 CI 为准。
- 运行环境：PHP 7.4.33 + Apache 2.4 + ImageMagick，单个 Docker 镜像和容器；Apache 启用 `mod_rewrite`、`mod_cgi`、`mod_status`、`mod_proxy` 和 `mod_proxy_http`。供应商库存后端是同一 Apache 进程的 loopback 内部 vhost（127.0.0.1:8081），不增加容器或独立服务进程。
- PHP 阶段数据：使用 `/var/lib/web-injection-lab/` 下的 JSON 种子数据；不启动数据库服务。进入 SQL 阶段时才把 MariaDB 加入同一容器。
- 现有业务页面：商品目录/详情（含供应商库存查询）、优惠码、商品文档预览、帮助中心、商品管理、商品图片上传、邮件模板预览、供应商 XML 导入、员工目录、账户与订单、月度销售报表/佣金公式、库存调整、支持工单和报表设置导入。
- 已写入的 PHP 漏洞根因：优惠码松散比较、文档路径穿越、帮助页动态 PHP include、商品图片缩略图目标路径未进行 Shell 转义、Twig SSTI、XXE（含 loopback OOB）、XPath Injection、PHP Object Injection / PHAR 元数据反序列化，以及销售佣金公式的 Legacy recursive-regex + eval。佣金公式只验证 ReDoS / PCRE recursion-limit 边界，不宣称 RCE。Apache CVE-2024-38475 文件系统路径映射、CVE-2024-38474 编码问号 Handler 混淆、CVE-2024-38476 CGI 内部重定向 Handler 混淆、CVE-2023-25690 mod_rewrite/mod_proxy 请求拆分。
- 图片处理使用真实 ImageMagick CLI；上传源文件路径和目标文件路径采用不同处理方式，目标路径来自上传文件名。缩略图尺寸从应用内部媒体处理配置读取；该文件不在 DocumentRoot 下，并用于 Apache 路径映射场景。商品原图另有预览副本，供管理员查看上传原件；同时生成无已知 MIME 扩展名的 `.preview` 供应商预览工件，复用现有商品编辑页和 CGI 预览网关验证 Apache Handler 混淆，不新增独立网站。
- 邮件模板预览使用 Twig 2.16.7；默认模板通过文件加载器渲染，编辑预览把表单中的模板正文交给 `createTemplate()` 编译，保留 SSTI 的真实数据流。
- 当前不设计 Flag、Quiz 或玩家题面；PHP、Apache 和 SQL 注入场景均已加入应用并由专属 Smoke Test 覆盖。Lab 镜像目录仍标记为 unpublished。
### 当前集成验证结果（2026-12-24）
专属工作流 `Web Injection Teaching Lab` 已完成真实 Docker 构建、容器启动、健康检查和完整 Smoke Test。普通 Lab 代码提交只触发这一条专属 Smoke；通用镜像 PR 矩阵排除本 Lab，workflow lint 只在工作流/校验脚本变更时运行，避免同一次改动重复构建。当前 PR #403 保持 Draft/open，不合并 main，也不发布 GHCR 镜像。

Smoke Test 已验证：
- PHP 7.4.33 + Apache + ImageMagick 的单镜像构建与健康状态。
- 商品目录、详情、优惠码、文档库、帮助中心等正常业务路径。
- 正常优惠码可用；PHP 7.4 松散比较分支仍保留类型混淆行为。
- 文档预览能够读取应用内部文件，验证 Path Traversal。
- 帮助中心动态 include 能加载帮助目录之外的 PHP 视图，验证 LFI。
- 管理员登录、商品图片上传、真实缩略图生成。
- 商品图片处理目标路径中的 Shell 命令替换行为：测试用无副作用的 `whoami` 替换文件名片段，并验证 ImageMagick 实际生成了替换后的输出文件。
- Apache CVE-2024-38474：原始 GIF 上传预览默认作为静态文件返回；带编码问号的请求通过 RewriteRule 将 PHP Handler 应用到 `.gif` 文件，验证嵌入的无害 PHP 标记被执行；切换到安全 vhost 后该标记不再出现。
- Apache CVE-2024-38476：商品上传流程生成无 MIME 扩展名的 `.preview` 工件；直接访问时为静态内容。受影响 CGI 网关返回本地 200 重定向，并把请求可控的 renderer Content-Type 传入内部重定向。直接访问受限的 `/server-status?auto` 返回 403；经 CGI 内部重定向到商品预览路径、将 Content-Type 设为 `server-status` 后可调用状态处理器；将其设为 `application/x-httpd-php` 时可执行工件内的无害 PHP 标记。安全 CGI 版本改用 302 客户端重定向并固定 Content-Type，同样请求只返回原始静态内容。
- Apache CVE-2023-25690：商品详情页的供应商库存链接经 Apache 反向代理到 loopback 内部 vhost。宽泛 RewriteRule 把用户可控 request-target 捕获值写入代理请求；CI 使用编码空格和 CRLF 构造请求拆分，使第二条 `/internal/warehouse-audit` 请求到达只在内部 vhost 存在的处理器并写入标记文件。切换到 SKU 白名单规则和 `[B,P,L]` 后，正常库存查询仍可用，同一请求不再触发内部标记。
- Twig 运行时版本检查、默认邮件模板渲染，以及编辑模板中的 `{{ 7 * 7 }}` 表达式求值结果 `49`；同时验证 Twig 2.16.7 的 macro/embed autoescape 传播、Sandbox 对对象属性和 `__toString()` 的限制。
- XXE：供应商 XML 导入可读取本地采购资料，并可经外部 DTD 触发 loopback HTTP 回连；Restricted XML 模式仍可导入正常订单，并拒绝 DOCTYPE / 外部实体。XPath Injection：员工目录搜索条件能够改变 XPath 查询结果。PHP Object Injection：旧版报表设置反序列化触发应用 gadget 文件写入；账户偏好恢复还覆盖 `.prefs` 对象注入、PHP 7.4 PHAR 元数据和 JSON 安全对照。
- Apache：正常商品图片通过 rewrite 路由提供；内部媒体 profile 直接访问为 404；易受影响的绝对路径 substitution 能读取 profile；切换到固定目录前缀与文件名白名单规则后，同一请求返回 404。
当前通过的 CI 覆盖 PHP-01 至 PHP-09（包括 Twig/Sandbox、XXE/OOB XXE、XPath、PHP Object Injection/PHAR、公式 Legacy eval 与安全解析器），Apache CVE-2024-38475 文件系统映射、CVE-2024-38474 编码问号 Handler 混淆、CVE-2024-38476 CGI 内部重定向 Handler 混淆、CVE-2023-25690 mod_proxy 请求拆分，以及 SQL Injection 前六批、十个 MariaDB profile、列级权限和行级越权边界。当前尚未发布镜像；Composer lock 未提交，仍是发布前依赖可复现性事项。
### PHP-01 — 优惠码 / 邀请码验证
**真实业务功能：** 用户提交优惠码、邀请令牌或一次性验证值，系统检查有效性并返回状态。
**主要漏洞点：**
- PHP 松散比较（`==` / `!=`）与严格比较（`===`）差异。
- 数字字符串、科学计数法样式字符串（例如 hash 比较中的 numeric-string 问题）。
- 表单数组输入与预期字符串类型不一致。
- 比较函数和类型转换带来的边界行为。
**要研究的实现差异：**
- PHP 7.4 的类型转换和比较语义；不要把 PHP 8 的行为套用到 PHP 7.4。
- `hash_equals()` 与普通比较的安全边界。
- GET/POST/JSON 输入在 PHP 中的类型表现。
**页面要求：** 不依赖 SQL 注入；验证数据可先放在静态配置或 PHP 数据结构中，避免把 SQL 问题混进这个实验。场景必须像真实优惠码/邀请验证，不做纯粹的“输入任意值触发魔术比较”页面。
**研究依据：** PHP Type Juggling 官方手册、OWASP 对 PHP loose comparison / magic hash / array input 的测试资料。
### PHP-02 — 文件预览与下载
**真实业务功能：** 用户查看帮助文档、发票、附件或导出文件。
**主要漏洞点：**
- Path Traversal：用户可控文件名或路径进入 `readfile()`、`file_get_contents()` 等文件 API。
- Local File Inclusion：用户可控值进入 `include()` / `require()`，使“读取文件”与“解释执行文件”产生不同结果。
- PHP Stream Wrapper：`php://filter` 等作为文件访问上下文的扩展；它是利用原语，不单独算一个根因。
- 路径规范化、目录边界检查、符号链接和允许目录设计。
**页面与利用点拆分：**
- 文档预览端点只读取文件，训练路径穿越与文件读取边界。
- 模板/帮助页加载端点只有在真实使用 PHP include 的情况下才承载 LFI。
- `php://filter` 放在 LFI/源码读取的高级变体中，不额外造一台“Wrapper 页面”。
**必须区分：** Path Traversal 不等于 LFI；`readfile()` 读取与 `include()` 执行不是同一行为。远程文件包含不作为默认目标，必须先确认 `allow_url_include` 和包装器配置真实允许。
### PHP-03 — 商品管理与商品图片上传
**真实业务功能：** 管理员或商品编辑人员创建/修改商品，填写名称、SKU、价格和描述，并上传商品主图。
**主要漏洞点：**
- 只信任客户端 MIME、文件扩展名或前端校验。
- 扩展名解析、双扩展名、大小写和 Apache handler 配置差异。
- 上传目录权限、Web 可访问性与 PHP 执行处理器配置。
- 文件名可控导致路径穿越、覆盖或冲突。
- 图片上传后的缩略图/尺寸转换流程对文件内容和元数据的二次信任。
**页面要求：** 直接在现有商品新增/编辑页面加入图片上传，不另造头像中心、客服附件中心或新闻投稿系统。商品列表和详情页使用处理后的图片，保证上传、预览、替换和删除形成正常业务闭环。不能默认假设“上传 PHP 文件就一定能执行”；是否能执行必须由 Apache handler、目录配置和真实文件落点决定。
**难度变化：** 基础 MIME/扩展名校验错误 → 文件名/路径处理错误 → Web Server 对上传目录的处理差异 → 图片进入缩略图/元数据处理器后的二次风险。
### PHP-04 — 邮件模板预览
**真实业务功能：** 客服或运营编辑通知邮件，预览最终发送内容。
**技术底座：** PHP + Twig（版本必须与 PHP 7.4 兼容并锁定依赖）。
**主要漏洞点：**
- SSTI：用户输入被拼接为模板源码，而不是作为模板变量传入。
- 模板上下文识别：区分普通字符串回显、HTML/XSS 与服务器端模板表达式执行。
- 模板对象/函数暴露面。
- Sandbox 策略、允许的标签/过滤器/函数和对象方法边界。
**页面要求：** 有固定模板与动态变量的正常邮件预览；另一个可编辑模板功能体现错误的“用户内容成为模板源码”数据流。必须真实调用 Twig，不允许自己写字符串替换模拟模板引擎。
**研究与实现结果：**
- 上游 Twig 3.11.3 的 Composer 元数据仍允许 PHP 7.4，但该旧分支不再是适合新项目的维护基线；当前 Twig 3.x 的 PHP 运行要求已提高。
- PHP 7.4 教学镜像采用安全回补分支 `se7enxweb/twig` v2.16.7（Git tag `v2.16.7`，固定源码提交 `70a818e34c9ba8d50dc527d865f07605b2aaf085`）。该 fork 的发布记录声明回补了对应 Twig 安全公告修复；它不是上游 `twig/twig`，依赖来源必须在教材中明确说明。
- Composer 依赖固定为 `se7enxweb/twig 2.16.7`、`symfony/polyfill-mbstring 1.33.0`、`symfony/polyfill-ctype 1.33.0`、`symfony/polyfill-php72 1.31.0`；Composer 2.2.34 仅用于构建期依赖安装，不进入最终运行镜像。
- 当前 `composer.json` 对直接依赖使用精确版本约束；Composer lock 文件在镜像构建时生成，尚未提交到仓库。发布前应把构建生成的 lock 文件纳入版本控制，进一步固定 dist/source 引用。
- 页面实现：GET 使用文件系统加载器渲染默认订单通知；POST 的 Legacy Preview 将管理员编辑的邮件正文交给 `Twig\Environment::createTemplate()` 编译，再使用订单上下文渲染。Smoke Test 已验证 `{{ 7 * 7 }}` 被执行并输出 `49`。
- 同一邮件预览业务增加 Restricted Sandbox Preview 作为安全对照：使用 Twig 2.16.7 fork 原生 `SandboxExtension` + `SecurityPolicy`，只允许 `if/for/set` 标签及有限展示过滤器；不允许模板函数、对象方法、对象属性访问或 `__toString()`。订单预览对象同时进入两种模式的上下文：Legacy Preview 可读取 `order.internalNote` 并调用 `__toString()`；Sandbox Preview 拒绝属性访问，并在数组 union 后通过 `join` 转字符串时拒绝 `__toString()`。Smoke Test 还验证 `constant()` 函数与 `include` 标签被拒绝。
- Legacy Preview 仍保留故意的 SSTI 数据流；Sandbox Preview 是同一业务的安全实现对照，不改变原漏洞入口，也不依赖 Twig 引擎 CVE。两种模式都启用 HTML 自动转义。
- Fork 安全回补已按发布提交和差异复核：2.16.7 将 Twig 3.32.1 的 CVE-2026-156285（embed 自动转义）、CVE-2026-156286（macro 自动转义）、CVE-2026-156287（嵌套/交错 sandbox 状态）和 CVE-2026-156288（数组 union / 算术结果的 `__toString()` 检查）回补到 2.x；2.16.6 还包含 CVE-2026-133764、-133767、-133768、-133770、-133771 的回补。当前 Smoke 验证宏和 embed 的 autoescape 策略，以及 CVE-2026-156288 的数组 union stringification 拒绝。CVE-2026-156287 的 Fiber 交错测试需要 PHP 8.1，当前 PHP 7.4 镜像仅核对源码实现，不声称运行时验收。参考 [Twig 2.16.7 security backport PR](https://github.com/se7enxweb/Twig/pull/4)、[SandboxExtension](https://github.com/se7enxweb/Twig/blob/2.x/src/Extension/SandboxExtension.php) 与 [SandboxNodeVisitor](https://github.com/se7enxweb/Twig/blob/2.x/src/NodeVisitor/SandboxNodeVisitor.php)。
**后续研究门槛：** 继续审查 fork 的 callable object / 自定义函数暴露面；当前 sandbox 上下文包含订单对象，但不允许读取其属性、调用方法或执行 `__toString()`，也未注册自定义函数。Fiber 交错 sandbox 行为尚未在 PHP 7.4 运行时验证。更高影响的模板表达式单独研究，不把 SSTI 与引擎 CVE 混为一谈。
### PHP-05 — 供应商订单 XML 导入
**真实业务功能：** 仓库员工上传供应商采购订单 XML，系统解析订单号、供应商、行项目和备注。
**技术底座：** PHP DOMDocument / XMLReader / SimpleXML 与 libxml。
**主要漏洞点：**
- XXE：外部实体解析与文件/网络资源访问。
- DTD 加载、实体替换、DTD 验证等解析选项的影响。
- 有回显 XXE 与 Blind/OOB XXE 的差异。
- XML 上传前后处理、错误信息和解析器配置。
**已实现并通过 Smoke：**
- 本地文件 XXE：`LIBXML_NOENT | LIBXML_DTDLOAD` 解析外部实体，读取容器内供应商成本文件并回显到订单备注。
- Loopback OOB XXE：外部 DTD 从 `http://127.0.0.1/internal/xxe.dtd` 加载；DTD 读取 `/tmp/xxe-proof.txt`，再向本地回调端点发送独立 HTTP 请求。回调只允许 loopback，外部直连返回 403。
- 这证明的是容器内部 HTTP 回连路径，不宣称外网 DNS/HTTP OOB；保留单容器，不新增服务进程或容器。
**配置依据：** 导入器显式启用 `LIBXML_NOENT` 与 `LIBXML_DTDLOAD`，不设置 `LIBXML_NONET`，因此允许外部 DTD 网络请求。内部 DTD 和回调端点由 Apache `<Location "/internal/"> Require local` 限制为本机访问。
**安全对照：** 同一导入页增加 Restricted XML Import：先拒绝 `DOCTYPE`，关闭 `resolveExternals` / `substituteEntities`，并使用 `LIBXML_NONET`；Smoke 验证正常订单在安全模式仍可导入，本地文件实体和外部 DTD 均被拒绝，外部 DTD 不产生 loopback 回调。Legacy 与 Restricted 两种模式复用同一订单业务和页面，不新增演示端点。
### PHP-06 — 员工目录 / XML 数据搜索
**真实业务功能：** 员工或供应商目录以 XML 保存，用户通过姓名、部门或编号查询。
**技术底座：** PHP DOMDocument + DOMXPath。
**主要漏洞点：**
- XPath Injection：用户输入改变 XPath 表达式语法，而不只是作为查询值。
- 字符串上下文、逻辑条件和认证/过滤查询的差异。
- XPath 变量/安全引用与直接字符串拼接的区别。
**必须区分：** XPath Injection 与 XXE 是不同根因。可以共享 XML 数据文件和 PHP XML 扩展，但应使用独立业务路由和独立查询代码，不能把两个漏洞混成一个“XML 注入”。
### PHP-07 — 商品图片处理与缩略图生成（复用 PHP-03 页面）
**真实业务功能：** 商品编辑人员在现有商品新增/编辑页面上传主图；系统为商品列表自动生成缩略图，为详情页保存较大尺寸图片。
**参考真实案例：** e107 2.3.5 的图片缩放处理器与 2.3.6 的修复差异。原代码在 ImageMagick 模式下把源文件路径和目标文件路径拼入 `convert` 命令；源文件参数使用了 Shell 转义，而目标文件路径没有得到一致处理。e107 2.3.6 对目标路径也进行了转义。我们只借鉴这个真实开发错误模式和“图片处理器是命令执行边界”的事实，不复刻 e107 的新闻投稿业务，也不把自制商城冒称为 e107 漏洞复刻。
**本项目采用方式：** 不新增页面、不新增新闻/投稿业务。直接扩展现有商品管理的图片上传能力，让同一张商品图片经过真实的格式/尺寸处理并生成列表缩略图。漏洞输入必须来自当前商品业务中自然存在的数据（例如商品图片文件名、商品标识或生成后的目标路径）；最终选择哪个字段，必须先通过真实代码数据流研究确认，不能为了注入随意把商品标题拼入 Shell。
**真实执行链：**
1. 商品编辑人员在商品表单中填写商品信息并上传图片。
2. PHP 接收上传文件，执行当前实现中的文件名生成和图片元数据检查。
3. 图片处理流程调用真实 ImageMagick CLI 生成缩略图/详情图。
4. 源文件路径、目标文件路径和尺寸参数进入 PHP 的进程调用 API；如果以 Shell 字符串构造命令，Shell 会解析整条命令。
5. 商品列表和详情页展示处理后的图片；页面不出现 Ping、Traceroute、Shell 或“命令测试”字样。
**主要漏洞点与递进：**
- 基础：理解 PHP 上传处理、文件名生成、外部程序调用和 Web 进程身份。
- 中级：检查命令字符串中每个参数的边界；理解只转义源文件、遗漏目标文件等不对称处理错误。
- 进阶：比较 Shell 字符串调用与参数数组调用，观察 Shell 元字符解析是否仍然发生。
- 高级：在没有命令输出的图片处理请求中研究 Blind Command Injection；只有正常业务本身能提供可靠观察信号时才加入时间差或受控回连。
- 相邻知识：如果真实 ImageMagick 调用在不经过 Shell 的情况下仍允许用户控制程序选项，再独立评估 Argument Injection；不能将它与 Command Injection 混为一谈。
**实现门槛：** 必须固定 ImageMagick 版本、PHP 调用 API、参数顺序、文件路径生成规则和运行用户。先复核 e107 2.3.5/2.3.6 的代码差异，再决定自制应用是否采用同一种根因；若为了安全和稳定简化了关键条件，应标为“受真实案例启发的教学实现”，不能声称复现 e107 CVE。图片处理必须真实执行，不能用伪造的缩略图结果或测试专用接口。
### PHP-08 — 备份 / 偏好设置恢复
**真实业务功能：** 客户导出并恢复仪表盘布局、主题和常用组件。
**已实现：** `/account/preferences.php` 同时接受三种备份格式：
- `.prefs`：Legacy Restore 直接调用 `unserialize()`，不限制允许类；应用自有 `DashboardPreferences::__wakeup()` 会把对象字段写入当前会话，演示对象注入导致的会话偏好篡改。
- `.phar`：PHAR 归档包含 `manifest.json` 和 `DashboardPreferences` 元数据；页面使用 `file_exists('phar://.../manifest.json')` 检查清单。在 PHP 7.4.33 中打开归档时会解析并反序列化元数据，从而触发同一个 `__wakeup()`。这与显式 `unserialize()` 是不同触发路径。
- `.json`：安全对照路径使用 `json_decode()`，并对白名单主题和组件名称做严格校验；未知组件会被拒绝。
**影响边界：** 这是应用自有备份对象的有限 POP 行为，当前可修改当前会话的主题和组件列表；没有证明命令执行或第三方依赖 RCE，不将其描述为真实库 gadget 或 CVE。
**版本条件与证据：** PHAR 元数据自动反序列化仅用于固定的 PHP 7.4.33 历史行为；PHP 8.0 起该自动行为已改变。PHP 7.4.33 源码 `ext/phar/phar.c` 的 `phar_parse_metadata()` 调用 `php_var_unserialize()`，归档通过 PHAR stream wrapper 打开时会解析 manifest；参考 [PHP 7.4.33 phar.c](https://github.com/php/php-src/blob/php-7.4.33/ext/phar/phar.c) 与 [PHAR metadata RFC](https://wiki.php.net/rfc/phar_stop_autoloading_metadata)。
**Smoke 覆盖：** 正常账户偏好页、`.prefs` 对象恢复、PHAR `file_exists()` 元数据路径、JSON 白名单成功恢复和未知组件拒绝。
### PHP-09 — 销售佣金公式预览：Unsafe Formula Evaluation / ReDoS
**真实业务功能：** 财务人员在月度销售报表中配置佣金公式，按收入金额预览应付佣金。
**公开源码依据：** YesWiki v4.6.5 的 `tools/bazar/fields/CalcField.php` 使用递归 PCRE 校验公式结构，随后将表达式交给 `eval()`；v4.6.6 改为 tokenizer + recursive-descent parser。参考 [YesWiki v4.6.5 CalcField.php](https://github.com/YesWiki/yeswiki/blob/v4.6.5/tools/bazar/fields/CalcField.php)、[v4.6.6 修复版](https://github.com/YesWiki/yeswiki/blob/v4.6.6/tools/bazar/fields/CalcField.php)、[CVE-2026-52778 / GHSA-px5m-h76g-p7p8](https://github.com/advisories/GHSA-px5m-h76g-p7p8) 与 [修复提交](https://github.com/YesWiki/yeswiki/commit/dd2bd8fb099de0d21504bda8a810693b3fcb8e52)。
**本 Lab 实现：** 复用 `/admin/sales-report.php`，增加佣金公式预览。Legacy 模式保留 YesWiki v4.6.5 的核心结构：tokenize / substitute numeric report values → recursive regex validation → `eval()`；Restricted 模式采用 v4.6.6 的 tokenizer + recursive-descent 思路，不调用 `eval()`。
**验收范围：** 两种模式均正确计算 `revenue * 0.05`；安全解析器拒绝未知函数；Smoke 在独立 CLI 子进程中关闭 PCRE JIT、将 `pcre.recursion_limit` 降至 16，并输入 2000 层括号，验证 Legacy 递归校验触发 PCRE recursion/backtrack limit。该测试不通过 HTTP 触发，不尝试崩溃 Apache worker。
**影响边界：** 公开 GHSA 确认递归正则可触发 ReDoS / PCRE stack exhaustion；其 RCE 描述依赖后续验证绕过，公开 PoC 段落并未给出已验证的通用绕过。本 Lab 只复现真实公式求值架构与受控递归限制失败，不宣称复现 YesWiki CVE，也不声称已证明 RCE。此教学实现的公式编辑入口受管理员认证保护，权限条件与 YesWiki 的 Bazar 表单权限不同。
**修复对照：** 不再使用正则表达式为 `eval()` 建立安全边界；安全实现使用明确 token、运算符白名单、仅暴露 `revenue` 变量的递归下降解析器，不支持任意 PHP 函数调用。

## 4. PHP 页面优先级与边界
建议先按以下顺序研究与制作，不代表必须一次全部实现：
1. PHP-01 优惠码/邀请码：类型转换与比较。
2. PHP-02 文件预览：Path Traversal、LFI、Stream Wrapper。
3. PHP-03 商品图片上传：校验、处理器与存储目录。
4. PHP-04 邮件模板预览：Twig SSTI。
5. PHP-05 XML 订单导入：XXE。
6. PHP-06 员工目录：XPath Injection。
7. PHP-07 商品图片处理：从现有商品编辑流程发现 Command Injection / Blind。
8. PHP-08 备份恢复：PHP Object Injection / PHAR。
9. PHP-09 销售佣金公式：已实现 Legacy eval 与安全解析器对照。
每个页面的漏洞点必须可独立描述为：业务输入 → PHP 变量/处理 → 危险 API/解释器 → 可观察影响。若一个页面只有一个不自然的参数框，或必须依赖人为硬编码的结果，重新设计场景。
## 5. Apache HTTP Server 层（顺带融入现有业务）
Apache 不单独建立网站或容器；它作为现有商城的 HTTP 处理层，与 PHP 应用共享同一入口和业务数据。优先选择能通过商品媒体、文档预览、帮助页和访问控制自然体现的漏洞。
### Apache-01 — mod_rewrite 文件系统路径映射
**状态：已实现并通过专属 CI。**
- 真实案例：CVE-2024-38475，Apache HTTP Server 2.4.0–2.4.59。当前镜像精确锁定 `apache2-bin=2.4.54-1~deb11u1`。
- 正常业务：商品占位图片通过 `/catalog-media/assets/product-placeholder.svg` 提供；vhost 先用固定 `/assets/` 映射处理正常图片，再保留旧式通用媒体路径回退。
- 漏洞配置：server/vhost context 中第二条 RewriteRule 的 substitution 直接使用首段为 backreference 的 `$1`；`MergeSlashes Off` 保留重复斜杠。请求可将绝对文件系统路径作为捕获值，Apache 2.4.54 的 prefix_stat 仅检查首段路径是否存在，可能跳过 DocumentRoot 前缀。
- 目标文件：`/var/www/html/app/private-media/catalog-media-profile.json`，由商品图片处理流程读取，位于 DocumentRoot 之外；直接 URL 访问为 404，但易受影响的 rewrite 路由可映射到它。
- 回归测试：正常商品媒体 URL 返回 SVG；直接访问内部 profile 返回 404；易受影响路由返回 profile 内容。随后 CI 在同一容器中切换到固定目录前缀、单文件名白名单的安全 RewriteRule，确认正常图片仍可访问、绝对路径映射返回 404。
- 版本边界：Apache 上游从 2.4.60 起加入 `UnsafePrefixStat` 前缀检查；Debian Bullseye 的安全回补版本为 2.4.61-1~deb11u1。当前实验固定使用旧包，只用于隔离教学，不用于生产或公网服务。
### Apache-02 — 编码问号与 RewriteRule Handler 混淆
**状态：已实现并通过专属 CI。**
- 真实案例：CVE-2024-38474，Apache HTTP Server 2.4.0–2.4.59。
- 业务落点：复用商品图片上传的原图预览功能。应用保存原图副本供管理员预览，正常 URL 将 GIF 当作静态图片返回。
- 漏洞配置：server/vhost context 的 RewriteRule 通过 backreference 匹配以 `.php` 结尾的请求，并使用 `H=application/x-httpd-php` 设置 PHP Handler。编码问号 `%3F` 在匹配与 substitution 阶段被不同处理，query-string 拆分截断了文件名后缀，Handler 却保留在原请求上。
- 回归测试：CI 上传带有无害 PHP 标记的 GIF；直接预览 URL 只返回静态文件内容，带编码问号的 URL 则触发 PHP Handler 并输出标记。切换安全 vhost（移除 Handler rewrite，预览目录继承 `php_admin_flag engine off`）后，同一请求不再执行标记。
- 修复边界：Apache 2.4.60 引入 `UnsafeAllow3F` 显式 opt-in 机制；不应在用户可控路径中随意启用。优先重构 URL，避免将编码问号带入 backreference。
### Apache-03 — CGI 内部重定向与 Handler Confusion
**状态：已实现并通过专属 CI。**
- 真实案例：CVE-2024-38476，Apache HTTP Server 2.4.0–2.4.59。
- 业务落点：复用商品图片上传和原图预览；旧供应商标签网关由本地 CGI 脚本生成本地重定向。上传流程额外生成无 MIME 扩展名的 `.preview` 工件，避免目标文件扩展名的 MIME 映射覆盖 CGI 返回的 Content-Type。
- 漏洞数据流：CGI 输出 `Location: /uploads/previews/<id>-supplier-label.preview` 与请求可控的 `Content-Type`。这里不依赖 CRLF/Header Injection；CGI 后端把一个不可信的 renderer 元数据值直接作为响应 Content-Type。状态为 200 且 Location 是本地路径时，`mod_cgi` 调用 `ap_internal_redirect_handler`；该函数把旧请求的 Content-Type 复制到新请求。由于目标扩展名没有 MIME 映射，Content-Type 保留并被用作 Handler。
- 可观察影响：将 Content-Type 设为 `server-status`，可以从一个不受 `<Location /server-status>` 限制的上传预览 URI 调用状态处理器；直接访问 `/server-status?auto` 仍因 `Require local` 返回 403。将 Content-Type 设为 `application/x-httpd-php`，可执行预览工件内的无害 PHP 标记。
- 应用侧对照：安全 CGI 版本不接受请求提供的 Content-Type，固定响应类型，并使用 302 客户端重定向，避免 Apache 在同一请求中进行内部 Handler 选择；CI 验证静态文件原始 PHP 源码仍在、执行标记不出现。
- Apache 平台修复：2.4.60 的 `ap_invoke_handler` 只在 `AP_REQUEST_IS_TRUSTED_CT(r)` 为真时才将 Content-Type 当作 Handler；CGI 响应头经 `ap_set_content_type()` 标记为不可信。当前 CI 在 2.4.54 上复现漏洞并验证应用侧缓解；没有把应用侧缓解冒称为已测试 2.4.60 二进制补丁。
- 版本范围：Apache 2.4.0–2.4.59；上游修复版本 2.4.60。当前实验固定 Apache Debian 包 2.4.54-1~deb11u1。
### Apache-04 — mod_proxy 请求拆分
**状态：已实现并通过专属 CI。**
- 真实案例：CVE-2023-25690，Apache HTTP Server 2.4.0–2.4.55 的特定 mod_proxy + RewriteRule/ProxyPassMatch 配置。
- 业务落点：商品详情页的“Check supplier availability”调用供应商库存网关。前端 Apache 通过 mod_proxy_http 代理到同一 Apache 进程监听的 loopback 内部 vhost 127.0.0.1:8081；内部 vhost 提供库存 JSON 和不对公网映射的仓库审计路由。没有 Docker Compose、第二容器或额外服务进程。
- 漏洞配置：宽泛 RewriteRule 把 /supplier-stock/(.*) 捕获值重新插入 http://127.0.0.1:8081/supplier-stock.php?sku=$1。用户可控 request-target 中的编码空格和 CRLF 被带入代理请求，导致后端请求拆分。
- 回归证据：正常 SKU 查询返回库存 JSON；公网前端直接访问 /internal/warehouse-audit 为 404；利用请求使内部 vhost 的审计处理器执行并创建 CI 标记文件。前端代理返回 HTTP 200，后端隐藏路由已被处理。
- 安全对照：固定 vhost 把捕获范围限制为 [A-Za-z0-9_-]+ 的 SKU，并使用 [B,P,L]；正常库存查询继续工作，同一请求拆分测试不再创建标记文件。该项验证的是安全配置对照，不冒称在旧 Apache 二进制上模拟了 2.4.56 的源码补丁。
- 上游修复：Apache 2.4.56 在 mod_rewrite 代理请求路径处理中拒绝控制字符和空格；Debian Bullseye 安全修复包为 2.4.56-1~deb11u1。当前实验固定 Apache 2.4.54-1~deb11u1，只用于隔离教学。
### Apache-05 — 配置与访问控制错误（持续融入）
这些不是 Apache CVE，必须标为配置错误，不冒称产品漏洞。
#### 已实现：Alias 与 `<Directory>` / `<Location>` 授权范围冲突
**状态：已实现并通过专属 CI。**
- 业务落点：商品详情页提供真实的技术规格书下载链接。规格书与供应商结算资料存储在 DocumentRoot 之外的 `/var/lib/web-injection-lab/product-files/`，通过 Apache `Alias` 映射到 `/product-files/`；没有新增网站或独立服务。
- 目录级策略：`<Directory "/var/lib/web-injection-lab/product-files">` 设置 `Require all denied`，默认拒绝整个文件存储目录；`Options -Indexes` 关闭目录索引。
- 错误配置：为了让商品规格书可以下载，旧配置额外添加了 `<Location "/product-files/"> Require all granted </Location>`。该 URL 规则覆盖了整个 Alias 路径，而不只是公开规格书目录。
- 根因：Apache 先合并 `<Directory>`，再合并 `<Location>`；后续配置段如果定义了新的授权规则，默认 `AuthMerging Off` 会以新规则替换前一段授权逻辑。因此 URL 层的 `Require all granted` 覆盖了文件系统层的拒绝规则。
- 可观察影响：公开规格书正常返回；内部供应商结算文件也能通过已知路径读取；目录索引仍被禁用。CI 对两种文件分别检查，避免把目录索引与文件授权混为一谈。
- 修复对照：移除宽泛的 `<Location>` 授权，只在真实公开目录 `/var/lib/web-injection-lab/product-files/public` 的 `<Directory>` 中授予访问；公开规格书仍返回 200，内部结算文件与私有目录请求返回 403。
- 该场景是 Apache 配置错误教学，不属于 CVE；重点是 URL 空间规则与文件系统规则的作用对象、合并顺序和授权替换语义。
#### 后续配置错误候选
- `DocumentRoot`、`Alias` 与目录映射边界。
- `Options`、`FollowSymLinks`、目录索引、符号链接。
- PHP Handler、CGI Handler、静态文件与脚本源码处理差异。
- 上传目录、内部文档目录、模板目录的 Apache 可访问性。
- `.htaccess` 与 `AllowOverride` 的实际作用范围。
这些配置点应复用商品上传、文档库、帮助中心等现有业务；同一配置不要为了制造多个点而重复计数。
### Apache 版本与镜像策略
- 当前基础镜像为固定 digest 的 `php:7.4.33-apache-bullseye`。它发布多年，不能假设其中 Apache 仍是安全版本。
- 当前 Dockerfile 将 APT 源改为 Bullseye archive 的 main，尚未显式加入 Debian security 源或执行 Apache 安全更新；因此实际 Apache package version 必须从镜像内 `dpkg-query` 读取，不能凭 tag 猜测。
- 2026-12-24 专属 CI 已实测：`Apache/2.4.54 (Debian)`，`apache2-bin=2.4.54-1~deb11u1`、`apache2-data=2.4.54-1~deb11u1`、`apache2-utils=2.4.54-1~deb11u1`；`mod_rewrite`、`mod_cgi`、`mod_status`、`mod_proxy`、`mod_proxy_http` 已启用。该包版本低于 CVE-2024-38475、CVE-2024-38476 和 CVE-2023-25690 的上游修复版本；具体漏洞仍需以请求链和行为回归为证，不能仅凭版本判定复现。
- Dockerfile 与专属 CI 精确检查 `apache2-bin=2.4.54-1~deb11u1`；2026-12-24 的 Apache 回归通过真实 Docker 构建、容器健康检查、正常媒体请求、内部文件直接访问阻断、易受影响重写映射和安全规则对照。
- 计划中的 CVE 复现必须显式固定易受影响的 Apache 包版本，并只在隔离 Lab 使用；不得把旧 Apache 镜像作为生产/公网服务。
- 如果基础镜像的 Apache 已经包含 Debian backport 修复，不能仅凭上游版本号宣称 CVE 可复现；要么采用可核实的未修复包，要么将该点改为配置错误教学，不强行伪造 CVE。
- 每个 Apache 实验都要同时验证正常路由、受影响路由、修复后配置/版本的对照行为。
## 6. 第二部分：SQL Injection
PHP 第一轮与 Apache 主要场景完成后，开始把 MariaDB 加入同一个 Lab 容器。数据库是现有商城的业务数据层，不另建第二个容器或第二套网站。
### SQL 阶段底座（2026-12-24）
- 数据库固定为 MariaDB 10.11.18，使用 MariaDB 官方仓库提供的 Debian Bullseye 构建包；软件包版本固定为 `1:10.11.18+maria~deb11`。
- 选择 10.11 LTS 而不是 Bullseye 自带的 MariaDB 10.5。注意：Debian 11 已结束常规支持，MariaDB 也已停止为 Bullseye 构建新包；这里固定最后可用的 Bullseye 构建，只用于隔离教学环境，不用于生产部署。
- MariaDB 监听 `127.0.0.1:3306`，不对容器外暴露数据库端口。Apache、PHP 与 MariaDB 由同一个容器管理；entrypoint 负责初始化、启动和等待数据库，再启动 Apache。
- 数据库 schema 为 `northstar`，商品目录迁移到 `products` 表，原 `products.json` 只作为初始种子来源。商品编辑功能通过 PDO 原生预处理语句更新数据库。
- PDO 连接默认使用 `PDO::ATTR_EMULATE_PREPARES=false`，并显式设置 `PDO::MYSQL_ATTR_MULTI_STATEMENTS=false`。这只是当前安全连接的默认设置，不代表所有 PHP MySQL 驱动都禁止多语句；Stacked Queries 不在本批实现，必须单独验证具体驱动与配置后再决定是否加入。
- PHP 7.4 基础镜像未预装 PDO MySQL 驱动，因此 Docker 构建显式执行 `docker-php-ext-install pdo_mysql`，并由构建检查与运行时健康检查双重验证。
### 数据库账户与权限边界（2026-12-24）
原来的 `northstar_app` 拥有整个 `northstar.*` 的 SELECT / INSERT / UPDATE / DELETE 权限，任何一个 SQL 注入点都可能借用这组宽泛权限访问其他业务表。现已移除该账户，改为十个按业务能力划分的数据库身份：
| PDO profile | 数据库权限 | 使用位置 |
|---|---|---|
| `catalog_read` | SELECT 商品公开列：`id/name/sku/category/price/description/image/spec_file` | 商品列表、商品详情、公开搜索 |
| `catalog_write` | 商品管理所需列级 SELECT / INSERT / UPDATE；allocator 仅读 `allocator_id/last_id`、更新 `last_id`；文件日志仅读/写所需列并清理日志行 | 管理员商品编辑、镜像种子写入 |
| `customer_auth` | SELECT `id/email/display_name/status`；仅 EXECUTE `verify_customer_password()`，不直接 SELECT `password_md5` | 客户登录查询；密码验证封装在 DEFINER 函数内 |
| `customer_orders` | SELECT `customer_id/order_number/status/total/placed_at` | 登录客户的订单列表 |
| `order_lookup` | SELECT 订单摘要列，以及客户 `id/email/display_name`；不含 `password_md5` | 访客订单查询 |
| `sales_report` | SELECT 订单 `customer_id/total/placed_at` 与客户 `id/email`；不含订单号、状态或密码验证值 | 销售报表及其 Blind / Error-based 注入场景 |
| `support_submit` | 仅 INSERT 工单 `email/order_number/subject/message`，不允许指定状态和创建时间 | 公开支持工单提交 |
| `support_review` | SELECT 工单展示列及客户 `id/email/display_name`；不含密码验证值 | 员工支持队列及 Second-order SQLi |
| `support_resolve` | SELECT 工单 `id/status`；仅 UPDATE `status` | 员工关闭支持工单 |
| `inventory_write` | SELECT 商品 `id/sku/name` 和库存展示列；仅 UPDATE 库存 `quantity/last_counted_at` | 库存盘点与调整 |
实现与验证：
- `lab_db(profile)` 按业务 profile 缓存独立 PDO 连接；各页面不再共享一个全库 CRUD 账户。
- Schema 初始化时先移除旧的 `northstar_app`，再为各 profile 清除已有授权并重新授予列级权限，避免旧授权残留。商品文件日志仅对 `catalog_file_operations` 保留所需的行清理 DELETE；业务商品、客户、订单、工单和库存表不授予 DELETE。
- 支持队列将只读的 `support_review` 与状态变更的 `support_resolve` 分开；关闭工单使用 PDO 预处理语句和 CSRF Token，数据库只授予 `id/status` 列 SELECT 与 `status` 列 UPDATE。
- 权限回归验证 `support_resolve` 能读取 ID / 状态并更新状态，但不能读取邮箱、修改邮箱/主题、插入或删除工单；Smoke Test 实际关闭刚提交的工单，并从 MariaDB 确认状态已持久化为 `closed`。
- 商品编辑只保留商品表必要列的 INSERT / UPDATE，不授予 DELETE；报表只读；工单提交只写入指定内容列，员工队列只读取；库存账户只能更新盘点数量与时间，不能改商品关联或补货策略。
- 健康检查改用 `inventory_write` 身份验证商品与库存数据可读，种子脚本使用 `catalog_write`。
- 新增 `tests/database-privileges.php`，分别验证各身份允许的正常操作与必须被拒绝的跨表读取、越权 UPDATE、INSERT 和 DELETE；新增负向断言覆盖只读客户/访客/报表 profile、只写工单提交 profile、只读工单审核 profile、工单状态列级 profile、库存更新 profile，以及 catalog writer 不得自行插入/删除 allocator 行。Smoke Test 同时确认旧的全库账户已不存在。
- **边界说明：** 这些是每条业务数据库连接的权限边界，不是 PHP 进程之间的秘密隔离。凭据仍存在同一个容器的 PHP 环境变量中；若攻击者已取得任意 PHP 代码执行能力，仍可能读取其他 profile 凭据。因此这项改造用于限制 SQL 注入连接的权限范围，不应被描述成能够隔离 RCE 的安全边界。
- **列级授权已生效：** 用户手动更新 `database/schema.sql` 与 `database/allocator.sql`；MariaDB 启动、健康检查及真实权限测试均通过。列级权限测试验证各 profile 的正常投影与未授权列拒绝，包括密码验证值、商品原图/旧预览/审计列、订单内部字段、工单状态/时间、库存补货策略与商品关联字段。
- **SQLi 利用边界 Smoke（2026-12-24）：** 新增真实 HTTP 请求，验证商品 UNION 不能读取 `original_image`；访客订单、销售报表及 Second-order 支持队列不能读取客户 `password_md5`；库存 UPDATE 注入不能修改 `reorder_point`，也不能通过子查询读取商品 `price`。拒绝由 MariaDB 列权限错误触发，业务库存值保持不变。
- **行级边界说明：** MariaDB 这些 GRANT 是列级权限，不是行级安全策略。当前 SQLi 可在获准列范围内跨行访问：访客订单注入可绕过邮箱条件，读取指定的另一客户订单摘要（演示数据中 Morgan 的订单 `NS-ORD-2026-1043`）；销售报表 Boolean SQLi 可聚合日期范围内两个客户的全部 3 笔订单；库存 WHERE 注入可把获准的 `quantity` 更新扩展到全部 6 条库存记录。Second-order 工单注入可让员工队列的客户关联查询返回与提交邮箱不匹配的客户公开显示名。客户认证改为 DEFINER 函数后，应用账户不能直接读取 `password_md5`，但可调用布尔验证函数；SQLi 仍存在在线密码猜测 oracle，且旧式 MD5 算法仍然弱，不把它描述成完整凭据隔离。
- **行范围回归（新增）：** Smoke 明确断言访客订单注入在不提供 Morgan 邮箱时仍能返回其指定订单；报表注入返回 `3 orders matched`；库存注入后由 MariaDB 直接查询确认 `quantity=99` 的记录数为 6。上述断言用于量化当前教学漏洞的行范围，不表示这些跨行访问已经被隔离。
- 用户已手动完成 `database/schema.sql` 与 `database/allocator.sql` 的列级 GRANT 修改。MariaDB 实际初始化、十个 profile 的正向查询和未授权字段拒绝测试均通过。
- 商品事务测试曾错误使用公开 `catalog_read` 读取管理员专用 original_image / legacy_preview / row_version；已将该测试连接改为 `catalog_write`。商品种子使用 `INSERT IGNORE`，不要求应用账户更新商品主键。
- 最新 SQLi 权限边界提交 `765a0e3` 的 Docker Smoke 与 Workflow Lint 均通过：商品 UNION 的 original_image、订单/报表/二次工单中的 password_md5、库存 reorder_point UPDATE 与 products.price 子查询均被数据库拒绝；原有 SQLi 成功利用测试仍通过。
- 客户凭据隔离正在推进：提交 `694baaf` 将登录查询改为调用 `northstar.verify_customer_password()`；`f443137` 在 schema 中创建 SQL SECURITY DEFINER 函数，并将 customer_auth 的权限改为公开列 SELECT + 函数 EXECUTE；`6b55536` 补充有效/无效密码验证、直接读取 password_md5 拒绝，以及其他 profile 不得执行该函数的测试。该设计仅隐藏哈希读取，不消除 SQLi 可调用函数进行在线密码猜测的 oracle；当前仍使用遗留 MD5。
- 最新客户凭据隔离代码提交 `6b55536` 的 Workflow Lint run `51606533361` 已通过，Docker Smoke run `51606533308` 已通过（MariaDB 初始化、正常客户登录、SQLi 认证绕过、密码验证函数正反向测试、直接读取 `password_md5` 拒绝、非认证 profile 执行函数拒绝均通过）。文档提交 `29878ca` 后触发的 Docker Smoke run `51606728163` 也已通过；镜像 Build / Health run `51606728099` 仍在执行，PR 事件下 Registry 登录、公开推送和 release metadata 跳过。
- 当前实际状态：列级数据库授权已生效；商品/订单/报表/工单/库存 SQLi 的未授权字段边界已通过真实 HTTP Smoke。客户认证密码验证值改由 DEFINER 函数读取，应用账户只有 EXECUTE；直接 SELECT 被拒绝，原有 SQLi 登录绕过仍可复现。
### 商品目录事务与文件补偿（2026-12-24）
**已实现并通过专项 Docker CI（最新代码提交 `ba74b5e`）。**
- 原 `lab_save_products()` 将整个目录的旧快照逐行 UPSERT；现改为 `lab_save_product()`，每次只插入或更新当前商品，避免编辑商品 A 时把商品 B 的陈旧数据一并覆盖。
- `products` 增加 `row_version`。编辑表单提交读取时的版本号；保存事务通过 `SELECT ... FOR UPDATE` 锁定目标行并比较版本。版本不匹配时返回冲突提示，不覆盖较新的修改。
- 单行 UPDATE 在同一个 InnoDB 事务内完成，并递增 `row_version`；INSERT 仍为单行事务。
- 图片上传、原图预览、旧版供应商预览和缩略图属于文件系统，无法与 MariaDB 共用一个 ACID 事务。现在在覆盖文件前先建立持久化操作日志 `catalog_file_operations`，并将备份文件放在 `LAB_UPLOAD_DIR/.transactions/<operation_id>/`。
- 所有商品编辑均通过 MariaDB 命名锁 `webinj-catalog-product-<id>` 串行化；不同商品使用不同锁。锁覆盖 pending journal 检查、备份、替换、数据库提交和失败恢复全过程，防止陈旧请求恢复掉另一请求已经提交的图片。数据库连接断开时命名锁由 MariaDB 自动释放。
- 获得商品锁后先按 `product_id` 检查遗留 journal：`prepared` 恢复旧文件，`committed` 保留新文件并清理备份，`rolled_back` 完成清理。恢复失败时拒绝本次商品编辑，避免在不一致文件状态上继续写入。
- 操作状态为 `prepared → committed` 或 `prepared → rolled_back`。商品行 INSERT / UPDATE 与日志状态切换到 `committed` 在同一个 MariaDB InnoDB 事务内提交；因此恢复程序能够判断文件变更是否随商品数据一起提交。
- 上传、转换或数据库提交失败时，恢复程序按日志清单恢复旧 source / preview / legacy preview / thumbnail，并删除原本不存在的新文件。新 journal 保存备份文件的 SHA-256，恢复前校验完整性；校验失败时保留 journal 并拒绝恢复，修复备份后可以重试。旧版无 checksum 的 journal 仍保持兼容。已提交的操作只清除备份，不回滚新文件。
- 多文件回滚先完整预检全部目标、备份与 checksum，再开始替换；某一备份损坏时不会先恢复其他文件而造成部分回滚。恢复临时文件会先移除已有普通文件，防止预置硬链接把写入重定向到其他文件。
- 文件目标与 `.transactions` 根目录逐级检查符号链接组件；未知名称的事务根目录条目、异常类型的根路径会被报告并阻止启动，不再被静默忽略。
- 新增 `scripts/recover-catalog-files.php`，entrypoint 在启动 Apache 前运行恢复：未提交的 `prepared` 操作执行回滚并标记 `rolled_back`；`committed` / `rolled_back` 操作清理备份后删除日志；同时清理创建备份目录后、写入数据库日志前发生中断所留下的孤立目录。恢复脚本输出结构化摘要：各状态处理数量、孤立目录清理数量、剩余 journal / 备份项数量和耗时；发现残留或异常项时启动失败。
- **一致性边界：** 这是可跨 PHP 进程 / 容器重启恢复的补偿日志，不是 MariaDB 与文件系统之间的分布式 ACID 事务。它依赖数据库日志和备份文件仍然可用；磁盘损坏、备份目录丢失或整容器数据层被删除不在本机制的恢复范围内。操作日志中的目标路径限定在 source / previews / thumbs 目录，并在恢复时重新校验。
**商品 ID 分配与生命周期：**
- 原 `product_id_sequence` 自增日志表改为兼容迁移来源；新增单行 `product_id_allocator`，仅保存 `last_id` 高水位。
- 分配时执行单条 InnoDB UPDATE：`last_id = LAST_INSERT_ID(last_id + 1)`。行锁保证并发分配严格递增；每次分配不新增记录，也不需要业务账户 DELETE 权限。
- 启动迁移先取旧序列表与现有商品 ID 的最大值，合并到单行 allocator，再清空旧表并撤销应用账户对旧表的权限。种子脚本同步商品最大 ID；reset 流程执行相同初始化。
- 专项测试覆盖：同商品锁互斥、不同商品锁独立、锁释放后可重新获取；商品编辑前按商品恢复遗留 prepared journal；单文件和多文件损坏备份均被拒绝且不改动现有文件，修复后恢复成功；未知事务根目录条目阻止启动；符号链接父目录被拒绝；硬链接临时目标不会修改无关文件；连续 ID 分配、单行高水位，以及重启时从旧自增表迁移高水位并继续分配更大的 ID。
- 旧 smoke 断言曾在迁移后继续读取已退役的 `product_id_sequence`，导致 run `51550138317` 失败；已改为读取 allocator 高水位。提交 `23f9913` 的完整 Docker Smoke run `51556956314` 已通过多文件、未知条目、符号链接父目录和硬链接恢复测试。最新提交 `ba74b5e` 进一步将事务根目录的逐级符号链接检查统一到恢复、准备和启动路径；其专项 Docker Smoke run `51557092327` 已通过。
### DELETE / 软删除评估
- 当前商品目录没有归档、下架或删除业务操作；订单也没有取消/删除工作流。支持工单使用 `open → closed` 状态流转。
- `ON DELETE CASCADE` 仅是外键关系的数据库行为，不代表应用存在删除功能；当前十个业务 profile 均没有 DELETE 权限。
- 因此本阶段不新增虚构的 DELETE / soft-delete 页面或 SQLi 场景。若未来增加真实的商品下架或订单取消流程，再依据其实际数据保留规则决定使用状态字段、软删除还是受控硬删除。
### 第一批：商品目录 SQL Injection
**已实现并通过专属 Docker CI：**
| 页面 / 业务功能 | 实际 SQL 上下文 | 状态 |
|---|---|---|
| 首页商品搜索 | 字符串拼接、`LIKE`、布尔条件 | 已实现 |
| 商品详情 | 数字型 ID 查询、UNION | 已实现 |
| 商品排序 | 动态 `ORDER BY` 表达式 | 已实现 |
| 商品分类筛选 | 字符串型条件拼接 | 已实现 |
实现要求与验证：
- 首页仍是原有商品目录页面；搜索、分类与排序都作用于真实 MariaDB 商品表，不新增独立演示网站。
- 搜索与分类查询故意将请求值拼接进 SQL；排序参数直接进入 `ORDER BY`。这些是明确的教学漏洞路径，不作为安全编码范例。
- 商品详情查询故意保留原始数字型 SQL 上下文，Smoke Test 使用无副作用的 UNION 查询证明可控查询结果进入正常商品详情模板。
- 管理员商品编辑仍使用 PDO 原生预处理语句，保证正常业务更新与漏洞查询路径清楚区分。
- CI 覆盖正常搜索、搜索条件注入、商品详情 UNION 注入，以及商品编辑/图片上传回归；同时继续运行 PHP、Apache 与 Alias 授权错误的既有测试。
### 第二批：客户账户与订单查询 SQL Injection
**已实现并通过专属 Docker CI：**
- 客户账户登录页 `/account/login.php`：邮箱和密码仍拼接进 SQL，保留认证绕过教学场景；密码验证移入 `SQL SECURITY DEFINER` 函数 `verify_customer_password()`，应用 profile 只获 EXECUTE，不再直接读取 `password_md5`。函数只返回布尔结果，但仍形成在线密码猜测 oracle；MD5 保留为旧式教学实现。Smoke Test 覆盖正常登录、认证绕过和数据库列权限拒绝。
- 客户账户页 `/account/index.php`：根据会话中的客户 ID 查询订单，使用 PDO 原生预处理语句作为安全对照。
- 访客订单查询页 `/track-order.php`：订单号和邮箱均进入字符串 SQL 上下文；Smoke Test 覆盖正常查询、订单号条件注入与邮箱条件注入导致的订单访问控制绕过。
- 增加 `customer_accounts` 与 `orders` 表及固定演示数据。MD5 是该旧式登录流程的遗留实现，不把弱密码哈希与 SQL Injection 根因混为一谈；本场景不冒称第三方产品 CVE。
### 第三批：销售报表 Blind SQL Injection 与支持工单 Second-order SQL Injection
**已实现并通过专属 Docker CI：**
| 页面 / 业务功能 | 实际数据流与 SQL 上下文 | 状态 |
|---|---|---|
| 管理员月度销售报表 `/admin/sales-report.php` | MariaDB 聚合查询；客户邮箱拼接进 WHERE 条件；页面只返回订单数与收入汇总 | 已实现 |
| 销售报表 Boolean-based Blind | 真假条件改变聚合结果数量，不返回匹配订单明细 | 已实现 |
| 销售报表 Time-based Blind | MariaDB `IF(..., SLEEP(1), 0)` 在查询条件中产生可测量延迟 | 已实现 |
| 客户支持表单 `/support.php` | 客户邮箱通过 PDO 预处理语句写入 `support_requests` | 已实现 |
| 员工支持队列 `/admin/support-queue.php` | 读取已存储的邮箱，再拼接进客户关联查询；二次使用时触发注入 | 已实现 |
验证重点：
- 销售报表只输出聚合数量与金额，不显示匹配订单记录；Smoke Test 分别验证真条件、假条件和时间延迟。
- 支持表单的 INSERT 使用 PDO 预处理语句，恶意邮箱在第一次写入时只是普通数据；员工打开支持队列时，系统才把已存储邮箱拼入新的 SELECT，验证 Second-order SQL Injection。
- 支持队列对工单内容进行 HTML 转义；本场景的漏洞是后续 SQL 使用不安全，不是存储阶段 SQL 注入，也不是 XSS。
- `support_requests` 表通过数据库 schema 初始化，Lab reset 会重新创建数据库与演示数据。
- 专属 Smoke Test 覆盖正常报表、Boolean 条件差异、Time 延迟、工单安全写入及后续客户关联结果。
### 第四批：库存调整 UPDATE Injection
**已实现并通过专属 Docker CI：**
- 新增 `inventory` 表，使用真实商品外键、库存数量、补货阈值和最后盘点时间。
- 管理员页面 `/admin/inventory-adjustment.php` 模拟供应商盘点后的库存校准流程。
- UPDATE 语句故意将 SKU 拼接进 `WHERE`，并将盘点数量拼接进 `SET`。
- Smoke Test 覆盖正常更新单条记录、数值字段 SQL 表达式注入，以及 SKU 条件注入将更新范围扩大到全部六条库存记录。
- 测试结束后恢复所有库存种子数量，并验证六条记录均恢复，避免测试污染后续回归。
- 库存种子依赖商品记录，因此由 `database/seed-inventory.sql` 在商品种子写入后执行；entrypoint 与 reset 流程保持相同顺序，健康检查也验证库存记录数。
### 第五批：商品详情数字型 Blind SQL Injection
**已实现并通过专属 Docker CI：**
- 复用商品详情页 `/product.php` 的原有数字型 ID SQL 查询，不新增演示页面或数据库表。
- Boolean-based Blind：`id=1 AND 1=1` 与 `id=1 AND 1=2` 分别产生 HTTP 200 / 404，测试只观察状态与页面是否存在，不直接读取注入表达式结果。
- Time-based Blind：数字型查询条件中使用 MariaDB `SLEEP(1)`，Smoke Test 验证响应延迟超过阈值。
- 这组测试与商品详情已有的 UNION 注入并存，分别覆盖数字型上下文的结果集注入与盲注观测。
### 第六批：销售报表 Error-based SQL Injection
**已实现并通过专属 Docker CI：**
- 销售报表 `/admin/sales-report.php` 捕获 `PDOException`，将数据库诊断信息经过 HTML 转义后显示在管理员页面；这形成真实的数据库错误回显通道，而不是单纯在服务器日志中记录错误。
- 注入点仍是原有客户邮箱字符串条件。使用 MariaDB `GROUP BY`、`RAND(0)` 与 `CONCAT()` 形成重复分组键，触发 MariaDB 1062 `Duplicate entry` 错误。
- 重复键错误文本包含被拼接的数据库表达式结果；Smoke Test 断言响应中存在错误码 `1062`、`Duplicate entry` 和当前数据库名 `northstar`。
- 成功的正常报表仍只返回聚合数量与收入；Boolean-based、Time-based 和 Error-based 三种观测方式都落在同一个真实报表业务流中。
- 错误消息使用 `lab_e()` 转义，因此这里验证的是数据库错误信息泄露，不是 HTML / JavaScript 注入。
**版本安全取舍：**
- 曾评估 `EXTRACTVALUE()` / `UPDATEXML()` 的 XPath 错误回显，但没有把它们作为本 Lab 的默认向量。
- MariaDB 问题跟踪 MDEV-40849 记录了 10.11 分支深层 XPath 谓词可能导致服务器崩溃，修复版本为 10.11.19；当前 Lab 固定 10.11.18。为避免教学测试触发整个数据库进程崩溃，不运行深层 XPath 测试，也不把该函数作为默认 Error-based 路径。
- 本批采用重复键错误机制，并在固定 MariaDB 10.11.18 镜像中通过 Docker Smoke Test 验证。
### SQL 能力边界与后续研究
| 页面 / 业务功能 | SQL 知识点 | 状态 |
|---|---|---|
| 商品详情数字型查询、销售报表聚合查询 | Boolean-based / Time-based Blind SQL Injection | 已覆盖，两种不同查询结构均有 Smoke |
| 当前 PDO 业务连接 | Stacked Queries | 明确禁用：所有 PDO profile 设置 `PDO::MYSQL_ATTR_MULTI_STATEMENTS=false`；Smoke 验证第二条语句被拒绝 |
| 管理员批量操作 | Stacked Queries | 当前不制作：驱动能力已明确关闭，不为了凑场景另造绕过连接配置的页面 |
SQL 研究继续固定 MariaDB 版本、PDO/MySQLi 调用方式、错误模式、数据库用户权限和 SQL mode。ORM Injection 没有真实 ORM 就不虚构；OOB SQLi 没有真实支持机制就不列入；不要为了增加数量把所有场景堆进同一个查询。
## 7. 当前不纳入
- 独立 BASE 分类或环境信息页面。
- PHP 5.x/7.x/8.x 多版本矩阵；首轮统一 PHP 7.4。
- 现在就引入 Python、Node.js、Java、MongoDB、OpenLDAP。
- 为每个漏洞创建一个完整独立网站；优先在少量真实业务页面中组织自然功能。
- 为凑高级程度而加入没有真实解析器/执行路径的 OOB、ORM、Stacked Query 或 Eval 场景。
- Flag、Quiz、题面和 Challenge 拆分：本阶段暂不设计，等漏洞点和页面确认后再处理。
## 8. 每个漏洞点的研究记录格式
进入实现前，每个漏洞点至少确定：
| 项目 | 内容 |
|---|---|
| 页面与业务 | 页面为什么存在，正常用户如何使用 |
| 真实错误模式 | 常见错误代码、错误配置或公开案例 |
| 输入源 | GET / POST / Cookie / JSON / 文件 / 已存数据 |
| PHP 处理 | 关键函数、数据转换、调用链 |
| Sink / Parser | SQL、Shell、include、unserialize、Twig、libxml、XPath 等 |
| 成立条件 | 版本、扩展、配置、权限和依赖 |
| 可观察现象 | 正常响应与漏洞响应的具体差异 |
| 修复对照 | 参数化、白名单、固定模板、禁用外部实体、安全反序列化等 |
| 证据 | 官方文档、源码、CVE/公告或可信研究链接 |
不要求每个点都来自 CVE；但每个点都必须有可核查的技术依据，并且实际实现与依据一致。
## 9. 主要参考资料
### PHP 与应用漏洞
- PHP Type Juggling：<https://www.php.net/manual/en/language.types.type-juggling.php>
- PHP unserialize 安全警告：<https://www.php.net/manual/en/function.unserialize.php>
- PHP Stream Wrappers：<https://www.php.net/manual/en/wrappers.php.php>
- PHP proc_open：<https://www.php.net/manual/en/function.proc-open.php>
- PHP escapeshellarg：<https://www.php.net/manual/en/function.escapeshellarg.php>
- PHP DOMDocument / libxml：<https://www.php.net/manual/en/class.domdocument.php>
- PHP Phar Metadata RFC：<https://wiki.php.net/rfc/phar_stop_autoloading_metadata>
- YesWiki v4.6.5 CalcField formula evaluator：<https://github.com/YesWiki/yeswiki/blob/v4.6.5/tools/bazar/fields/CalcField.php>
- YesWiki v4.6.6 safe formula parser：<https://github.com/YesWiki/yeswiki/blob/v4.6.6/tools/bazar/fields/CalcField.php>
- YesWiki CVE-2026-52778 / GHSA-px5m-h76g-p7p8：<https://github.com/advisories/GHSA-px5m-h76g-p7p8>
- e107 2.3.5 原始图片处理器：<https://github.com/e107inc/e107/blob/v2.3.5/e107_handlers/resize_handler.php>
- e107 2.3.6 修复后的图片处理器：<https://github.com/e107inc/e107/blob/v2.3.6/e107_handlers/resize_handler.php>
- PortSwigger File Upload：<https://portswigger.net/web-security/file-upload>
- PortSwigger SSTI：<https://portswigger.net/web-security/server-side-template-injection>
- PortSwigger SSTI Research：<https://portswigger.net/research/server-side-template-injection>
- PortSwigger PHP Code Injection：<https://portswigger.net/kb/issues/00100c00_php-code-injection>
- OWASP PHP Object Injection：<https://owasp.org/www-community/vulnerabilities/PHP_Object_Injection>
### Apache HTTP Server
- Apache 2.4 Security Advisories：<https://httpd.apache.org/security/vulnerabilities_24.html>
- Apache mod_rewrite flags / UnsafePrefixStat / UnsafeAllow3F：<https://httpd.apache.org/docs/current/en/rewrite/flags.html>
- Apache configuration section merge order（`<Directory>` / `<Location>`）：<https://httpd.apache.org/docs/2.4/sections.html>
- Apache `mod_alias` / `Alias`：<https://httpd.apache.org/docs/2.4/mod/mod_alias.html>
- Apache `mod_authz_core` / `AuthMerging`：<https://httpd.apache.org/docs/2.4/mod/mod_authz_core.html>
- Apache URL mapping / files outside DocumentRoot：<https://httpd.apache.org/docs/2.4/urlmapping.html>
- Apache CVE-2024-38476 advisory：<https://httpd.apache.org/security/vulnerabilities_24.html#CVE-2024-38476>
- Apache CVE-2023-25690 advisory：<https://httpd.apache.org/security/vulnerabilities_24.html#CVE-2023-25690>
- Apache CVE-2023-25690 request-target validation patch：<https://github.com/apache/httpd/commit/8789f6bb926fa4c33b4231a8444340515c82bdff>
- Apache CVE-2023-25690 proxy/rewrite follow-up patch：<https://github.com/apache/httpd/commit/8b93a6512f14f5f68887ddfe677e91233ed79fb0>
- Apache 2.4.59 CGI local redirect：<https://github.com/apache/httpd/blob/2.4.59/modules/generators/mod_cgi.c#L1012-L1038>
- Apache 2.4.59 internal redirect handler：<https://github.com/apache/httpd/blob/2.4.59/modules/http/http_request.c#L800-L816>
- Apache 2.4.59 Content-Type handler fallback：<https://github.com/apache/httpd/blob/2.4.59/server/config.c#L389-L443>
- Apache 2.4.60 trusted Content-Type check：<https://github.com/apache/httpd/blob/2.4.60/server/config.c#L415-L445>
- Apache 2.4.60 trusted Content-Type API：<https://github.com/apache/httpd/blob/2.4.60/modules/http/http_protocol.c#L1093-L1107>
- CVE-2024-38475 官方公告：<https://httpd.apache.org/security/vulnerabilities_24.html#CVE-2024-38475>
- Orange Tsai Confusion Attacks 研究：<https://blog.orange.tw/posts/2024-08-confusion-attacks-en/index.html>
- Debian CVE-2024-38475 tracker：<https://security-tracker.debian.org/tracker/CVE-2024-38475>
- Debian CVE-2023-25690 tracker：<https://security-tracker.debian.org/tracker/CVE-2023-25690>
### SQL（第二阶段）
- PortSwigger SQL Injection：<https://portswigger.net/web-security/sql-injection>
- MariaDB 10.11.18 Release Notes：<https://mariadb.com/kb/en/mariadb-10-11-18-release-notes/>
- MariaDB Package Repository Setup：<https://mariadb.com/docs/server/server-management/install-and-upgrade-mariadb/mariadb-package-repository-setup-and-usage>
- PHP PDO MySQL：<https://www.php.net/manual/en/ref.pdo-mysql.php>
- PHP PDO prepare：<https://www.php.net/manual/en/pdo.prepare.php>
- PortSwigger Blind SQLi：<https://portswigger.net/web-security/sql-injection/blind>
- PortSwigger UNION Attacks：<https://portswigger.net/web-security/sql-injection/union-attacks>
- MariaDB RAND()：<https://mariadb.com/docs/server/reference/sql-functions/numeric-functions/rand>
- MariaDB Error 1062：<https://mariadb.com/docs/server/reference/error-codes/mariadb-error-codes-1000-to-1099/e1062>
- MariaDB MDEV-40849（EXTRACTVALUE / UPDATEXML 深层 XPath 崩溃）：<https://jira.mariadb.org/browse/MDEV-40849>
- PHP PDO error handling：<https://www.php.net/manual/en/pdo.error-handling.php>
---
本文件同时记录漏洞规划与实现验收状态。当前 PHP 第一轮、Apache CVE-2024-38475 / CVE-2024-38474 / CVE-2024-38476 / CVE-2023-25690、Alias + `<Directory>` / `<Location>` 授权范围冲突，以及 SQL 商品目录、客户登录、订单查询、报表 Boolean/Time/Error-based SQLi、支持工单 Second-order SQLi、库存 UPDATE、商品详情数字型 Blind SQLi、十个 MariaDB 业务 profile、列级数据库权限、SQLi 实际列权限边界回归、客户密码验证 DEFINER 封装、商品单行事务、商品级互斥锁、单行 ID allocator、按商品运行时恢复、SHA-256 备份校验、多文件恢复预检、事务目录异常项检测、符号链接 / 硬链接防护和数据库越权拒绝测试均已实现。列级权限已通过真实 MariaDB 测试；行级回归新增指定客户订单绕过、报表跨客户聚合及六条库存记录受影响的精确断言。客户密码验证值由 SQL SECURITY DEFINER 函数读取，应用 profile 只有 EXECUTE；函数仍提供布尔密码验证 oracle，底层 MD5 仅作为教学遗留实现。PR #403 保持 draft/open，未合并 main。