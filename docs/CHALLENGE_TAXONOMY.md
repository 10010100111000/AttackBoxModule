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

**Challenge 文件位置、官方题解、Quiz 标题与写作口吻**统一见 [Challenge 编写与题解规范](CHALLENGE_AUTHORING_STANDARD.md)。主分类写在 YAML 的 `category`，不允许通过层层目录表达分类。

## Tag 规范

Tag 用于补充可搜索的技术主题，不重复主分类，也不把完整攻击链拆成一长串步骤。

- **按实际考察知识点设置标签，不硬性限制为 1–3 个。** 平台最多支持 **8 个 Tag**，每个 1–32 字符；简单题不凑数，综合题可含更多实际知识点。优先把最有辨识度的 4 个排在前面（卡片显示前 4 个，详情显示全部）。
- 优先采用行业通用英文名、缩写或常用术语，例如 SQLi、XSS、SSTI、SSRF、IDOR、Info Disclosure、Kerberos、ADCS、SUID、Sudo、TOCTOU。
- 不把具体产品名、账户名、命令、每个攻击步骤或 Flag 阶段都做成 Tag；可以标注确实考察的多个领域，但不能用标签暴露特定利用条件、payload 或答案。
- 同义词统一使用一个写法，例如统一使用 SSTI，不同时创建 Server-Side Template Injection、Template Injection 等重复标签。
- Tag 是跨分类的筛选维度，不要求每个分类拥有固定、互斥的 Tag 列表。

## Race 分类示例

Race 使用同一套 Lab 镜像，拆分为两个不同学习目标：

| Challenge | Category | Tags | Objective |
|---|---|---|---|
| Race Web | Web Security | Info Disclosure、SSTI | 从 phpSysInfo 与 Grav 业务流程发现凭据、恢复账户并利用 Twig sandbox bypass，取得 Web Flag |
| Race | Linux Privilege Escalation | TOCTOU | 在完整前置链之后，从 max 利用 FIFO/TOCTOU 取得 Root Flag；保留 User/Root 两阶段 |

两个 Challenge 通过 lab 字段复用同一个 Race 镜像，不复制应用或容器。Web Challenge 在 www-data 阶段结束；综合 Race Challenge 继续验证 SSH 立足点和 Linux Root 提权。

## 未来扩展

当前六类是第一阶段的实际内容组织方式，不是产品能力上限。只有当某个方向形成稳定内容规模和独立学习目标时，再新增专门主分类；不为尚未计划的 Mobile、Cloud、Pwn、Reverse 等方向预留空分类。
