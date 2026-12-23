# Web Injection Teaching Lab — 漏洞点与页面规划

> 状态：漏洞设计阶段；当前先研究 PHP 相关漏洞，再进入 SQL Injection。
> 开发分支：`feat/web-injection-teaching-lab`
> 项目性质：自主设计的集中式教学 Lab，不是对某台 HTB / PG / THM 靶机的完整复刻。
> 本阶段范围：只确定漏洞根因、真实业务页面、技术执行路径与研究门槛；暂不设计 Flag、Quiz 或玩家题面。

## 1. 项目边界

- 一个 Lab、一个 Linux/amd64 Docker 镜像、一个容器；不使用 Docker Compose，不拆分 Web 与数据库容器。
- 当前 PHP 基线固定为 PHP 7.4 + Apache。PHP 7.4 是教学兼容性选择，已结束官方支持；镜像仅在隔离教学环境运行，不作为生产服务，不直接暴露公网。
- 数据库在同一容器内运行；PHP 专题先行，SQL 专题随后启用/重点使用数据库。数据库不对容器外监听。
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

先完成本节页面与漏洞研究，再开始 SQL 专题。PHP 页面可以在后续 SQL 专题中继续被复用，但不能为了提前做 SQLi 而改变当前 PHP 漏洞的根因。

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

### PHP-03 — 头像 / 附件上传

**真实业务功能：** 用户上传头像、客服附件或供应商文档。

**主要漏洞点：**
- 只信任客户端 MIME、文件扩展名或前端校验。
- 扩展名解析、双扩展名、大小写和 Apache handler 配置差异。
- 上传目录权限、Web 可访问性与 PHP 执行处理器配置。
- 文件名可控导致路径穿越、覆盖或冲突。
- 上传后处理链（缩略图、文档解析）对文件内容的二次信任。

**页面要求：** 必须有正常上传、列表/预览/删除等真实业务路径。不能只做一个上传框；也不能默认假设“上传 PHP 文件就一定能执行”。是否能执行必须由 Apache handler、目录配置和真实文件落点决定。

**难度变化：** 基础 MIME/扩展名校验错误 → 文件名/路径处理错误 → Web Server 对上传目录的处理差异 → 上传文件进入后续解析器的二次风险。

### PHP-04 — 邮件模板预览

**真实业务功能：** 客服或运营编辑通知邮件，预览最终发送内容。

**技术底座：** PHP + Twig（版本必须与 PHP 7.4 兼容并锁定依赖）。

**主要漏洞点：**
- SSTI：用户输入被拼接为模板源码，而不是作为模板变量传入。
- 模板上下文识别：区分普通字符串回显、HTML/XSS 与服务器端模板表达式执行。
- 模板对象/函数暴露面。
- Sandbox 策略、允许的标签/过滤器/函数和对象方法边界。

**页面要求：** 有固定模板与动态变量的正常邮件预览；另一个可编辑模板功能体现错误的“用户内容成为模板源码”数据流。必须真实调用 Twig，不允许自己写字符串替换模拟模板引擎。

**研究门槛：** 先验证 Twig 版本与 PHP 7.4 的依赖兼容性，再锁定 Composer 版本。不能为了复现 SSTI 而误用一个已知存在独立模板引擎安全漏洞的旧版本；本实验根因应是应用错误地把用户输入当模板执行，而不是把引擎 CVE 混进来。

### PHP-05 — 供应商 XML 订单导入

**真实业务功能：** 供应商上传 XML 采购订单，系统解析商品、数量和价格。

**技术底座：** PHP DOMDocument / XMLReader / SimpleXML 与 libxml。

**主要漏洞点：**
- XXE：外部实体解析与文件/网络资源访问。
- DTD 加载、实体替换、DTD 验证等解析选项的影响。
- 有回显 XXE 与 Blind/OOB XXE 的差异。
- XML 上传前后处理、错误信息和解析器配置。

**页面要求：** XML 必须真实解析并产生订单预览/导入结果。明确锁定 PHP 与 libxml 版本、DOMDocument 属性和 load/loadXML 选项；不能宣称 PHP 默认配置必然存在 XXE。OOB 先作为高级候选，只有容器内回连路径真实可验证时才加入。

### PHP-06 — 员工目录 / XML 数据搜索

**真实业务功能：** 员工或供应商目录以 XML 保存，用户通过姓名、部门或编号查询。

**技术底座：** PHP DOMDocument + DOMXPath。

**主要漏洞点：**
- XPath Injection：用户输入改变 XPath 表达式语法，而不只是作为查询值。
- 字符串上下文、逻辑条件和认证/过滤查询的差异。
- XPath 变量/安全引用与直接字符串拼接的区别。

**必须区分：** XPath Injection 与 XXE 是不同根因。可以共享 XML 数据文件和 PHP XML 扩展，但应使用独立业务路由和独立查询代码，不能把两个漏洞混成一个“XML 注入”。

### PHP-07 — 新闻投稿与图片缩略图生成

