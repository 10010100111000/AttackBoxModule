# TryToPwn Challenge 分类规范

**状态：** 第一阶段采用；分类可随内容方向扩展，不是永久封闭枚举。产品侧规范同步维护于 [AttackBox 内容规范](https://github.com/10010100111000/attackbox/blob/main/docs/challenge-taxonomy.md)，本文作为靶机与 Challenge 制作时的执行约定。

## 设计原则

主分类描述用户想学习的主要方向或能力目标，不单纯描述靶机操作系统、某个组件或单一漏洞。用户先通过主分类找到学习方向，再用与真实考核相匹配的 Tag 缩小范围。

- 每个 Challenge 只设置一个主分类。
- 同一个 Lab 可以被多个 Challenge 复用；不同 Challenge 可以有不同主分类和独立 Flag。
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

**Tag 是玩家跨 Challenge 查找知识点的关键筛选索引，而不是随手附加的关键词。** 每份**新交付的 Challenge 至少填写 1 个**有真实考察依据的 Tag；平台解析器本身允许省略 `tags`，因此“必填”是本题库**新 Lab 制作规范**，并非平台已实现强制校验。平台限制：最多 **8 个**、每个 **1–32 字符**，不允许重复。简单题不凑数，综合题可有多个真正有价值的标签。

### AI 选取规则

1. **按单道 Challenge 的目标选，不按整台 Lab 的技术栈选。** 对照该题真正考核的 Quiz、Flag、利用阶段和 Writeup，选择玩家为了完成目标确实需要理解、识别或使用的技术；只因为服务安装了某个软件、开放了某个端口或代码引入某个库，不算考核。
2. **优先复用已有规范词。** 先查本节常用标签和题库中现有的 Tag，再决定名称。平台仅以 `trim().toLowerCase()` 做重复判断；`SQLi`、`SQL Injection`、`SQL注入` **不会自动合并**，必须由内容作者统一选为 `SQLi`。不能把大小写合并误认为同义词合并。
3. **按筛选价值排序。** 最关键的漏洞类别或知识机制放前面，重要的协议、会话、授权、执行环境等其次。卡片展示前 **4 个**，详情展示全部（最多 8 个）；不要按代码出现顺序、Flag 文件名顺序来排列。
4. **Tag 是领域提示，不是完整解题提示。** `XSS`、`CSP`、`SQLi` 这样的技术名有必要帮助用户筛题，不能为了“不剧透”全部删去。但不把隐藏页面、具体利用参数、命令、Payload、用户名、精确 Flag 位置或 `Nonce Reuse` 这类特定利用条件作为 Tag。
5. **只标确实参与学习目标的环境知识。** `WebSocket` 只在消息分析/交互本身参与考核时使用，不因应用使用它作普通通信就添加；`Info Disclosure` 只在敏感信息泄露是明确考点时使用，不把所有侦察都标为信息泄露。MySQL、Redis、Docker、Node.js 等纯运行依赖一般不应成为标签。
6. **专项与综合题分别决定 Tag。** 同一 Lab 的专项 Challenge 只标其实际考核范围；综合或渐进式 Challenge 重新考核前面的 Flag 时，可以保留对应知识点 Tag。超过 8 个时保留最能帮助筛选的核心技能，全部细分考察点仍以 `catalog/web-curriculum.json`、`catalog/web-competencies.json` 记录；不把每个 Skill ID 都做成一个玩家标签。
7. **新 Tag 可扩展但不能任意造词。** 现有规范词确实不覆盖新的考点时，新增通用、清晰、可被玩家理解的英文术语或缩写；同步在本文件补充标准名称及同义表达，审查与现有 Tag 的冲突。此处不设计永久封闭的枚举白名单。

### 常用规范名称（供复用，非封闭枚举）

| 领域 | 建议统一使用 | 说明 |
|---|---|---|
| Web 核心漏洞 | `SQLi`、`NoSQLi`、`XSS`、`SSTI`、`SSRF`、`IDOR`、`XXE`、`LFI` | 不新增 `SQL Injection` / `SQL注入`、`Server-Side Template Injection` / `Template Injection` 等同义 Tag |
| 输入与执行 | `Path Traversal`、`File Upload`、`Command Injection`、`Deserialization`、`CSRF` | 真正考核漏洞机制时使用，不因表面出现上传、系统命令而贴标签 |
| 认证与会话 | `Authentication`、`Access Control`、`Session Security`、`Cookie Security`、`Info Disclosure` | 仅对考核目标确实涉及的身份、权限、会话或信息泄露标注 |
| 浏览器机制 | `CSP`、`WebSocket`、`Browser Automation`、`JWT` | 技术必须参与本题的判断或利用，而非普通依赖 |
| 网络与初始访问 | `SSH`、`SMB`、`FTP`、`DNS`、`PCAP Analysis`、`Linux Enumeration`、`Credential Discovery` | 对网络分析、认证访问或枚举本身有实质考核时使用 |
| Linux 提权 | `Sudo`、`SUID`、`Capabilities`、`Cron`、`PATH Hijacking`、`TOCTOU` | 按真正突破的权限边界选 |
| Windows / AD | `PowerShell`、`RDP`、`UAC`、`Token Impersonation`、`Kerberos`、`LDAP`、`ACL`、`ADCS`、`Delegation` | 考核机制相关才选；新知识可扩展 |

本表是**规范写法参考**，不是要求每题都从每一行选一个，也不在平台解析器中硬编码这些词。

### 交付前 Tag 验收

- **非空、合法、无重复**：新 Challenge 须有 1–8 个 Tag，均为非空字符串，长度 1–32 个字符，遵循现有解析器的大小写去重逻辑。
- **可解释**：每个 Tag 都能对应一个具体考核阶段或必要知识点。审核时能回答“用户只按这个 Tag 筛题，会不会认为这道题匹配？”；不匹配则删除。
- **归一化**：与既有规范词和实际题库比较，不制造同义词碎片；新增名词时更新本文规范词及别名说明。
- **优先级正确**：前 4 个具有最高筛选价值，且专项/渐进题对实际目标的标签范围有区分。
- **线上显示不等于 Git 默认值**：YAML 的 Tag 可以被 AttackBox 后台覆盖，后续同步会保留覆盖状态；只有确认后台使用文档默认值或已经主动更新后台配置，才能说玩家实际筛选标签已更新。

## Race 分类示例

Race 使用同一套 Lab 镜像，拆分为两个不同学习目标：

| Challenge | Category | Tags | Objective |
|---|---|---|---|
| Race Web | Web Security | Info Disclosure、SSTI | 从 phpSysInfo 与 Grav 业务流程发现凭据、恢复账户并利用 Twig sandbox bypass，取得 Web Flag |
| Race | Linux Privilege Escalation | TOCTOU | 在完整前置链之后，从 max 利用 FIFO/TOCTOU 取得 Root Flag；保留 User/Root 两阶段 |

两个 Challenge 通过 lab 字段复用同一个 Race 镜像，不复制应用或容器。Web Challenge 在 www-data 阶段结束；综合 Race Challenge 继续验证 SSH 立足点和 Linux Root 提权。

## 未来扩展

当前六类是第一阶段的实际内容组织方式，不是产品能力上限。只有当某个方向形成稳定内容规模和独立学习目标时，再新增专门主分类；不为尚未计划的 Mobile、Cloud、Pwn、Reverse 等方向预留空分类。
