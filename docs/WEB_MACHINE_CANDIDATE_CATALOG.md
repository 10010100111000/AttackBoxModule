# Web 综合靶机候选库（第一轮）

> 状态：研究储备，不是制作批准清单  
> 研究轮次：2026-12-02 / Round 01  
> 范围：单台目标主机 / 单个 Lab。允许同一目标上有多个端口、VHost、Web 应用、内部监听服务、数据库及本机服务；不规划多台目标主机组成的网络靶场。

## 1. 选题原则

- **不因技能重复而排除候选。** 两台机器都包含 SQLi、SSRF、XSS 或 LFI，不构成淘汰理由；不同应用、版本、输入面、侦察过程、利用约束和攻击路径都可能有独立价值。
- 优先保留原题完整侦察体验：只给目标 IP 和必要实验说明，不在题面提前透露隐藏 VHost、内部站点、漏洞参数或攻击顺序。
- 可以组合多个来源的真实应用/组件，但必须核实技术栈兼容性和每一段真实行为；组合题标注为 TryToPwn Composite，不冒充原题复刻。
- 只考虑单台目标主机。可以在同一目标内运行多个服务和应用；不考虑 ProLab、多主机域或多个独立靶机组成的网络环境。
- 不强制每个阶段都有 Flag。Challenge 与 Flag 按独立学习目标和真实权限边界设计。
- Environment 已在其他分支，不作为新建候选；Browsed 按用户要求排除。
- 现有 Lab 的知识点重叠不作为否决理由；正式立项前只检查是否存在同一原题/同一实现的重复制作。

## 2. 状态定义

| 状态 | 含义 |
|---|---|
| discovered | 已发现公开机器/项目，有初步来源 |
| writeup_verified | 至少一篇可信公开 Writeup 支持攻击路径 |
| source_verified | 已核实关键上游组件、版本或漏洞机制 |
| docker_assessed | 已评估单机 Linux Docker 可行性、依赖和资源 |
| ready_for_design | 证据足够，可以编写正式 Lab 设计 |
| deferred | 有价值，但资源、复杂度或范围不适合当前阶段 |
| rejected | 原题真实性、许可或可复现性不符合要求 |

难度以平台或公开资料标注为参考，不代表 TryToPwn 最终难度。Docker 复现难度另行评估。

## 3. HTB 候选

### 3.1 优先研究