**真实业务功能：** 社区成员投稿新闻/活动，填写标题和正文并上传配图；系统保存投稿后自动生成缩略图，供新闻列表和详情页使用。

**参考真实案例：** e107 2.3.5 及更早版本的 `resize_image()` 命令注入（CVE-2026-48997 / GHSA-3j33-c9v4-4p42）。其新闻投稿流程允许符合权限的非管理员上传附件；生成缩略图时，标题的一部分进入目标文件名，随后该路径被拼入 ImageMagick `convert` 命令。原实现对源文件路径做了 Shell 转义，却没有对目标文件名做同等处理；e107 2.3.6 修复了该问题。具体触发还依赖 ImageMagick 模式、附件上传和缩略图等配置条件。

**本项目采用方式：** 参考其真实数据流和错误根因，制作精简的新闻投稿/媒体处理页面，不复刻整个 e107 CMS，也不声称当前自制应用就是 e107 CVE 的原版复现。保留有教学意义的条件（普通投稿权限、附件开关、缩略图生成配置、标题到输出文件名的转换），删除与漏洞无关的 CMS 功能。

**真实执行链：**
1. 用户提交新闻标题、正文和一张图片。
2. PHP 校验并规范化标题，生成服务器端图片文件名。
3. 图片处理流程调用真实 ImageMagick CLI 生成缩略图。
4. 文件路径进入 PHP 的进程调用 API，Shell 对命令字符串进行解析。
5. 正常业务展示新闻投稿状态和生成后的缩略图；不把命令行或“命令注入测试”暴露在页面上。

**主要漏洞点与递进：**
- 基础：从 HTTP 请求追踪到文件名生成，再追踪到 PHP 命令执行 Sink；理解 Shell 字符串与参数数组的差异。
- 中级：引号上下文、双引号内仍会发生的 Shell 展开、过滤/规范化不完整，以及只转义一个参数而遗漏另一个参数的错误。
- 进阶：命令输出不返回 HTTP 响应时的 Blind Command Injection；使用受控、可观察的处理结果/时间差验证，不添加专用假接口。
- 高级候选：在同一真实媒体处理业务中比较 Shell 命令注入与 Argument Injection；只有确实调用真实工具并证明参数语义可被改变时，才另列 Argument Injection。

**页面要求：** 页面必须像正常新闻投稿和附件上传功能。不能出现 Ping、Traceroute、Shell、命令输入框等明显暗示。必须真实执行 ImageMagick，固定其版本和调用方式；以非 root Web 用户运行。若采用与 e107 相同的漏洞根因，应逐项复现其关键数据流与配置条件；若简化了条件，则明确标记为“受真实案例启发的教学实现”，不冒称 CVE 复刻。

### PHP-08 — 备份 / 偏好设置恢复

**真实业务功能：** 用户导出并恢复仪表盘布局、搜索偏好或应用配置备份。

**主要漏洞点：**
- PHP Object Injection：不可信数据进入 `unserialize()`。
- Magic Methods（如 `__wakeup()`、`__destruct()`）与对象生命周期。
- POP Chain：利用应用或真实依赖中已存在的 gadget 形成可观察影响。
- 可信数据签名、HMAC 校验、JSON 等安全替代格式。

**页面要求：** 不能为了制造 POP chain 随意写一个专门的危险类。优先寻找真实 PHP 依赖中存在的 gadget，并锁定版本；若没有可信依赖链，先做对象注入行为与影响边界实验，不虚构“真实库漏洞”。

**高级候选：** PHP 7.4 中 PHAR 元数据在部分文件操作路径上的自动反序列化行为。它必须与普通 `unserialize()` 区分，依赖真实 PHAR 文件处理调用链；PHP 8.0 起该自动行为已改变，因此 PHP 7.4 适合做版本明确的历史机制对照。只有找到自然的图片/文档元数据处理场景后才制作，不单独造一个 phar 测试页面。

### PHP-09 — 动态规则 / 报表公式（候选，不默认制作）

**真实业务功能：** 管理员配置折扣公式、报表表达式或自定义计算规则。

**候选漏洞点：** PHP Code Injection / Eval Injection，用户可控数据被传给 `eval()` 或其他 PHP 代码求值机制。

**制作门槛：** 必须找到可信的真实代码模式或历史项目案例，并能说明为什么业务选择了动态 PHP 求值。若只是为了展示 `eval()` 而设计一个“输入 PHP 代码”的空页面，则不制作。优先考虑更自然的模板表达式或规则引擎场景，避免与 SSTI 重复。

## 4. PHP 页面优先级与边界

建议先按以下顺序研究与制作，不代表必须一次全部实现：

1. PHP-01 优惠码/邀请码：类型转换与比较。
2. PHP-02 文件预览：Path Traversal、LFI、Stream Wrapper。
3. PHP-03 文件上传：校验、处理器与存储目录。
4. PHP-04 邮件模板预览：Twig SSTI。
5. PHP-05 XML 订单导入：XXE。
6. PHP-06 员工目录：XPath Injection。
7. PHP-07 新闻投稿与缩略图生成：从真实业务数据流发现 Command Injection / Blind。
8. PHP-08 备份恢复：PHP Object Injection / PHAR。
9. PHP-09 动态规则：Eval Injection，先研究，后决定是否制作。

