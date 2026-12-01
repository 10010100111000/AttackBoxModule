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


---

## 8. 第二轮候选扩充（Round 02）

本轮新增来源：PG Walkthroughs 的逐台 README、TryHackMe Extract、VulnHub DC 系列 / SickOS / Stapler，以及公开独立 Writeup。优先记录能看到具体攻击步骤的项目；仍未核实原始镜像和上游版本的候选不升级为 source_verified。

### 8.1 OffSec PG：补充 Linux 单机候选

| 机器 | 平台难度 | 公开攻击路径 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Readys](https://www.offsec.com/products/proving-grounds/) | Intermediate / Linux | WordPress Site Editor LFI → 读取 Redis 配置/口令 → Redis 写入 Web Shell → Cron/Tar 提权 | 同机 WordPress、Redis、文件读写和 Cron；非常适合完整 Web-to-Root | writeup_verified |
| [Silicon](https://routezero.io/2025/02/05/proving-grounds-practice-silicon-walkthrough/) | Intermediate / Linux | Winter CMS（80）+ Kortex Lite（8000）→ SQLi → SSH 凭据 → sudo Ruby 提权 | 同机两个不同 Web 应用；玩家需要枚举非标准端口并发现第二个业务应用 | writeup_verified |
| [Lunar](https://hekk.one/posts/offsec/pg_practice/lunar/) | Intermediate / Linux（来源页面标注 Hard，需复核） | Backup ZIP 源码泄露 → PHP strcmp 类型绕过 → LFI → Apache log poisoning → SSH Key → NFS no_root_squash | 单个 PHP 应用内多个真实阶段，适合源码泄露与 LFI 组合 | writeup_verified |
| [My-CMSMS](https://hackerunder.dev/proving-grounds-my-cmsms-writeup/) | Intermediate / Linux | CMS Made Simple 应用攻击（具体链以原文为准） | CMS 真实应用场景，适合评估旧版本依赖和 Docker 复现 | discovered |
| [Photographer](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Intermediate / Linux | SMB 枚举 → 邮件凭据泄露 → Koken CMS 管理入口 | Web CMS 与文件/邮件线索的组合 | writeup_verified |
| [Potato](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Intermediate / Linux | FTP 源码泄露 → PHP strcmp 类型绕过 → LFI | 适合 PHP 类型比较与文件包含的真实应用场景 | writeup_verified |
| [ProStore](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Intermediate / Linux | Node.js 服务端 JavaScript 注入 → 命令执行 | Node 应用与服务端代码执行场景 | writeup_verified |
| [PwnLab](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Hard / Linux | php://filter LFI → MySQL 凭据 → 上传过滤绕过 | PHP 文件包装器、数据库和上传的复合链 | writeup_verified |
| [Quackerjack](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Intermediate / Linux | rConfig 密码重置 → Content-Type 上传绕过 | 网络设备管理应用与文件上传边界 | writeup_verified |
| [CTF-200-01](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Intermediate / Linux | PDF 渲染器指纹 → PDFKit / wkhtmltopdf 本地文件读取或执行路径 | 文件预览/转换服务、PDF 渲染器攻击面 | writeup_verified |
| [CTF-200-03](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Easy / Linux | Gerapy 默认凭据 → 已认证 RCE | 真实 Python 管理应用，适合轻量 Docker 评估 | writeup_verified |
| [CTF-200-04](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs) | Easy / Linux | FuguHub 文件服务器 → Lua 服务端脚本执行 | 文件服务与服务端脚本执行 | writeup_verified |

来源：PG Walkthroughs 目录和对应逐台 README；Readys 另有 OffSec Live 官方公开演示，Silicon、Lunar 有独立公开 Writeup。PG Practice 机器的复刻与内容再分发需另行遵守平台条款，不复制受限 walkthrough 内容。

### 8.2 TryHackMe：可作为完整场景参考的房间

| 房间 | 难度/类型 | 攻击路径与价值 | 适用方式 | 状态 |
|---|---|---|---|---|
| [Extract](https://tryhackme.com/room/extract) | Hard / Web Application Red Teaming | 外部 PHP preview SSRF → gopher 访问内部 Next.js → CVE-2025-29927 Middleware 绕过 → 凭据 → 管理端 IP 限制绕过 → PHP 序列化 Cookie 2FA 绕过 | 优先研究为单机综合 Web 场景；核实其房间是否仍可访问及版本条件 | writeup_verified |
| [SSRF](https://tryhackme.com/room/ssrfhr) | Web 专项 | SSRF 原理、常见利用方式、工具和防护 | 用于补充 SSRF 变体，不要求独立制作成 Boot2Root | discovered |
| [Web Application Pentesting Path](https://tryhackme.com/path/outline/webapppentesting) | 学习路径 | 覆盖 Web 应用侦察、漏洞发现和利用 | 作为候选发现和课程覆盖参考，不是单一机器 | discovered |

Extract 特别符合“玩家从一个公开入口开始，自行发现内部 Web 应用”的设计理念。它是房间/实验场景参考，不代表 TryHackMe 已授权复刻其专有内容；TryToPwn 只可重建真实漏洞机制和独立应用实现。

### 8.3 VulnHub：经典单机 Boot2Root 候选

| 机器 | 难度参考 | 公开攻击路径 | 研究价值 | 状态 |
|---|---|---|---|---|
| [DC-1](https://www.vulnhub.com/entry/dc-1,292/) | Easy | Drupal 7 / CVE-2018-7600 → PHP foothold → SUID 提权 | Drupal 真实 CMS 入门；与 DC 系列其他机器可比较不同攻击机制 | writeup_verified |
| [DC-2](https://www.vulnhub.com/entry/dc-2,311/) | Easy | WordPress 枚举/口令线索 → rbash 限制 Shell → 提权 | WordPress、口令线索和受限 Shell | discovered |
| [DC-4](https://www.vulnhub.com/entry/dc-4,313/) | Easy | 登录口令发现 → 命令执行面板 → 本机提权 | 管理面板和命令执行 | discovered |
| [DC-5](https://www.vulnhub.com/entry/dc-5, Bug) | Easy | LFI → Log Poisoning → SUID 提权 | LFI 与日志执行链；原始下载链接需复核 | writeup_verified |
| [DC-6](https://www.vulnhub.com/entry/dc-6,315/) | Easy | WordPress 插件 RCE → 用户间移动 → sudo | CMS 插件、Linux 用户权限和提权 | discovered |
| [DC-7](https://www.vulnhub.com/entry/dc-7,356/) | Easy | OSINT/凭据线索 → Drupal 管理 → Drush/cron | 应用管理接口、凭据发现和计划任务 | discovered |
| [DC-8](https://www.vulnhub.com/entry/dc-8,388/) | Beginner–Intermediate | Drupal 自定义模块 SQLi → 密码恢复 → PHP 执行 → Exim CVE-2019-10149 | 真实自定义模块漏洞，不依赖常见 Drupal Core CVE | writeup_verified |
| [DC-9](https://www.vulnhub.com/entry/dc-9,412/) | Intermediate | SQLi → 管理端 → LFI 读取 knockd 配置 → Port Knocking → SSH → 自定义 sudo 程序提权 | 很好的侦察、隐藏 SSH 和信息关联训练 | writeup_verified |
| [SickOS 1.1](https://www.vulnhub.com/entry/sickos-11,132/) | Intermediate | Squid Proxy → Wolf CMS → 上传 → 配置凭据 → SSH | 代理发现和 CMS/SSH 关系 | writeup_verified |
| [SickOS 1.2](https://www.vulnhub.com/entry/sickos-12,144/) | Intermediate | HTTP WebDAV PUT → PHP 执行 → chkrootkit Cron 提权 | HTTP 方法枚举、WebDAV 和系统提权 | writeup_verified |
| [Stapler: 1](https://www.vulnhub.com/entry stapler-1,150/) | Easy | 多端口服务枚举 → WordPress 插件 → 配置凭据 → Shell → Cron/历史记录提权 | FTP、SMB、HTTP、MySQL 多服务同机综合环境 | writeup_verified |

> VulnHub 条目中的下载地址和难度标注需在正式研究时再次核对。DC-5、Stapler 的 URL 若无法访问，应以 VulnHub 官方目录搜索确认，不要直接据此下载第三方镜像。

### 8.4 新增来源证据

- [PG Walkthroughs 目录](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs)：115 台机器的索引；本轮读取 Amaterasu、Apex、Banzai、Lunar、Readys 等逐台 README。
- [OffSec Live: Readys](https://www.youtube.com/watch?v=fmFVxEgNE88)：官方公开视频演示 WordPress 插件 LFI、Redis 配置读取和 Redis 利用。
- [Silicon Walkthrough](https://routezero.io/2025/02/05/proving-grounds-practice-silicon-walkthrough/)：Winter CMS + Kortex Lite 双 Web 应用、SQLi、SSH、sudo Ruby。
- [Lunar Walkthrough](https://hekk.one/posts/offsec/pg_practice/lunar/)：源码泄露、PHP strcmp、LFI、日志投毒、NFS。
- [THM Extract Walkthrough](https://classroom.anir0y.in/post/thm-room-extract/)：SSRF/gopher、Next.js Middleware 绕过和序列化 Cookie 2FA。
- [VulnHub DC-9 IppSec 视频](https://www.youtube.com/watch?v=_Aa8125CQ0g)：SQLi、LFI、Port Knocking、SSH 和 sudo 程序。
- [VulnHub SickOS 1.2 Walkthrough](https://sv-zeroone.github.io/writeups/vh_sickos.html)：WebDAV PUT 与 chkrootkit。
- [VulnHub Stapler Walkthrough](https://steflan-security.com/vulnhub-stapler-1-walkthrough/)：多端口、多服务与 WordPress。

## 9. 第二轮候选小结

本轮优先进入下一步详细研究的对象：

1. **Readys**：WordPress LFI → Redis → Web Shell → Cron/Tar。
2. **Silicon**：同机 Winter CMS + Kortex Lite 两个 Web 应用。
3. **Lunar**：PHP 源码泄露、类型绕过、LFI、日志投毒和 NFS。
4. **THM Extract**：SSRF/gopher 进入内部 Next.js，再到认证/2FA。
5. **VulnHub DC-9**：SQLi、LFI、Port Knocking、SSH。
6. **SickOS 1.1**：Squid Proxy、Wolf CMS、FTP/SSH 线索。
7. **Stapler**：多个真实网络服务和 Web 应用同机共存。
8. **PG Apex**：文件管理器、OpenEMR、SMB/MySQL 凭据链。

本轮新增候选均为研究对象，不代表批准复刻。正式设计时核实原题镜像、软件版本、漏洞条件、依赖许可和 Docker 单机可行性。