| 机器 | 公开难度 / OS | 攻击路径与核心价值 | 主要研究理由 | 状态 |
|---|---|---|---|---|
| [Health](https://www.hackthebox.com/machines/health) | Medium / Linux | Webhook SSRF → 内部 Gogs → Gogs SQLi → 哈希/凭据 → SSH → 本机数据库文件读取 | SSRF 进入内部真实应用；适合研究同机内网服务 | writeup_verified |
| [Facts](https://www.hackthebox.com/machines/facts) | Easy / Linux | Camaleon CMS → IDOR/路径遍历/权限问题 → S3 兼容存储 → SSH 私钥 → sudo Facter | CMS 与对象存储同机暴露，服务间存在凭据/文件关系 | writeup_verified |
| [Previous](https://www.hackthebox.com/machines/previous) | Medium / Linux | Next.js 中间件/认证边界 → 文件读取或源码发现 → 凭据 → SSH → 本机提权 | 现代 Web 框架，不是传统 PHP 站点 | writeup_verified |
| [Interpreter](https://www.hackthebox.com/machines/interpreter) | Medium / Linux | Mirth Connect 4.4.0 / CVE-2023-43208 → 配置/数据库凭据 → SSH → 本机 Flask/Python eval 提权 | Java 医疗集成应用、数据库和仅本机监听的 Flask 服务形成单机链 | writeup_verified |
| [Down](https://www.hackthebox.com/machines/down) | Easy / Linux | URL 检查器 SSRF → curl 协议处理/本地文件读取 → 参数注入 → Web foothold → 密码库 → SSH → sudo | URL 解析与命令参数边界相连，适合完整 Web-to-Linux 路径 | writeup_verified |
| [Cronos](https://www.hackthebox.com/machines/cronos) | Medium / Linux | DNS 枚举/Zone Transfer → 隐藏 VHost → SQLi → 命令注入 → Cron 提权 | 侦察本身就是题目的一部分；IP 首页不暴露真正入口 | writeup_verified |
| [Nineveh](https://www.hackthebox.com/machines/nineveh) | Medium / Linux | Web 认证/目录发现 → phpLiteAdmin → LFI → Web Shell/SSH Key → 本机提权 | 多个 Web 入口和文件/数据库管理组件之间的组合 | discovered |
| [Delivery](https://www.hackthebox.com/machines/delivery) | Easy / Linux | Helpdesk 工单系统 → 邮件/协作系统信息关联 → 凭据恢复 → 数据库/SSH | 两个真实业务应用间的信息关联；适合隐藏第二应用的侦察题 | discovered |
| [Horizontall](https://www.hackthebox.com/machines/horizontall) | Easy / Linux | 隐藏 VHost/Strapi → 框架漏洞 → 内部 Laravel 服务 → SSH/提权 | 同机多 Web 应用和本地服务组合 | writeup_verified |

### 3.2 第二梯队与高级储备

| 机器 | 公开难度 / OS | 攻击路径与核心价值 | 研究理由 | 状态 |
|---|---|---|---|---|
| [Dog](https://www.hackthebox.com/machines/dog) | Easy / Linux | Backdrop CMS 枚举、CMS 漏洞利用、凭据/系统权限 | 真实 CMS 入门与完整系统攻击 | discovered |
| [Code](https://www.hackthebox.com/machines/code) | Easy / Linux | Python 应用/JS 沙箱边界、SQLite、备份或 sudo 路径 | 应用执行环境安全；与容器逃逸区分 | writeup_verified |
| [Shared](https://www.hackthebox.com/machines/shared) | Medium / Linux | Web Cookie/SQL 注入线索、Golang 服务或二进制分析、凭据/提权 | Web 输入与本机编译程序组合 | discovered |
| [Gavel](https://www.hackthebox.com/machines/gavel) | Medium / Linux | PHP/PDO 数据库攻击、命令执行、YAML/Worker 处理链 | Web 与异步任务处理关系，需核实原题链 | discovered |
| [Snapped](https://www.hackthebox.com/machines/snapped) | Hard / Linux | Nginx UI/管理面、配置或备份、静态站点攻击 | 管理面板与静态站点的信任边界 | discovered |
| [Cobblestone](https://www.hackthebox.com/machines/cobblestone) | Insane / Linux | VHost → 二阶 SQLi → XSS → SSTI → 内部 Cobbler XML-RPC | 高密度多阶段 Web 攻击，适合作为高级参考 | writeup_verified |
| [Fries](https://www.hackthebox.com/machines/fries) | Hard / Linux | 自定义 Web 应用与多阶段利用 | 非单一 CVE 的应用逻辑和自定义攻击面 | discovered |

> HTB 机器页面的难度和状态可能随平台更新。正式设计时重新核对机器页面、退役状态、原始 Writeup 和上游版本。

## 4. OffSec Proving Grounds / PG Play 候选

主要发现来源：[TheNorthernLights/ProvingGrounds-Walkthroughs](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs)。该仓库说明包含 115 台 PG Play / PG Practice 机器攻略，按枚举、Foothold、提权整理。它是社区攻略索引，不是 OffSec 官方机器清单。

| 机器 | 资料中的 OS / 难度 | 技术线索 | 为什么值得研究 | 状态 |
|---|---|---|---|---|
| Amaterasu | Linux / Intermediate | 上传端点路径遍历、任意文件写入 SSH authorized_keys | 文件上传与文件系统边界形成自然攻击链 | writeup_verified |
| Apex | Linux / Intermediate | 文件管理器任意文件读取、SMB 凭据、MySQL | 多服务凭据关系和文件管理应用 | writeup_verified |
| Assertion101 | Linux / Easy | LFI、PHP assert / 代码注入类利用 | 轻量 PHP 应用，适合评估与其他 PHP 场景组合 | writeup_verified |
| Banzai | Linux / Easy | FTP、Webroot 文件上传、配置凭据 | FTP 与 Web 文件系统之间的关系清晰 | writeup_verified |
| BlackGate | Linux / Easy | Redis 未授权访问/模块加载、Linux 提权 | 可研究 Redis 与 Web/主机服务暴露关系 | writeup_verified |
| Born2Root | Linux / Easy | RSA 私钥泄露、Cron 任务 | 轻量综合 Linux 场景，Web 内容需核实 | writeup_verified |
| BBSCute | Linux / Easy | CuteNews RCE、SUID 程序提权 | 真实 CMS 与本机权限边界 | writeup_verified |
| ZenPhoto | 待核实 | ZenPhoto 应用与图片管理攻击面 | 研究真实 CMS/媒体上传功能 | discovered |
| Pelican | 待核实 | 服务枚举与 Web/服务组合 | 需取得可信完整 Writeup 后判断 | discovered |
| Extplorer | 待核实 | Web 文件管理器 | 文件管理、权限和 Webroot 关系 | discovered |
| Twiggy | 待核实 | Ansible Galaxy / 服务暴露 | 配置管理服务和本机权限 | discovered |

> 表中 PG 机器名是研究线索。Walkthroughs 仓库能直接确认的机器与技术摘要之外，其他名称的原题归属、OS、难度和攻击路径必须在正式评审前复核；不能把机器名或主题猜测当成已核实事实。

## 5. 候选来源与持续发现入口

| 来源 | 用途 | 链接 |
|---|---|---|
| HTB Machines | 真实单机综合靶机、官方难度与简介 | https://www.hackthebox.com/machines |
| OffSec Proving Grounds | PG Practice / PG Play 单机靶机 | https://www.offsec.com/products/proving-grounds/ |
| PG Walkthroughs | 机器攻击链、Foothold 和提权路径检索 | https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs |
| TryHackMe | Web 专项房间与学习路线 | https://tryhackme.com/path/outline/webapppentesting |
| PortSwigger Academy | Web 漏洞机制、实验室和难度分类 | https://portswigger.net/web-security/all-labs |
| OWASP VWAD | 可复用易受攻击 Web 应用目录 | https://vwad.owasp.org/ |
| HTB Writeups Knowledge Graph | 机器、技能、攻击路径和考试准备索引 | https://github.com/momenbasel/htb-writeups |

## 6. 当前轮次的明确排除与边界

- Environment：已有其他分支，跟踪既有工作，不重复建候选或制作分支。
- Browsed：用户明确排除。
- 多机 ProLab / Challenge Lab：不纳入当前单机候选范围。
- 不按知识点重复性淘汰候选；同一技术在不同机器中的不同上下文均可保留。
- 不把公开 Writeup 的描述直接当成已验证复现。上游版本、漏洞条件、依赖和 Flag 位置均需独立核实。

## 7. 下一轮工作

1. 继续扩充 HTB 与 PG 单机候选，目标累计至少 50 个有来源记录的候选。
2. 补充 THM 中适合完整单机复现的房间，以及 VulnHub 中轻量 Linux Boot2Root。
3. 每台候选补充至少一个原题官方页面或可信 Writeup；关键漏洞尽可能交叉核实。
4. 第二份文档单独维护可组合的应用/服务场景，不在本目录直接决定缝合。
5. 对进入设计的候选，新增完整攻击链、同机服务拓扑、技术栈、Docker 可行性和 Challenge/Flag 草案。