每个页面的漏洞点必须可独立描述为：业务输入 → PHP 变量/处理 → 危险 API/解释器 → 可观察影响。若一个页面只有一个不自然的参数框，或必须依赖人为硬编码的结果，重新设计场景。

## 5. 第二部分：SQL Injection（PHP 专题完成后再进入）

SQL 专题复用同一个 PHP 7.4 Web 应用与数据库，不另建一个完整商城。当前只保留候选页面方向，不在本轮展开实现：

| 页面 / 业务功能 | 后续 SQL 知识点 |
|---|---|
| 商品搜索与分类 | 数字型/字符串型、WHERE/LIKE、逻辑条件 |
| 登录与记住我 | SQL 认证绕过、Cookie/POST 输入源 |
| 商品详情 | UNION、列数与类型匹配、数据枚举 |
| 商品排序与分页 | ORDER BY、动态标识符、LIMIT 上下文 |
| 销售报表 | Error-based、Boolean-based Blind、Time-based Blind |
| 用户资料与客户报告 | Second-order SQL Injection（写入与后续使用必须分离） |
| 库存调整 | INSERT/UPDATE 上下文、动态 SQL |
| 管理员批量操作 | Stacked Queries（仅当实际驱动调用和配置允许时） |

SQL 专题进入研究时再固定 MariaDB 版本、PDO/MySQLi 的具体调用方式、错误模式、权限和多语句设置。MariaDB 的行为不得泛化为 PostgreSQL、MSSQL 或 Oracle；ORM Injection 没有真实 ORM 就不虚构，OOB SQLi 没有真实支持机制就不列入。

## 6. 当前不纳入

- 独立 BASE 分类或环境信息页面。
- PHP 5.x/7.x/8.x 多版本矩阵；首轮统一 PHP 7.4。
- 现在就引入 Python、Node.js、Java、MongoDB、OpenLDAP。
- 为每个漏洞创建一个完整独立网站；优先在少量真实业务页面中组织自然功能。
- 为凑高级程度而加入没有真实解析器/执行路径的 OOB、ORM、Stacked Query 或 Eval 场景。
- Flag、Quiz、题面和 Challenge 拆分：本阶段暂不设计，等漏洞点和页面确认后再处理。

## 7. 每个漏洞点的研究记录格式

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

## 8. 主要参考资料

### PHP 与应用漏洞
- PHP Type Juggling：<https://www.php.net/manual/en/language.types.type-juggling.php>
- PHP unserialize 安全警告：<https://www.php.net/manual/en/function.unserialize.php>
- PHP Stream Wrappers：<https://www.php.net/manual/en/wrappers.php.php>
- PHP proc_open：<https://www.php.net/manual/en/function.proc-open.php>
- PHP escapeshellarg：<https://www.php.net/manual/en/function.escapeshellarg.php>
- PHP DOMDocument / libxml：<https://www.php.net/manual/en/class.domdocument.php>
- PHP Phar Metadata RFC：<https://wiki.php.net/rfc/phar_stop_autoloading_metadata>\n- e107 2.3.5 新闻投稿与图片缩略图命令注入修复说明：<https://e107.org/blog/e107-v2-3-6-bootstrap-cms-released.html>\n- e107 2.3.5 原始新闻投稿流程：<https://github.com/e107inc/e107/blob/v2.3.5/submitnews.php>\n- e107 2.3.5 原始图片处理器：<https://github.com/e107inc/e107/blob/v2.3.5/e107_handlers/resize_handler.php>\n- e107 2.3.6 修复后的图片处理器：<https://github.com/e107inc/e107/blob/v2.3.6/e107_handlers/resize_handler.php>\n- NVD CVE-2026-48997：<https://nvd.nist.gov/vuln/detail/cve-2026-48997>
- PortSwigger File Upload：<https://portswigger.net/web-security/file-upload>
- PortSwigger SSTI：<https://portswigger.net/web-security/server-side-template-injection>
- PortSwigger SSTI Research：<https://portswigger.net/research/server-side-template-injection>
- PortSwigger PHP Code Injection：<https://portswigger.net/kb/issues/00100c00_php-code-injection>
- OWASP PHP Object Injection：<https://owasp.org/www-community/vulnerabilities/PHP_Object_Injection>

### SQL（第二阶段）
- PortSwigger SQL Injection：<https://portswigger.net/web-security/sql-injection>
- PortSwigger Blind SQLi：<https://portswigger.net/web-security/sql-injection/blind>
- PortSwigger UNION Attacks：<https://portswigger.net/web-security/sql-injection/union-attacks>

---

本文件是漏洞与页面规划，不代表任何漏洞代码、Docker 镜像或实验已经实现。当前工作顺序固定为 PHP 漏洞研究/页面设计在前，SQL 注入研究/页面设计在后。
