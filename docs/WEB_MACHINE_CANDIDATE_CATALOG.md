# Web 综合靶机候选库（第一轮）

> **持续使用的选题研究资料：** 正式选题资料库：此处记录的候选、来源、技术栈和攻击路径可直接用于筛选下一台靶机；允许持续修正、补证据、补 Docker 可行性。表格内某次记录的开发状态不等于当前已完成或已发布状态；应与主清单去重核实。 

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
| implementation_in_progress | 已进入独立 Lab 分支，工程与完整攻击链验收尚未全部通过 |
| rejected | 原题真实性、许可或可复现性不符合要求 |

难度以平台或公开资料标注为参考，不代表 TryToPwn 最终难度。Docker 复现难度另行评估。

## 3. HTB 候选

### 3.1 优先研究

| 机器 | 公开难度 / OS | 攻击路径与核心价值 | 主要研究理由 | 状态 |
|---|---|---|---|---|
| [Health](https://www.hackthebox.com/machines/health) | Medium / Linux | Webhook SSRF → 内部 Gogs → Gogs SQLi → 哈希/凭据 → SSH → 本机数据库文件读取 | SSRF 进入内部真实应用；适合研究同机内网服务 | writeup_verified |
| [Heal](https://www.hackthebox.com/machines/heal) | Medium / Linux | Resume Builder Rails 路径遍历 → SQLite bcrypt → LimeSurvey 插件 ZIP/PHP 执行 → SSH 凭据复用 → Consul Script Check Root | 真实业务前端、Rails API、LimeSurvey 与 Consul 组成单容器 Web-to-Root 链；组件版本已锁定，完整 E2E 正在验收 | implementation_in_progress |
| [Facts](https://www.hackthebox.com/machines/facts) | Easy / Linux | Camaleon CMS 2.9.0 / CVE-2025-2304 → MinIO S3 凭据与 internal bucket → 加密 SSH 私钥 → trivia → Facter Root；CVE-2026-1776 另记为替代文件读取路径 | 真实 CMS、对象存储、SSH 身份材料与主机 Ruby 权限边界形成完整单机链；Docker 重建已完成，独立玩家 Web-to-Root 全链 E2E 与题解同步检查均通过 | e2e_passed_pending_merge |
| [Previous](https://www.hackthebox.com/machines/previous) | Medium / Linux | Next.js 中间件授权绕过 → 下载路径遍历 → NextAuth 凭据 → SSH → Terraform Root | 现代 Web 框架；四阶段单机重建，PR #189 已合并 main，专用完整链 E2E 通过 | existing_lab |
| [Interpreter](https://www.hackthebox.com/machines/interpreter) | Medium / Linux | Mirth Connect 4.4.0 / CVE-2023-43208 → 配置/数据库凭据 → SSH → 本机 Flask/Python eval 提权 | Java 医疗集成应用、数据库和仅本机监听的 Flask 服务形成单机链 | writeup_verified |
| [Down](https://www.hackthebox.com/machines/down) | Easy / Linux | URL 检查器 SSRF → curl 协议处理/本地文件读取 → 参数注入 → Web foothold → 密码库 → SSH → sudo | URL 解析与命令参数边界相连，适合完整 Web-to-Linux 路径 | writeup_verified |
| [Cronos](https://www.hackthebox.com/machines/cronos) | Medium / Linux | DNS 枚举/Zone Transfer → 隐藏 VHost → SQLi → 命令注入 → Cron 提权 | 侦察本身就是题目的一部分；IP 首页不暴露真正入口 | writeup_verified |
| [Nineveh](https://www.hackthebox.com/machines/nineveh) | Medium / Linux | Web 认证/目录发现 → phpLiteAdmin → LFI → Web Shell/SSH Key → 本机提权 | 多个 Web 入口和文件/数据库管理组件之间的组合；已有开发分支，不重复立项 | implementation_in_progress |
| [HackNet](https://www.hackthebox.com/machines/hacknet) | Medium / Linux | Django 用户名模板注入 → 账号数据泄露 → SSH → FileBasedCache/Pickle → sandy → GPG 私钥与 SQL 备份 → Root | 单机 Debian 12；工程/业务/权限/Flag/备份/重启 CI #47214821923 通过；完整玩家侧攻击链待人工逐阶段验证（CI 不跑全链） | implementation_in_progress |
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


### Forgot — merged and published; audit-branch sequential three-Flag E2E passed

| Machine | Public difficulty / OS | Attack path and core value | Research result | Status |
|---|---|---|---|---|
| [Forgot](https://www.hackthebox.com/machines/forgot) | Medium / Linux | Host-header password-reset poisoning → administrator review → Varnish Web Cache Deception → SSH → TensorFlow 2.6.3 ML-review expression execution | Sequential independent non-root player E2E: random initial account password → external Host-header reset callback → same-player login → authenticated Varnish cache disclosure → exact Web Flag → SSH and exact User Flag → sudo TensorFlow Root Flag. [Audit Full CI #286](https://github.com/10010100111000/AttackBoxModule/actions/runs/49418891325) and [Fast checks #221](https://github.com/10010100111000/AttackBoxModule/actions/runs/49418891264) passed, including the fixed-placeholder negative control, TensorFlow 2.6.4 patched-source negative control and restart persistence. Audit image 614,382,431 bytes; 430.4 MiB / 262 PIDs. Reconstruction boundaries: [Lab README](../labs/forgot/README.md) and [source lock](../labs/forgot/SOURCE-LOCK.md). | merged_main_ghcr_published; PR #263 and PR #354 merged; main image published; audit-branch fixes remain unmerged |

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
| [DC-1](https://www.vulnhub.com/series/dc,199/) | Easy | Drupal 7 / CVE-2018-7600 → PHP foothold → SUID 提权 | Drupal 真实 CMS 入门；与 DC 系列其他机器可比较不同攻击机制 | writeup_verified |
| [DC-2](https://www.vulnhub.com/series/dc,199/) | Easy | WordPress 枚举/口令线索 → rbash 限制 Shell → 提权 | WordPress、口令线索和受限 Shell | discovered |
| [DC-4](https://www.vulnhub.com/series/dc,199/) | Easy | 登录口令发现 → 命令执行面板 → 本机提权 | 管理面板和命令执行 | discovered |
| [DC-5](https://www.vulnhub.com/entry/dc_5,314/) | Easy | LFI → Log Poisoning → SUID 提权 | LFI 与日志执行链；原始下载链接需复核 | writeup_verified |
| [DC-6](https://www.vulnhub.com/series/dc,199/) | Easy | WordPress 插件 RCE → 用户间移动 → sudo | CMS 插件、Linux 用户权限和提权 | discovered |
| [DC-7](https://www.vulnhub.com/series/dc,199/) | Easy | OSINT/凭据线索 → Drupal 管理 → Drush/cron | 应用管理接口、凭据发现和计划任务 | discovered |
| [DC-8](https://www.vulnhub.com/series/dc,199/) | Beginner–Intermediate | Drupal 自定义模块 SQLi → 密码恢复 → PHP 执行 → Exim CVE-2019-10149 | 真实自定义模块漏洞，不依赖常见 Drupal Core CVE | writeup_verified |
| [DC-9](https://www.vulnhub.com/series/dc,199/) | Intermediate | SQLi → 管理端 → LFI 读取 knockd 配置 → Port Knocking → SSH → 自定义 sudo 程序提权 | 很好的侦察、隐藏 SSH 和信息关联训练 | writeup_verified |
| [SickOS 1.1](https://www.vulnhub.com/entry/sickos-11,132/) | Intermediate | Squid Proxy → Wolf CMS → 上传 → 配置凭据 → SSH | 代理发现和 CMS/SSH 关系 | writeup_verified |
| [SickOS 1.2](https://www.vulnhub.com/entry/sickos-12,144/) | Intermediate | HTTP WebDAV PUT → PHP 执行 → chkrootkit Cron 提权 | HTTP 方法枚举、WebDAV 和系统提权 | writeup_verified |
| [Stapler: 1](https://www.vulnhub.com/?q=Stapler) | Easy | 多端口服务枚举 → WordPress 插件 → 配置凭据 → Shell → Cron/历史记录提权 | FTP、SMB、HTTP、MySQL 多服务同机综合环境 | writeup_verified |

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


---

## 10. 第三轮候选扩充：服务优先、Web 不限于主入口（Round 03）

本轮调整发现策略：**不要求 Web 是机器的第一个入口，也不要求 Web 是主要漏洞类别。** 只要单机环境中存在有教学价值的 Web 应用/管理面/API，或能与服务攻击面形成合理组合，就纳入候选研究。FTP、SMB、Redis、数据库、监控面板、代理、消息服务、DNS、邮件和自定义 TCP 服务都可以是主要入口或中间环节。

### 10.1 HTB：Web + 网络服务 / 数据库 / 管理平台

| 机器 | 难度 / OS（参考） | 主要服务与攻击线索 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Chemistry](https://www.hackthebox.com/machines/chemistry) | Easy / Linux | CIF 文件上传/解析 → SQLite 数据库发现 → 凭据/服务访问 → aiohttp 本地服务漏洞 | 文件格式解析器、数据库和本机服务结合；Web 上传不是唯一考点 | writeup_verified |
| [CozyHosting](https://www.hackthebox.com/machines/cozyhosting) | Easy / Linux | Spring Boot Web → Cookie/命令注入 → JAR 配置/凭据 → PostgreSQL → SSH/提权 | Web 应用、数据库和本机凭据关系；适合现代 Java 单机应用 | writeup_verified |
| [BoardLight](https://www.hackthebox.com/machines/boardlight) | Easy / Linux | 子域名发现 → Dolibarr ERP CVE-2023-30253 → 配置/凭据 → Enlightenment SUID | 企业 ERP 与桌面组件/本机提权的关联 | writeup_verified |
| [Analytics](https://www.hackthebox.com/machines/analytics) | Easy / Linux | Metabase CVE-2023-38646 → 环境/凭据 → SSH → OverlayFS 提权 | 数据分析平台、数据库连接配置和系统权限 | writeup_verified |
| [Bank](https://www.hackthebox.com/machines/bank) | Easy / Linux | DNS/网站入口 → 银行 Web 应用信息泄露 → 文件上传绕过 → SUID | 站点信息、上传和系统权限；经典单机综合题 | writeup_verified |
| [Blocky](https://www.hackthebox.com/machines/blocky) | Easy / Linux | WordPress → 插件/源码线索 → Java JAR 配置凭据 → SSH → sudo | Web 与 Java 服务配置文件之间的关系 | writeup_verified |
| [Paperwork](https://www.hackthebox.com/machines/paperwork) | Medium / Linux | PaperCut/nginx 或文档应用攻击面、打印/本地守护进程和权限链（细节待核） | 文档/打印类服务和 Web 管理面的组合 | discovered |
| [Slonik](https://www.hackthebox.com/machines/slonik) | Medium / Linux | NFS、PostgreSQL、备份自动化与本机服务 | 服务优先的单机环境；Web 可作为额外管理/状态面评估 | discovered |
| [Editor](https://www.hackthebox.com/machines/editor) | Easy / Linux | XWiki / Web 编辑平台 → 依赖/模板或代码执行 → SSH/本机提权 | 文档协作 Web 应用、Java 服务和系统边界 | writeup_verified |
| [TwoMillion](https://www.hackthebox.com/machines/twomillion) | Easy / Linux | HTB 风格 Web 邀请/API → 命令注入 → 内部服务/凭据 → SSH/提权 | API、业务逻辑、内部服务与系统链 | writeup_verified |
| [Nexus](https://www.hackthebox.com/machines/nexus) | Linux / Hard（需核对） | Nexus Repository Manager / 软件仓库服务、凭据和本机权限 | 软件供应链/制品仓库管理面；需核实单机依赖 | discovered |
| [Orion](https://www.hackthebox.com/machines/orion) | Linux / Hard（需核对） | Web 应用、PHP 对象注入/反序列化、CVE 链和系统权限 | 适合高级应用与服务链研究 | discovered |
| [Reactor](https://www.hackthebox.com/machines/reactor) | Linux / Hard（需核对） | Web 应用 RCE、凭据/服务和本机提权 | 自定义应用和服务组合，待补原题 Writeup | discovered |
| [Fireflow](https://www.hackthebox.com/machines/fireflow) | Linux / Hard（需核对） | Web RCE、容器/自动化相关攻击面 | 仅研究非容器逃逸的真实 Web/服务部分；不引入容器逃逸题 | discovered |

> Paperwork、Slonik、Nexus、Orion、Reactor、Fireflow 的官方页面/公开索引线索尚不足以锁定完整攻击路径，本表不将推测写成已核实事实。正式进入研究时必须补充原题 Writeup 和准确服务清单。若机器没有有价值的 Web 面/API，则只作为服务场景参考，不强行归为 Web Lab。

### 10.2 OffSec PG：服务本身就是入口，Web 可以是其中一环

PG Walkthroughs 的 115 台机器目录还包含大量并非“先打 Web”的 Linux 场景。以下候选特别适合研究服务枚举、管理平台、数据库、监控系统和 Web 的组合：

| 机器 | OS / 难度（PG 索引参考） | 服务 / 攻击线索 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Clue](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Clue) | Linux / Hard | Cassandra Web 任意文件读取 → FreeSWITCH Event Socket RCE → sudo | 数据库管理 Web 与电话服务组合；服务发现和凭据/权限边界 | writeup_verified |
| [Fantastic](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Fantastic) | Linux / Intermediate | Grafana CVE-2021-43798 任意文件读取 → secret 解密 → 本机服务/权限 | 监控平台、配置密钥和本机服务 | writeup_verified |
| [Monitoring](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Monitoring) | Linux / Intermediate | Nagios XI 默认/弱凭据 → 已认证 RCE → Linux 提权 | 监控管理平台就是主要攻击面 | writeup_verified |
| [Flimsy](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Flimsy) | Linux / Intermediate | HTTP Header 指纹 → Apache APISIX RCE → 主机枚举 | API Gateway/代理是入口，不是传统网站 | writeup_verified |
| [Chatty](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Chatty) | Linux / Intermediate | Rocket.Chat 应用 → 注册/权限边界 → 管理员目标利用 | 实时通信平台和管理端应用 | writeup_verified |
| [Catto](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Catto) | Linux / Intermediate | Gatsby 开发服务 GraphQL introspection → SSH 凭据/提权 | GraphQL 是服务的一部分；适合现代前端开发服务暴露 | writeup_verified |
| [Djinn3](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Djinn3) | Linux / Intermediate | 原始 TCP 服务默认凭据 → Jinja2 SSTI → 系统权限 | 非 Web 初始入口，后续发现 Web 模板/应用边界 | writeup_verified |
| [Hetemit](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Hetemit) | Linux / Easy | 自定义 API 参数 → Python 代码注入 → Shell | API 是服务入口；适合单机轻量自定义应用 | writeup_verified |
| [Election1](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Election1) | Linux / Easy | Web 目录/日志信息 → 凭据 → Serv-U 服务利用 | Web 与 FTP 服务/本地权限关系 | writeup_verified |
| [Exfiltrated](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Exfiltrated) | Linux / Easy | Subrion CMS 默认凭据/上传绕过 → 本机 CVE-2021-4034 | CMS 与系统组件漏洞组合 | writeup_verified |
| [GLPI](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/GLPI) | Linux / Intermediate | GLPI ITSM → htmlawed / CVE-2022-35914 RCE | IT 服务管理平台是主攻击面 | writeup_verified |
| [Pelican](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Pelican) | Linux / Easy | Apache Exhibitor 配置编辑器 RCE → PwnKit | ZooKeeper 管理界面/配置服务是入口 | writeup_verified |
| [Fowsniff](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Fowsniff) | Linux / Easy | OSINT 泄露凭据 → POP3 邮件枚举 → SSH | 邮件服务为主入口；Web 不是必要条件，可作为服务类候选参考 | writeup_verified |
| [Bratarina](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Bratarina) | Linux / Intermediate | SMB 匿名枚举 → 备份文件/密码哈希 → 用户权限 | SMB/文件共享和 Web 信息可组合，但先核实目标是否有有效 Web 面 | writeup_verified |
| [Exghost](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Exghost) | Linux / Intermediate | FTP/PCAP → CVE-2021-22204 ExifTool → 系统权限 | 文件元数据处理与服务入口；可研究是否有同机 Web 上传面 | writeup_verified |

来源：PG Walkthroughs 的机器索引与逐台 README。上述技术链仅作为候选筛选依据；例如 Clue 的 Cassandra Web 与 FreeSWITCH 是否能在单容器内忠实复现、服务端口和权限配置，仍需进一步研究。

### 10.3 HTB 以外的服务型学习资源

| 资源/房间 | 重点 | 如何用于候选库 |
|---|---|---|
| [THM Network Services](https://tryhackme.com/room/networkservices) | FTP、SMB、SSH、数据库等服务枚举和利用 | 作为服务入口和组合场景的技术参考，不直接等同一台综合机器 |
| [THM Linux PrivEsc](https://tryhackme.com/module/privilege-escalation-and-shells) | sudo、SUID、PATH、Cron、Capabilities、NFS 等 | 作为每台 Boot2Root 后半段提权机制的参考 |
| [THM Linux PrivEsc Basics](https://tryhackme.com/room/linprivbasics) | sudo、SUID、PATH、Capabilities、Cron、NFS | 用于设计不同难度的本机权限阶段 |
| [HTB Writeups Knowledge Graph](https://github.com/momenbasel/htb-writeups) | 500+ 机器、服务/技能分类、攻击路径图 | 继续按服务和攻击机制发现候选，而不是只搜 Web 标签 |

## 11. 第三轮筛选结论

本轮应优先深入的候选：

1. **HTB Chemistry**：文件上传解析器 + SQLite + 本机 aiohttp 服务。
2. **HTB CozyHosting**：Spring Boot + PostgreSQL + 凭据与 SSH。
3. **HTB BoardLight**：企业 ERP + 子域名 + Linux 权限。
4. **PG Clue**：Cassandra Web + FreeSWITCH 服务。
5. **PG Fantastic**：Grafana + 文件读取 + 密钥解密。
6. **PG Monitoring**：Nagios XI 管理面 + RCE。
7. **PG Flimsy**：APISIX API Gateway + RCE。
8. **PG Chatty**：Rocket.Chat 实时通信应用。
9. **PG Catto**：GraphQL/Gatsby + SSH。
10. **PG Djinn3**：原始 TCP 服务 + Web SSTI。

本轮候选库已从“Web-first”扩展为“service-aware single-host labs”：Web 可以是初始入口、中间发现的内部服务、管理界面、API，也可以是组合环境中的一个应用；不要求它一定是第一步。


---

## 12. 第四轮候选扩充：更多服务入口与管理应用（Round 04）

本轮主要依据 PG Walkthroughs 的逐台 README，而不是只看机器名。选择标准是：单台 Linux 目标、存在真实服务/管理界面/API/Web 应用，并且公开攻略能看出较完整的枚举和攻击过程。Web 不必是初始入口。

### 12.1 OffSec PG：本轮逐台 README 已核对的候选

| 机器 | OS / 难度 | 公开攻击路径摘要 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Roquefort](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Roquefort) | Linux / Intermediate | Gitea 注册用户 → CVE-2020-14144 Git Hooks RCE → SSH 稳定访问 → run-parts Cron | 真实代码托管平台、注册流程和 Git Hook 执行边界 | writeup_verified |
| [Sar](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Sar) | Linux / Easy | sar2HTML 公开 RCE → root Cron 脚本 | 轻量监控/统计 Web 应用和命令执行 | writeup_verified |
| [Sirol](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Sirol) | Linux / Easy | Kibana Timelion / CVE-2019-7609 Prototype Pollution RCE | 监控/日志分析平台直接成为入口；可研究真实 Kibana 版本和 Canvas 路径 | writeup_verified |
| [Snookums](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Snookums) | Linux / Intermediate | Simple PHP Photo Gallery RFI → MySQL 凭据 → SSH → 本机权限配置 | 图片管理应用、RFI、数据库与系统账户关联 | writeup_verified |
| [Tre](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Tre) | Linux / Intermediate | MantisBT 配置泄露 → Adminer → 数据库用户凭据 → SSH | Bug Tracker + DB Adminer 两个 Web 管理应用；凭据关系自然 | writeup_verified |
| [Sybaris](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Sybaris) | Linux / Intermediate | 匿名 FTP 上传模块 → 未授权 Redis MODULE LOAD → RCE → PwnKit | FTP 与 Redis 两个非 Web 服务之间的文件落点关系 | writeup_verified |
| [Thor](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Thor) | Linux / Hard | OpenLiteSpeed 管理面 → 已认证上传 RCE → SSH → Webmin 服务重启/密码重置 | Web 服务器管理面、Webmin 和 sudo 服务管理关系；原链含口令猜测，需考虑是否保留 | writeup_verified |
| [Zino](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Zino) | Linux / Intermediate | SMB 日志泄露凭据 → Booked Scheduler 管理端 → 已认证 RCE → Cron | SMB 文件共享和预约管理 Web 应用之间的信息关系 | writeup_verified |
| [Vanity](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Vanity) | Linux / Intermediate | 文件上传文件名命令注入 → rsync 备份脚本参数注入 → Root Cron | 文件名处理与备份服务的参数边界，单机链条紧凑 | writeup_verified |
| [Walla](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Walla) | Linux / Easy | 8091 管理登录 → 内置 System Console 命令执行 → PwnKit | 没有传统网站首页；管理服务本身就是攻击入口 | writeup_verified |
| [Shakabrah](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Shakabrah) | Linux / Easy | Ping Web 功能 → OS Command Injection → SUID Vim | 简单 Web 管理功能与本机工具权限结合 | writeup_verified |
| [Nukem](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Nukem) | Linux / Intermediate | WordPress Simple File List RCE → 配置凭据复用 → SUID DOSBox | CMS 插件、数据库配置和特殊 SUID 程序 | writeup_verified |
| [Exghost](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Exghost) | Linux / Intermediate | FTP/PCAP → ExifTool CVE-2021-22204 → 系统权限 | 文件元数据解析与网络服务入口；可考虑增加真实 Web 上传入口，但不得改变原漏洞机制 | writeup_verified |

> 以上攻击路径来自社区 walkthrough README 的摘要，尚不等同于对原始镜像的独立复现。PG 原题软件版本、漏洞前置条件和下载/再分发许可仍需逐台核验。

### 12.2 HTB：服务优先候选的补充研究方向

以下机器可进入候选观察池；在取得完整可信 Writeup 前，只记录研究方向，不把未经核实的攻击链写成事实。

| 机器 | 关注点 | 研究问题 | 状态 |
|---|---|---|---|
| [Broker](https://www.hackthebox.com/machines/broker) | ActiveMQ / 消息队列与 Web 管理面 | 管理控制台、消息服务与本机凭据/执行边界是否可形成轻量单机链？ | discovered |
| [Nineveh](https://www.hackthebox.com/machines/nineveh) | Web 管理面、phpLiteAdmin、LFI | 继续补齐原题版本、Web 服务和 SSH/NFS 条件 | discovered |
| [Jeeves](https://www.hackthebox.com/machines/jeeves) | Jenkins / Windows 服务 | 是否有适合单机 Docker/Linux 的部分？若必须 Windows 则仅保留参考 | deferred |
| [OpenAdmin](https://www.hackthebox.com/machines/openadmin) | OpenNetAdmin、内部服务、凭据 | 现有 Lab 已完成；只作为原题参考，不新建同源复刻 | existing_reference |
| [Nibbles](https://www.hackthebox.com/machines/nibbles) | Nibbleblog、文件上传、sudo | 现有 Lab 已完成；作为技术/难度参考 | existing_reference |
| [Monitoring](https://www.hackthebox.com/machines/monitoring) | Zabbix / 监控管理面 | 与 PG Monitoring 区分原题；需核对具体版本与攻击路径 | discovered |

### 12.3 本轮候选分组观察

- **代码托管/开发平台：** Roquefort（Gitea）。适合研究注册用户、Git Hook 和代码托管权限。
- **监控/运维平台：** Sirol（Kibana）、Fantastic（Grafana）、Sar（sar2HTML）、Clue（Cassandra Web）。这类服务不是普通 CMS，但管理界面往往持有高权限和敏感配置。
- **业务管理平台：** Tre（MantisBT + Adminer）、Zino（Booked Scheduler）、Thor（OpenLiteSpeed + Webmin）。适合把管理应用、配置凭据和系统服务联系起来。
- **文件与备份链：** Snookums、Vanity、Nukem。适合研究上传/文件处理/备份任务与系统权限之间的真实关系。
- **纯服务入口：** Sybaris（FTP + Redis）、Walla（管理 Console）、Exghost（FTP/PCAP/ExifTool）。Web 可以不作为初始入口。

## 13. 当前候选库规模与质量说明

- 候选库已覆盖 HTB、OffSec PG、TryHackMe、VulnHub 和 GitHub/开源应用方向。
- PG Walkthroughs 的 115 台机器索引提供了大量后续研究线索；不能将其 115 台全部视为适合 Docker 复刻的候选。
- 现阶段“候选”包含 writeup_verified 和 discovered 两种状态。只有前者有可追溯的公开攻击路径摘要；仍需原始版本/依赖和 Docker 可行性审查。
- 对已完成的 AttackBoxModule 原题（如 OpenAdmin、Nibbles）只保留参考，不作为新建复刻项目。
- 不按漏洞类别重复性淘汰；同源同版本同攻击体验的重复复刻才需要合并/排除。


---

## 14. 第五轮候选扩充：服务入口与跨服务关联（Round 05）

本轮继续采用“服务优先”的筛选方式，并直接读取 PG Walkthroughs 的逐台 README。机器不要求以 Web 为初始入口；只要单机内存在有价值的 Web/API/管理服务，或有机会与 Web 应用合理组合，就保留。

### 14.1 OffSec PG：本轮逐台 README 已核对

| 机器 | OS / 难度 | 公开攻击路径摘要 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Djinn3](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Djinn3) | Linux / Intermediate | 原始 TCP ticket 服务 → 工单同步到 Flask Web → Jinja2 SSTI → RCE | 非 HTTP 服务是入口，数据同步到 Web 应用；两个服务有真实业务关联 | writeup_verified |
| [Fowsniff](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Fowsniff) | Linux / Easy | security.txt / OSINT → POP3 邮箱 → 邮件泄露 SSH 凭据 → 内核提权 | 邮件服务是核心信息源；适合邮件与 Web 公告/OSINT 的组合 | writeup_verified |
| [ICMP](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/ICMP) | Linux / Intermediate | Monitorr 1.7.6 RCE → 配置/解密脚本发现密码 → SSH → sudo hping3 通过 ICMP 外带 Root SSH Key | 监控 Web、凭据发现和原始网络协议结合 | writeup_verified |
| [Katana](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Katana) | Linux / Easy | 多 HTTP 端口枚举 → 一个端口上传、另一个端口提供文件 → Web Shell → sudo Python | 同一主机多个 Web 服务的文件落点关系；玩家必须完整枚举端口 | writeup_verified |
| [Moneybox](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Moneybox) | Linux / Intermediate | Web 页面源码隐藏 stego passphrase → 匿名 FTP 下载图片 → steganography → SSH → loopback 用户切换 → sudo Perl | Web、FTP、隐写和本机用户切换组合 | writeup_verified |
| [LazySysAdmin](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/LazySysAdmin) | Linux / Easy | SMB notes 文件泄露密码 → WordPress 用户名 → SSH → sudo | SMB 是初始信息来源，Web 与系统账户共享身份线索 | writeup_verified |
| [Election1](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Election1) | Linux / Easy | Web 递归目录枚举 → 日志泄露 SSH 凭据 → Serv-U 本机提权 | 日志文件和服务版本线索串联，Web 不是直接 RCE 入口 | writeup_verified |
| [Empire-breakout](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Empire-breakout) | Linux / Easy | 页面源码 Brainfuck 解码 → SMB 用户枚举 → Webmin Terminal → 备份密码 → Root | Webmin 管理面与 SMB 用户枚举互相补充 | writeup_verified |
| [Lampiao](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Lampiao) | Linux / Easy | 非标准端口 Drupal 7 / CVE-2018-7600 → 配置凭据 → 内核提权 | 经典 CMS 单机 Boot2Root；与 DC-1 技术重叠但原题体验不同 | writeup_verified |
| [Bratarina](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Bratarina) | Linux / Intermediate | SMB 备份泄露账户 → SMTPD 文件覆盖漏洞 → SSH/UID 0 | SMB + SMTP 的服务组合，完全不依赖 Web-first 入口 | writeup_verified |
| [Seppuku](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Seppuku) | Linux / Hard | Web 目录泄露主机名 → SSH 受限 Shell → 多用户凭据/密钥切换 → sudo 路径遍历 | 多用户横向移动与受限 Shell；Web 仅提供侦察线索 | writeup_verified |
| [Sona](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Sona) | Linux / Intermediate | Telnet 安全问题问答 → Sonatype Nexus Repository Manager RCE → PwnKit | Telnet 是初始信息/认证服务，制品仓库管理面是 Web 入口 | writeup_verified |
| [Sorcerer](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Sorcerer) | Linux / Intermediate | Web ZIP 文件泄露 SSH Key 和 scp wrapper → 受限 SCP 覆盖脚本 → SUID start-stop-daemon | 文件下载、受限传输协议和本机 SUID 组合 | writeup_verified |
| [Sumo](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Sumo) | Linux / Easy | CGI ShellShock / CVE-2014-6271 → 旧内核 Dirty COW | 经典 CGI 与系统漏洞链；适合作为历史漏洞训练候选 | writeup_verified |
| [SunsetTwilight](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/SunsetTwilight) | Linux / Intermediate | FTP 匿名 + SMB → 多端口 Gallery 上传绕过 → 本机凭据/权限问题 | FTP、SMB 和 Web 上传跨服务发现 | writeup_verified |
| [Surf](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Surf) | Linux / Intermediate | PHPFusion 客户端 Token 篡改 → Authenticated RCE → 配置凭据复用 → sudo PHP 脚本 | 客户端认证状态与服务端授权边界；Web foothold 后仍有用户权限链 | writeup_verified |
| [Twiggy](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Twiggy) | Linux / Easy | SaltStack Master 服务 → CVE-2020-11651/11652 类文件读写 → SSH | Salt 管理服务是主要入口，不需要传统 Web 首页 | writeup_verified |
| [Y0usef](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Y0usef) | Linux / Easy | 管理路径 IP 限制 → X-Forwarded-For 绕过 → 默认凭据/上传 → SSH/sudo | 反向代理信任头与管理面访问控制 | writeup_verified |

> 这些路径来自社区 PG Walkthroughs README 摘要，不等于对原始镜像的独立复现。旧内核漏洞、弱口令、暴力破解等元素是否保留，应在设计阶段单独判断；用户偏好不是纯暴力破解题，不能把 Hydra 作为唯一教学内容。

### 14.2 HTB：补充服务型观察池

| 机器 | 关注点 | 初步研究价值 | 状态 |
|---|---|---|---|
| [Broker](https://www.hackthebox.com/machines/broker) | ActiveMQ / 消息队列管理面 | 消息队列管理控制台、协议和配置边界 | discovered |
| [CozyHosting](https://www.hackthebox.com/machines/cozyhosting) | Spring Boot / PostgreSQL | 现代 Java Web 与数据库凭据链 | writeup_verified |
| [Chemistry](https://www.hackthebox.com/machines/chemistry) | CIF 文件解析 / SQLite / aiohttp | 文件格式解析器与本机服务 | writeup_verified |
| [BoardLight](https://www.hackthebox.com/machines/boardlight) | Dolibarr ERP | 企业应用、子域名与本机权限 | writeup_verified |
| [Analytics](https://www.hackthebox.com/machines/analytics) | Metabase | 数据分析平台、配置和数据库凭据 | writeup_verified |
| [Bank](https://www.hackthebox.com/machines/bank) | Web/FTP/上传 | 经典多服务入口和文件处理 | writeup_verified |
| [Blocky](https://www.hackthebox.com/machines/blocky) | WordPress + Java 插件 | Web 与 Java 配置凭据关联 | writeup_verified |
| [Editor](https://www.hackthebox.com/machines/editor) | XWiki / Java 服务 | 文档协作应用和服务端执行边界 | writeup_verified |
| [TwoMillion](https://www.hackthebox.com/machines/twomillion) | 邀请 API / 命令执行 | API 业务逻辑、请求处理和内部服务 | writeup_verified |

### 14.3 VulnHub / OSCP-like 补充观察池

| 机器 | 主要方向 | 研究价值 | 状态 |
|---|---|---|---|
| [Kioptrix: Level 1](https://www.vulnhub.com/entry/kioptrix-level-1-1,22/) | Samba / HTTP / 旧服务 | 经典服务枚举与单机入门 | discovered |
| [Kioptrix: Level 1.2](https://www.vulnhub.com/entry/kioptrix-level-12-3,24/) | LotusCMS / Web RCE / 内核提权 | Web 与老系统组合 | discovered |
| [Kioptrix: Level 1.3](https://www.vulnhub.com/entry/kioptrix-level-13-4,25/) | SQLi / SSH / MySQL UDF | Web 到数据库再到系统执行 | discovered |
| [DC-3](https://www.vulnhub.com/series/dc,199/) | Joomla SQLi / 密码恢复 / Kernel | CMS 数据库攻击与系统权限 | discovered |
| [ICA: 1](https://www.vulnhub.com/) | Web 配置文件 / 数据库 / sudo PATH | 服务凭据与本机权限 | discovered |
| [Worst Western Hotel](https://www.vulnhub.com/) | 配置泄露 / SOCKS5 / CRM-QloApps | 代理与内部业务应用的单机组合线索 | discovered |
| [CengBox: 1](https://www.vulnhub.com/) | SQLi / 文件上传 / Cron | 完整 Web kill chain 的 OSCP-like 参考 | discovered |
| [The Library: 1](https://www.vulnhub.com/) | SQLi / FTP 上传 / 凭据 | 数据库和文件服务组合 | discovered |
| [Tommy Boy: 1](https://www.vulnhub.com/) | OSINT / 多阶段凭据 / Web Shell | OSINT 和服务枚举 | discovered |
| [BlueSky: 1](https://www.vulnhub.com/) | 注册应用 / package.json 劫持 | Node 依赖/应用供应链路径 | discovered |

> VulnHub 观察池中部分名称仅从社区 OSCP walkthrough 索引发现，当前没有逐台核对官方下载条目和原始镜像版本，因此先标为 discovered。不能把第三方 Walkthrough 的归类当成 VulnHub 官方难度。

## 15. 本轮候选观察结论

本轮最值得进一步研究的场景：

1. **PG Djinn3**：TCP Ticket 服务和 Flask Web 应用之间存在真实数据同步，Web SSTI 是后续攻击面。
2. **PG Sona**：Telnet 先给认证线索，Nexus Repository Manager 才是 Web 管理面入口。
3. **PG Bratarina**：SMB 与 SMTP 服务组合，适合完全非 Web-first 的场景。
4. **PG ICMP**：监控 Web 应用 + ICMP 数据通道 + 本机权限。
5. **PG Katana**：多个 HTTP 端口间的上传/文件服务关系。
6. **PG Moneybox**：Web 页面线索 + FTP 文件 + steganography + SSH。
7. **PG Twiggy**：SaltStack 管理服务本身就是攻击入口。
8. **PG Seppuku**：多用户凭据/受限 Shell 的系统型综合题，Web 只承担线索发现。

本轮候选扩充后，目录涵盖 HTB、PG、THM、VulnHub 和服务型单机 Boot2Root。所有候选仍须经过原题版本、攻击路径、资源和 Docker 可行性核实。


---

## 16. 第六轮候选扩充：Hard / Insane 与多 Flag 单机 Fortress（Round 06）

本轮增加两个重点来源：
1. HTB Hard / Insane Linux 单机机器，尤其是多应用、多协议和复杂 Web-to-service 攻击链。
2. HTB Fortresses。Fortress 是单主机、多 Flag 的高密度环境，和 TryToPwn 的“一台 Lab 多个 Challenge/Flag”模式非常接近。这里只研究单主机 Fortress，不纳入多机 ProLab。

### 16.1 HTB Hard / Insane：优先研究

| 机器 | 难度 / OS | 公开攻击链与服务 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Caption](https://www.hackthebox.com/machines/caption) | Hard / Linux | GitBucket 源码/提交泄露 → HAProxy/Varnish 缓存投毒 → 管理员 XSS → H2C Smuggling → 内部 copyparty 路径遍历 → SSH Key → Apache Thrift 命令注入 | 极高密度单机多服务链，涵盖 Git、反向代理、缓存、浏览器、HTTP/2、内部文件服务和 Thrift | writeup_verified |
| [Mailroom](https://www.hackthebox.com/machines/mailroom) | Hard / Linux | Stored XSS → 内部 SSRF → MongoDB 注入 → 容器内命令执行 → KeePass/键盘记录链（细节需复核） | 多应用/服务与管理员浏览器、内部服务、NoSQL 的组合；需检查是否涉及容器逃逸 | writeup_verified |
| [BlockSynergy](https://www.hackthebox.com/machines/blocksynergy) | Insane / Linux | Flask 区块链业务逻辑 → 伪造奖励 → VIP 节点 SSRF → URL userinfo 命令注入 → 智能合约 Hook 路径遍历写 SSH Key → FTP 凭据 → 备份 TOCTOU | 自定义业务应用；业务逻辑、SSRF、命令注入、文件写入和竞态组合在单机内 | writeup_verified |
| [Helix](https://www.hackthebox.com/machines/helix) | Medium / Linux | VHost → Apache NiFi 1.21.0 / H2 JDBC RCE → SSH Key → OPC UA 工业协议 → sudo 维护控制台 | Web 管理平台入口，后半段是工业协议与安全状态逻辑 | writeup_verified |
| [Sorcery](https://www.hackthebox.com/machines/sorcery) | Insane / Linux | Neo4j/Cypher Injection → WebAuthn Passkey 注册/XSS → Kafka 协议 → FreeIPA | 图数据库、浏览器身份验证、消息队列和身份服务组合；依赖很重 | writeup_verified |
| [NanoCorp](https://www.hackthebox.com/machines/nanocorp) | Hard / Linux | 自定义网络协议、二进制分析、服务端漏洞利用 | 非 Web-first 服务型候选；研究是否存在可组合的管理面 | writeup_verified |
| [Oouch](https://www.hackthebox.com/machines/oouch) | Insane / Linux | OAuth2/CSRF → SSRF → D-Bus → uWSGI | OAuth、SSRF 和本机服务边界组合；容器内 D-Bus 可行性需验证 | writeup_verified |
| [Travel](https://www.hackthebox.com/machines/travel) | Insane / Linux | SSRF/Gopher → Memcached 污染 → PHP 反序列化 → LDAP | Web、缓存、序列化和目录服务组合 | writeup_verified |
| [Response](https://www.hackthebox.com/machines/response) | Insane / Linux | 高级 SSRF → Socket.IO 内部聊天应用 → 源码/LDAP | 内部 Web 服务不是初始入口；适合研究 SSRF 后的服务发现 | writeup_verified |
| [Derailed](https://www.hackthebox.com/machines/derailed) | Insane / Linux | Rails 用户名/XSS → 管理员 CSRF → Ruby open() pipe 注入 | 浏览器信任边界和 Ruby 文件 API 组合 | writeup_verified |
| [Corporate](https://www.hackthebox.com/machines/corporate) | Insane / Linux | CSP 绕过 XSS → Cookie/Bitwarden Vault → Gitea/LDAP | 浏览器、密码库、代码托管和身份目录多阶段攻击链 | writeup_verified |
| [Laser](https://www.hackthebox.com/machines/laser) | Insane / Linux | 网络打印机/文档服务 → gRPC/Protobuf → Solr SSRF → Python Pickle 反序列化 | 打印/文档协议、RPC、搜索服务和序列化组合 | writeup_verified |
| [Unbalanced](https://www.hackthebox.com/machines/unbalanced) | Insane / Linux | rsync 备份 → EncFS → Squid Proxy → XPath 注入 → Pi-hole RCE | 备份、加密文件系统、代理和 DNS 管理应用组合 | writeup_verified |
| [Zetta](https://www.hackthebox.com/machines/zetta) | Insane / Linux | FTP bounce / IPv6 → rsync → PostgreSQL 注入 | 网络协议、IPv6、文件同步和数据库服务 | writeup_verified |
| [Quick](https://www.hackthebox.com/machines/quick) | Insane / Linux | QUIC/HTTP3 → ESI 注入/SSRF → 工单系统竞态 | 非传统 HTTP 协议、边缘处理和业务竞态 | writeup_verified |
| [Mischief](https://www.hackthebox.com/machines/mischief) | Insane / Linux | SNMP 枚举 → IPv6 服务发现 → 命令注入 | SNMP/IPv6 服务优先入口；适合服务型候选 | writeup_verified |
| [CrossFit](https://www.hackthebox.com/machines/crossfit) | Insane / Linux | XSS → CORS/CSRF → 子域名管理账户 → FTP 上传 → 命令执行 | 浏览器跨源安全与 FTP/Web 组合 | writeup_verified |
| [Nightmare](https://www.hackthebox.com/machines/nightmare) | Insane / Linux | 二阶 SQLi（用户名注册后在登录时触发）→ 应用权限提升 | 二阶输入流和延迟触发的应用逻辑 | writeup_verified |
| [Patents](https://www.hackthebox.com/machines/patents) | Insane / Linux | DOCX 上传 XXE → LFI → 自定义二进制漏洞 | 文档解析、文件读取和本机二进制服务组合 | writeup_verified |
| [Gofer](https://www.hackthebox.com/machines/gofer) | Insane / Linux | Gopher SSRF → 内部代理 → LibreOffice 文档宏/文件处理 → tcpdump 权限 | 代理协议、文档处理与本机网络工具 | writeup_verified |

> 难度与攻击链以公开 HTB 机器索引和 Writeup 为依据。正式设计时仍需核实官方机器页面、原题版本、服务拓扑和容器可行性。Mailroom 需特别确认是否要求容器逃逸；若涉及容器逃逸，不纳入当前题目范围。

### 16.2 HTB Hard：补充单机候选

| 机器 | 难度 / OS | 技术线索 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Barrier](https://www.hackthebox.com/machines/barrier) | Hard / Linux | Authentik SAML CVE-2024-45409 → Guacamole RCE → GitLab CI/CD secrets | 身份联合、远程桌面网关和 CI/CD 凭据；评估依赖体积 | writeup_verified |
| [Guardian](https://www.hackthebox.com/machines/guardian) | Hard / Linux | IDOR → PhpSpreadsheet XSS → PHP Filter Chain Injection → RCE | 业务访问控制、文档处理和 PHP 执行链 | writeup_verified |
| [Giveback](https://www.hackthebox.com/machines/giveback) | Hard / Linux | GiveWP WordPress 插件 RCE → PHP-CGI → Kubernetes Secrets | WordPress/PHP-CGI 值得研究；Kubernetes 部分暂不纳入轻量单机 Docker 计划 | deferred |
| [Gavel](https://www.hackthebox.com/machines/gavel) | Hard / Linux | PDO Backtick SQLi → runkit 函数替换 → Unix Socket sudo | PHP 语言/数据库边界和 Unix Socket 权限 | writeup_verified |
| [Fries](https://www.hackthebox.com/machines/fries) | Hard / Linux | 自定义 Web 应用和多阶段利用 | 无公开 CVE 的自定义业务逻辑攻击 | discovered |
| [Snapped](https://www.hackthebox.com/machines/snapped) | Hard / Linux | Nginx UI 管理面和静态站点利用 | 管理面、备份/静态站点和本机服务关系 | writeup_verified |
| [RustyKey](https://www.hackthebox.com/machines/rustykey) | Hard / Linux | Rust 二进制分析、自定义加密和内存安全 | 非 Web 服务候选，可研究是否存在协议/API 入口 | writeup_verified |

### 16.3 HTB Fortresses：多 Flag 单主机，强烈建议研究

HTB Writeups Knowledge Graph 的 Fortresses 索引将 Fortresses 描述为**单主机、多 Flag、多个攻击向量**的挑战。这种形式和 TryToPwn 的 Lab 复用、多 Challenge、多 Flag 设计非常接近。这里只研究单主机 Fortress，不纳入多机 ProLab。

| Fortress | 创建方 | Flag 数量 | 公开方向 | 研究价值 | 状态 |
|---|---|---:|---|---|---|
| [Jet](https://www.hackthebox.com/blog/jet-fortress) | Jet | 11 | 多服务利用、多个独立攻击向量 | 单台主机上安排多枚 Flag 和不同难度攻击路径 | writeup_verified |
| [Akerva](https://www.hackthebox.com/blog/akerva-fortress) | Akerva | 8 | WordPress、SNMP、Web 攻击链 | Web 与 SNMP 跨服务组合 | writeup_verified |
| [Context](https://www.hackthebox.com/blog/context-fortress) | Context / Accenture Security | 7 | Web + Infrastructure | 多 Flag 目标、应用与基础设施攻击面 | discovered |
| [Synacktiv](https://www.hackthebox.com/blog/synacktiv-fortress) | Synacktiv | 多枚 | Symfony、PHP、子域名、AppSec | 企业 AppSec 团队设计的真实应用安全场景 | writeup_verified |
| [Faraday](https://www.hackthebox.com/blog/faraday-fortress) | Faraday | 7 | 通用渗透测试、多 Flag | 多种服务/漏洞组织成单机多 Flag 体验 | discovered |
| [AWS](https://www.hackthebox.com/blog/amazon-web-services-fortress) | Amazon Web Services | 多枚 | AWS IAM、Lambda、S3、DynamoDB、SQS | 云安全多 Flag 参考；需真实云服务或模拟云环境，暂不列入 Linux Docker 优先队列 | deferred |

> Fortress 是第三方公司为 HTB 制作的受限训练内容。这里只记录公开介绍和学习价值，不复制受限题目内容、Flag 或专有实现。TryToPwn 只能独立重建相同类别的真实技术机制。

### 16.4 本轮候选筛选结论

**优先深入研究：**
1. Caption — 单机多层代理、缓存、浏览器、HTTP/2、内部服务和 Thrift。
2. BlockSynergy — 自定义业务逻辑、SSRF、命令注入、文件写入、TOCTOU。
3. Helix — Apache NiFi、H2、OPC UA，Web 管理面与工业协议结合。
4. Mailroom — XSS、SSRF、MongoDB 和 KeePass，多应用/服务组合。
5. Akerva Fortress — WordPress + SNMP，多 Flag 单机。
6. Jet Fortress — 11 Flag 多服务单机设计。
7. Synacktiv Fortress — Symfony 与企业 AppSec。
8. Guardian — IDOR、文档处理、XSS 和 PHP Filter Chain。
9. Sorcery — Neo4j、WebAuthn、Kafka、FreeIPA（资源成本高，作为专家级储备）。
10. Laser — 打印/文档、gRPC、Solr、Pickle。

**暂缓或限制：**
- Giveback：只研究 Web/PHP 部分；不把 Kubernetes Secrets/集群依赖带入单机 Docker 方案。
- Mailroom：先核实是否需要容器逃逸；不做容器逃逸。
- Ariekei、Stacked、Hercules 等依赖容器逃逸或 Docker API/宿主机边界的机器不作为当前复刻目标。
- AWS Fortress：仅作为云安全多 Flag 设计参考，当前不要求真实云环境。
- 多机 ProLabs、Endgames 仍不纳入。


---

## 17. 第七轮候选扩充：Insane Linux 与 Fortress 多 Flag 深入研究（Round 07）

本轮继续从 HTB Insane/Linux 和 Fortress 公开索引中筛选，并重点区分：
- **原题复刻价值**：是否值得忠实重建原始单机攻击体验。
- **组合重构价值**：是否适合抽取其中真实应用/服务，与其他来源组合成 TryToPwn 单机环境。

### 17.1 HTB Insane / Hard Linux：新增候选

| 机器 | 难度 / OS | 公开攻击面与主要技术 | 原题复刻价值 | 组合重构价值 | 状态 |
|---|---|---|---:|---:|---|
| [PlayerTwo](https://www.hackthebox.com/machines/playertwo) | Insane / Linux | Twirp/Protobuf API、固件更新机制、二进制/内存漏洞 | 4/5 | 5/5 | writeup_verified |
| [Dyplesher](https://www.hackthebox.com/machines/dyplesher) | Insane / Linux | 暴露 Git 凭据、Minecraft 插件 RCE、Wireshark 组流量分析 | 4/5 | 4/5 | writeup_verified |
| [Fatty](https://www.hackthebox.com/machines/fatty) | Insane / Linux | Java 厚客户端逆向、客户端/服务端协议、不安全反序列化、Classpath 注入 | 4/5 | 5/5 | writeup_verified |
| [CTF](https://www.hackthebox.com/machines/ctf) | Insane / Linux | LDAP Injection、OTP 绕过、Token 操作 | 4/5 | 5/5 | writeup_verified |
| [Intense](https://www.hackthebox.com/machines/intense) | Insane / Linux | SQL truncation、SNMP 认证/RCE、定制 SUID 二进制 | 4/5 | 5/5 | existing_reference |
| [Undetected](https://www.hackthebox.com/machines/undetected) | Insane / Linux | Apache 模块后门分析、自定义内核模块/后门分析 | 4/5 | 3/5 | writeup_verified |
| [Sink](https://www.hackthebox.com/machines/sink) | Insane / Linux | HTTP Request Smuggling、管理员会话、AWS Secrets Manager/KMS | 5/5 | 5/5 | writeup_verified |
| [Nightmare](https://www.hackthebox.com/machines/nightmare) | Insane / Linux | 注册时写入、登录时触发的 Second-order SQLi | 4/5 | 5/5 | writeup_verified |
| [Jail](https://www.hackthebox.com/machines/jail) | Insane / Linux | NFS、定制二进制、受限 Vim 环境/逃逸 | 3/5 | 3/5 | discovered |
| [Rope](https://www.hackthebox.com/machines/rope) | Insane / Linux | 格式化字符串、栈溢出、Canary、ret2libc | 4/5 | 2/5 | writeup_verified |

> 评分是研究优先级判断，不是平台难度或质量评级。PlayerTwo、Fatty 在本表重复出现的技术视角已合并，实际只算一台候选。HTB 页面和公开 Writeup 应在正式设计前再次核对。

### 17.2 其他值得补充的 HTB Linux 单机参考

| 机器 | 难度 / OS | 攻击面 | 研究价值 | 状态 |
|---|---|---|---|---|
| [Brainfuck](https://www.hackthebox.com/machines/brainfuck) | Insane / Linux | WordPress 插件、加密线索、LXD | Web 与加密线索值得研究；原题 Root 路径依赖 LXD/容器边界，按当前不做容器逃逸规则，完整复刻暂缓 | deferred |
| [Patents](https://www.hackthebox.com/machines/patents) | Insane / Linux | DOCX/XXE、LFI、自定义二进制 | 文档处理服务和 Web 文件读取的组合；已在 Round 06，保留交叉索引，不重复计数 | existing_candidate |
| [CrossFitTwo](https://www.hackthebox.com/machines/crossfittwo) | Insane / BSD | Unbound DNS、WebSocket、YubiKey/OTP | 非 Linux 目标，作为协议/认证设计参考，不进入当前 Docker Linux 优先队列 | deferred |
| [Fulcrum](https://www.hackthebox.com/machines/fulcrum) | Insane / Linux（原题含多主机 pivot） | XXE、PowerShell、跨主机网络 pivot | 由于原题攻击链依赖多主机，不符合单机范围；仅保留 XXE 技术参考 | deferred |
| [Stacked](https://www.hackthebox.com/machines/stacked) | Insane / Linux | XSS、LocalStack/AWS、Lambda | 原题后段涉及容器/云边界，当前只作为 XSS→内部服务的参考，不纳入完整复刻 | deferred |

### 17.3 HTB Fortress：补充可复核的公开研究入口

| Fortress | 公开资料 | 公开设计信息 | 研究重点 | 状态 |
|---|---|---|---|---|
| Jet | [社区完整索引](https://github.com/momenbasel/htb-writeups/blob/main/fortresses/README.md) / [Ikonw writeup](https://ik0nw.github.io/2020/09/21/HTB-fortress-Jet/) | 11 Flags；单主机、多服务、多攻击向量、逐步增加难度 | 每枚 Flag 是否独立、是否有共享前置条件、攻击面如何发现 | writeup_verified |
| Akerva | [AKERVA GitHub Writeup](https://github.com/Alwil17/AKERVA) / [社区 writeup](https://ik0nw.github.io/2020/09/19/HTB-fortress-akerva/) | 8 Flags；WordPress、SNMP、凭据发现和多阶段攻击 | Web 与 SNMP 如何在一台主机中形成多个 Flag 目标 | writeup_verified |
| Context | [社区索引](https://github.com/momenbasel/htb-writeups/blob/main/fortresses/README.md) | 7 Flags；Web 与基础设施方向 | 多 Flag 的分布、目标发现方式与 Flag 独立性 | discovered |
| Synacktiv Dojo | [HTB 官方文章](https://www.hackthebox.com/blog/synacktiv-fortress) / [公开 writeup](https://manesec.github.io/2024/03/27/htb-fortresses/Synacktiv/) | Symfony、PHP、Profiler、VHost、AppSec 与基础设施 | 企业应用的多攻击面和源码/配置分析 | writeup_verified |
| Faraday | [HTB 官方文章](https://www.hackthebox.com/blog/faraday-fortress) / [公开 writeup](https://manesec.github.io/2024/03/21/htb-fortresses/Faraday/) | 7 Flags；多种渗透测试技术 | 任务结构、Flag 之间的依赖和多攻击入口 | writeup_verified |

> Fortress 的 Flag 数量和公开方向来自社区整理及公开资料。不同版本/赛季可能有变化，正式设计前应核对官方公开介绍。受限的 Fortress 原始内容、Flag 和专有素材不复制。

### 17.4 第七轮优先候选结论

**高优先级：**
1. Sink：HTTP Request Smuggling → Secrets Manager/KMS，Web 与云服务密钥管理组合。
2. PlayerTwo：Twirp/Protobuf API + 固件更新 + 二进制分析。
3. Fatty：Java 厚客户端与服务端反序列化。
4. Intense：SQL truncation + SNMP + 自定义二进制。
5. CTF：LDAP Injection + OTP + Token。
6. Jet Fortress：多 Flag 单机设计研究。
7. Akerva Fortress：WordPress + SNMP 多 Flag 设计。
8. Synacktiv Dojo：Symfony / AppSec 多攻击面。

**暂缓：**
- Brainfuck：LXD 路径与当前不做容器逃逸原则冲突。
- Fulcrum：多主机 pivot 不符合范围。
- CrossFitTwo：BSD 不符合 Linux Docker 当前优先约束。
- Stacked：涉及容器/云边界，只保留部分技术参考。


---

## 18. 第八轮候选扩充：HTB Hard Linux 服务与应用攻击链（Round 08）

本轮从 HTB Hard 机器索引中筛选 Linux 目标，优先保留有完整公开 Writeup、且不依赖多机 AD 或容器逃逸的场景。以下难度以索引归类为参考，最终以 HTB 官方机器页面为准。

### 18.1 优先研究：多服务 / 应用 / 协议组合

| 机器 | 难度 / OS | 公开攻击链摘要 | 原题复刻价值 | 组合重构价值 | 状态 |
|---|---|---|---:|---:|---|
| [Writer](https://www.hackthebox.com/machines/writer) | Hard / Linux | SQLi 文件读取 → Postfix/SMTP 邮件处理命令注入 → apt Pre-Invoke 提权 | Web 数据库与邮件服务、系统包管理钩子连接自然 | 4/5 | 5/5 | writeup_verified |
| [MonitorsThree](https://www.hackthebox.com/machines/monitorsthree) | Medium / Linux | Cacti SQLi → 管理权限 → Duplicati 备份服务认证/恢复路径 | 监控 Web + 备份管理服务组合，两个真实管理面 | 5/5 | 5/5 | writeup_verified |
| [Compiled](https://www.hackthebox.com/machines/compiled) | Hard / Linux | Gitea → Go 二进制逆向 → Git Hook 执行链 | 代码托管、定制客户端/服务程序与 Git Hook | 5/5 | 5/5 | writeup_verified |
| [Snoopy](https://www.hackthebox.com/machines/snoopy) | Hard / Linux | DNS Zone Transfer → BIND9 更新/漏洞链 → DNS 劫持 SSH → Git Hook 提权 | DNS、SSH、代码仓库/Hook 的服务关联，Web 不必是入口 | 4/5 | 5/5 | writeup_verified |
| [Vessel](https://www.hackthebox.com/machines/vessel) | Hard / Linux | PyInstaller 程序逆向 → Node.js Regex ReDoS/认证边界 → PDF 生成服务利用 | 自定义应用、Node 服务和 PDF 解析/生成链 | 4/5 | 5/5 | writeup_verified |
| [Extension](https://www.hackthebox.com/machines/extension) | Hard / Linux | Gitea → 共享 Snippet 注入 → 浏览器扩展攻击 | 代码托管、共享内容和浏览器扩展权限边界 | 4/5 | 5/5 | writeup_verified |
| [Moderators](https://www.hackthebox.com/machines/moderators) | Hard / Linux | WordPress 自定义插件 → VNC 凭据恢复 → SSH → 密码哈希规则 | CMS 插件、远程桌面服务配置和系统凭据 | 4/5 | 4/5 | writeup_verified |
| [Pollution](https://www.hackthebox.com/machines/pollution) | Hard / Linux | XXE → Redis → Prototype Pollution → RCE | XML 解析、缓存服务和 Node.js 对象模型的组合 | 5/5 | 5/5 | writeup_verified |
| [Yummy](https://www.hackthebox.com/machines/yummy) | Hard / Linux | JWT 伪造 → 管理功能 → Cron 竞态 → rsync 写入 SSH Key | 身份认证、后台任务和文件同步权限边界 | 4/5 | 5/5 | writeup_verified |
| [Lantern](https://www.hackthebox.com/machines/lantern) | Hard / Linux | Blazor/.NET 应用漏洞 → 内部服务发现 → 自定义服务利用 | .NET Web 与本机服务组合，适合非 PHP 技术栈 | 4/5 | 5/5 | writeup_verified |
| [Resource](https://www.hackthebox.com/machines/resource) | Hard / Linux | ITDB 应用 → SSH CA 私钥 → SSH 证书伪造 → Root | IT 管理数据库、SSH CA 信任和系统身份边界 | 4/5 | 5/5 | writeup_verified |
| [Seventeen](https://www.hackthebox.com/machines/seventeen) | Hard / Linux | 考试管理应用 SQLi → Roundcube Stored XSS → Docker Compose 管理链 | 两个 Web 应用、邮件客户端和后台部署配置 | 4/5 | 5/5 | writeup_verified |
| [CarpeDiem](https://www.hackthebox.com/machines/carpediem) | Hard / Linux | Backdrop CMS → Trudesk 工单系统 → VoIP CDR 分析 | CMS、工单平台和电话记录之间的业务关联；原题 Docker pivot 部分不纳入 | 3/5 | 5/5 | deferred |
| [RainyDay](https://www.hackthebox.com/machines/rainyday) | Hard / Linux | API 利用 → Python Pickle 反序列化 → Docker Secret | API、Python 序列化和 Secret 管理；需核实是否涉及容器边界 | 4/5 | 4/5 | discovered |
| [Falafel](https://www.hackthebox.com/machines/falafel) | Hard / Linux | PHP Type Juggling → Boolean Blind SQLi → 文件写入/系统提权 | 同一 Web 应用多个输入/认证缺陷，适合多 Challenge | 4/5 | 4/5 | writeup_verified |
| [Chainsaw](https://www.hackthebox.com/machines/chainsaw) | Hard / Linux | 智能合约/区块链应用 → IPFS → SUID 程序 | Web3 应用、内容寻址存储和本机权限 | 4/5 | 4/5 | service_reference_only |

### 18.2 其他 Hard Linux 参考

| 机器 | 技术方向 | 研究价值 | 状态 |
|---|---|---|---|
| [Usage](https://www.hackthebox.com/machines/usage) | Laravel Blind SQLi、laravel-admin 文件上传、Cron | 现有 AttackBox Lab；只保留原题参考 | existing_reference |
| [Writer](https://www.hackthebox.com/machines/writer) | SQLi、SMTP、apt hook | 已列入优先研究，不重复计数 | existing_candidate |
| [Compiled](https://www.hackthebox.com/machines/compiled) | Gitea、Go、Git Hooks | 已列入优先研究，不重复计数 | existing_candidate |
| [Undetected](https://www.hackthebox.com/machines/undetected) | Apache/Kernel Module 后门分析 | 逆向与防御性分析、服务完整性 | existing_candidate |
| [Gofer](https://www.hackthebox.com/machines/gofer) | Gopher SSRF、代理、文档处理 | 已列入 Round 06，不重复计数 | existing_candidate |

### 18.3 本轮候选观察结论

**优先研究：**
1. Writer：SQLi 文件读取与 Postfix 邮件处理链。
2. MonitorsThree：Cacti 与 Duplicati 两个管理服务的组合。
3. Compiled：Gitea 与 Go 程序/Hook 的真实关系。
4. Snoopy：DNS、SSH、Git Hook 形成的服务链。
5. Vessel：PyInstaller、Node.js、PDF 处理。
6. Pollution：XXE、Redis、Prototype Pollution。
7. Yummy：JWT、后台任务竞态、rsync。
8. Lantern：Blazor/.NET 与自定义服务。
9. Resource：ITDB 与 SSH CA 信任边界。
10. Seventeen：两个 Web 应用与邮件客户端组合。

**限制与排除：**
- CarpeDiem：原题依赖 Docker pivot 的阶段不纳入；只可研究可独立成立的真实应用部分。
- RainyDay：先核实 Docker Secret 的访问模型，不能引入容器逃逸。
- 其他涉及容器逃逸、Docker socket 或多主机 pivot 的机器，不进入当前实现范围。


---

## 19. 第九轮候选扩充：Easy/Medium 服务型机器与可复用开源项目（Round 09）

本轮补足低/中难度单机服务入口，同时收集有源码、Docker Compose 和真实业务功能的开源项目，作为 TryToPwn Composite 的应用素材。开源漏洞练习项目不自动等同于完整 Boot2Root 机器；需区分原题候选、应用素材和架构参考。

### 19.1 HTB Easy / Medium：服务优先与 Web 组合候选

| 机器 | 难度 / OS | 公开攻击链摘要 | 原题复刻价值 | 组合重构价值 | 状态 |
|---|---|---|---:|---:|---|
| [Underpass](https://www.hackthebox.com/machines/underpass) | Easy / Linux | UDP/SNMP 枚举 → daloRADIUS 默认凭据/管理面 → 哈希恢复 → Mosh 服务权限 | 4/5 | 5/5 | writeup_verified |
| [Postman](https://www.hackthebox.com/machines/postman) | Easy / Linux | Redis 未授权访问/文件写入 → SSH Key → Webmin 管理面 CVE-2019-12840 | 4/5 | 5/5 | writeup_verified |
| [Valentine](https://www.hackthebox.com/machines/valentine) | Easy / Linux | Heartbleed 信息泄露 → SSH Key 恢复 → tmux socket 权限 | 4/5 | 3/5 | writeup_verified |
| [Lame](https://www.hackthebox.com/machines/lame) | Easy / Linux | FTP/SMB/SSH 服务枚举 → distcc RCE → SUID nmap | 3/5 | 3/5 | service_reference_only |
| [Paper](https://www.hackthebox.com/machines/paper) | Easy / Linux | HTTP 站点信息泄露 → Rocket.Chat 服务发现 → 内部应用和管理功能 → Linux 权限 | 4/5 | 5/5 | writeup_verified |
| [Pit](https://www.hackthebox.com/machines/pit) | Medium / Linux | SNMP 枚举 → SeedDMS Web 管理应用 → 配置/凭据 → 本机服务提权 | 4/5 | 5/5 | writeup_verified |
| [Pandora](https://www.hackthebox.com/machines/pandora) | Easy / Linux | SNMP 枚举 → Pandora FMS Web 管理平台 → CVE/凭据 → SSH → SUID | 4/5 | 5/5 | writeup_verified |
| [Admirer](https://www.hackthebox.com/machines/admirer) | Easy / Linux | Web 目录/备份泄露 → Adminer/数据库管理 → 凭据 → SSH → sudo | 4/5 | 4/5 | writeup_verified |
| [Doctor](https://www.hackthebox.com/machines/doctor) | Medium / Linux | Flask Web → SSTI → 日志/邮件线索 → 本机服务与权限 | 4/5 | 4/5 | writeup_verified |
| [PC](https://www.hackthebox.com/machines/pc) | Easy / Linux | gRPC 服务枚举 → RPC/API 利用 → SSH/本机服务 | 4/5 | 5/5 | service_reference_only |
| [Ellingson](https://www.hackthebox.com/machines/ellingson) | Hard / Linux | Web 应用/凭据线索 → SSH → 定制 SUID ROP 利用 | 4/5 | 3/5 | writeup_verified |
| [Chainsaw](https://www.hackthebox.com/machines/chainsaw) | Hard / Linux | Solidity 智能合约 → Ganache/区块链状态 → IPFS → SUID | 4/5 | 4/5 | service_reference_only |

> 攻击链摘要来自公开机器 Writeup/整理索引，最终仍需核对原始机器页面和具体版本。Paper、Pit、Pandora、PC 尤其值得研究：它们从信息泄露、SNMP 或 gRPC 等服务发现进入 Web/API，而不是传统 CMS 首页。

### 19.2 GitHub 开源项目：可复用应用素材

这些项目主要用于发现真实业务应用、Docker 配置和多漏洞代码路径。它们不是全部适合直接作为一台 TryToPwn Lab。

| 项目 | 技术栈 / 部署 | 主要内容 | 推荐用途 | 评估 |
|---|---|---|---|---|
| [OWASP crAPI](https://github.com/OWASP/crAPI) | 多服务 Docker Compose | 汽车业务 API、REST、账户/车辆/业务逻辑、邮件流程 | 研究真实业务 API、BOLA 和业务逻辑；抽取为单目标时需重新设计部署边界 | architecture_reference |
| [JavaVulnerableLab](https://github.com/CSPF-Founder/JavaVulnerableLab) | Java/Tomcat + MySQL Docker Compose | Broken Access Control、JWT、SSRF、XXE、SQLi、反序列化、文件上传、OTP 等 | Java Web 应用素材；适合抽取真实页面/功能组成 Challenge，不直接等同 Boot2Root | app_source |
| [WebSploit Labs](https://github.com/The-Art-of-Hacking/websploit) | 大型 Docker 环境，多独立容器 | 500+ 练习、OWASP 应用、自定义 Flask labs、SSRF、XXE、JWT、SSTI、GraphQL 等 | 漏洞实现和学习目标索引；不整体搬入 TryToPwn，不采用 Juice Shop 作为默认方向 | reference_only |
| [SecureStay](https://github.com/RaulAlcauter/web-pentesting-lab) | Flask + SQLite + Docker Compose | 住宿预订业务、多攻击路径、SQLi、凭据、IDOR、恢复流程、文件处理 | 单应用多阶段业务逻辑参考；需审查代码质量、真实漏洞和 CI 可重复性 | app_source |
| [vulnerable-api-lab](https://github.com/vkj-007/vulnerable-api-lab) | Django + Nginx/Gunicorn/Daphne + Docker Compose | REST/GraphQL、BOLA、Mass Assignment、SQLi/NoSQLi、Pickle、SSTI、SSRF、Path Traversal、WebSocket | API 应用素材；其 SSRF-to-cloud-metadata 场景需核实是否为模拟服务，不照搬伪云接口 | app_source |
| [VulnWeb](https://github.com/tnsk/vulnweb) | PHP 8.4 + MariaDB 11.8 + Docker Compose | 23 个 OWASP Top 10:2025 练习，每个有不同难度层级 | PHP/MariaDB 组件和测试用例参考；仓库提交历史较短，先做代码审查 | app_source |
| [VulnerableSpring](https://github.com/CSPF-Founder/VulnerableSpring) | Spring 应用 | JavaVulnerableLab 配套 Spring 漏洞应用 | Java 生态应用素材；检查能否独立运行与版本锁定 | app_source |

**选择原则：**
- 优先从项目中抽取真实业务功能和漏洞机制，再构建一个有统一业务关系的单机 Lab。
- 不把多容器练习平台直接当成单目标靶机；若拆分后仍需要多个独立目标，就不纳入当前单机实现。
- 不照搬 fake cloud metadata、mock API、模拟服务或只有演示性质的漏洞接口。
- 必须审查 Dockerfile、Compose、初始化脚本、依赖版本、Flag/数据生成、健康检查和许可。
- 项目有源码不代表漏洞真实或高质量；需要独立验证其实际执行路径。

### 19.3 本轮最值得深入研究

1. **Paper**：Rocket.Chat 业务应用的发现路径，适合多应用/服务组合。
2. **Pit**：SNMP 先发现信息，再进入 SeedDMS，服务与 Web 自然关联。
3. **Pandora**：SNMP 与 Pandora FMS 监控平台，适合运维管理面题目。
4. **Postman**：Redis 文件写入与 Webmin 管理面，轻量服务链。
5. **PC**：gRPC 非传统 API 入口，可作为服务优先的中级题。
6. **JavaVulnerableLab**：Java/Tomcat 应用素材，可按真实业务功能组合多 Challenge。
7. **crAPI**：业务逻辑与 API 安全参考，但需要避免直接引入多目标微服务拓扑。
8. **SecureStay**：单应用多阶段业务攻击链，值得先做代码审查。

### 19.4 与现有 main 的去重状态

根据 docs/EXISTING_WEB_LAB_INVENTORY.md 的 main 快照：
- **Usage** 和 **Intense** 已是完成 Lab，不应再作为新建候选；只保留原题/技能参考。
- **OpenAdmin、Nibbles、Bashed** 等已完成 Lab 同理。
- Environment 继续沿用已有分支；Browsed 明确排除。
- Paper、Pit、Pandora、Postman、Valentine、Underpass 等当前清单未列为已完成 Lab，进入候选研究；正式排期前仍需核对结构化 catalog。



---

## 20. 第十轮候选扩充：HTB 新型多应用链与可审查源码素材（Round 10）

本轮重点是两类来源：
1. 新近公开的 HTB 高难度单机攻击链，尤其是由状态页、文档、Webhook、工作流和备份服务串联起来的多应用环境。
2. GitHub 上提供 Docker Compose、源码和明确 ground truth 的真实漏洞应用项目。

### 20.1 HTB：新增高密度单机候选

| 机器 | 难度 / OS | 公开攻击链摘要 | 原题复刻价值 | 组合重构价值 | 状态 |
|---|---|---|---:|---:|---|
| [WhiteRabbit](https://www.hackthebox.com/machines/whiterabbit) | Insane / Linux | Uptime Kuma 状态页泄露内部子域名 → Wiki.js 暴露 GoPhish webhook workflow JSON → HMAC webhook SQLi → restic 备份凭据 → 7z/SSH Key → SSH → 自定义 PRNG 时间种子恢复 root 密码 | 5/5 | 5/5 | writeup_verified |

**WhiteRabbit 特别值得研究：**
- 玩家从一个看似普通的状态页开始，不会被题面告知 Wiki.js、GoPhish 或 n8n 工作流存在。
- 状态页泄露内部子域名，Wiki 文档再暴露工作流结构，工作流 HMAC 校验和 SQL 拼接共同形成注入。
- SQLi 的结果是发现备份服务和加密档案，而不是简单读取一个 Flag。
- 后半段涉及 SSH Key、备份工具和自定义 PRNG，适合高级/专家级综合训练。

公开 Writeup：[WhiteRabbit — HTB Insane Linux](https://asbawy.com/writeups/htb-whiterabbit)。该文章于 2026-08 发布，记录了上述攻击链。原始机器版本、各服务版本、单机部署关系仍需独立核实。

### 20.2 GitHub：有源码、Compose 和 ground truth 的候选素材

| 项目 | 仓库 | 可用内容 | 推荐用途 | 状态 |
|---|---|---|---|---|
| **vuln-lab** | [cepxeo/vuln-lab](https://github.com/cepxeo/vuln-lab) | Docker Compose 多个 Lab；ClaimDesk（Spring Boot）、LarderList、Metabase、Nginx、Redis、Kestrel Courier（PHP）、Stagehand（React/Express）；有 ground_truth/ 和版本化 Lab 文档 | 优先研究 ClaimDesk/Kestrel/Stagehand 单个应用的源码和漏洞真实路径；不能把整套多 Lab/多目标环境直接当作一个 Lab | app_source |
| **JavaVulnerableLab** | [CSPF-Founder/JavaVulnerableLab](https://github.com/CSPF-Founder/JavaVulnerableLab) | Java/Tomcat、MySQL Compose；OWASP Top 10:2025 分类；访问控制、SQLi、XXE、反序列化、上传、OTP 等 | Java 单应用多 Challenge 素材；审查后抽取真实业务功能 | app_source |
| **SecureStay** | [RaulAlcauter/web-pentesting-lab](https://github.com/RaulAlcauter/web-pentesting-lab) | Flask/SQLite Compose；住宿搜索、预订、消息、账户恢复、管理功能；README 声称多条漏洞链 | 单体业务应用多阶段场景；必须逐条审查源码，不把 README 声明视为验证证据 | app_source |
| **OWASP crAPI** | [OWASP/crAPI](https://github.com/OWASP/crAPI) | 汽车业务 API、Docker Compose、真实用户流程、REST API 安全挑战 | BOLA、身份认证、业务逻辑和对象关系设计参考；原始多服务拓扑需单机化重构 | architecture_reference |
| **vulnerable-api-lab** | [vkj-007/vulnerable-api-lab](https://github.com/vkj-007/vulnerable-api-lab) | Django、Nginx、Gunicorn、Daphne/Channels、REST、GraphQL、WebSocket | API 与多协议应用素材；审查 cloud metadata SSRF 是否为模拟服务 | app_source |
| **OWASP AttackForge** | [hackThacker/OWASP-AttackForge](https://github.com/hackThacker/OWASP-AttackForge) | 多个常见 Web/API 应用经 Nginx 统一入口；Compose 自动初始化和健康检查 | 研究多应用入口、反向代理、初始化和隔离方式；项目较新且包含大量容器，不直接作为单 Lab | reference_only |
| **VulnLabV2 / LabVulnerabilities** | [AnonShield/LabVulnerabilities](https://github.com/AnonShield/LabVulnerabilities) | 158 个容器化服务、CVE/数据库/DevOps 类别、选择性启动 | 作为服务和 CVE 发现目录，不直接搬入平台；逐项筛选真实上游服务 | reference_only |
| **WebSploit Labs** | [The-Art-of-Hacking/websploit](https://github.com/The-Art-of-Hacking/websploit) | 多个 Docker 化 Web/CTF/自定义 Flask 实验 | 漏洞实现与训练内容参考；不整体部署，不默认采用 Juice Shop | reference_only |

**vuln-lab 是本轮最值得做源码审查的项目。** 它明确提供：
- 每个 Lab 的 Docker 部署方式；
- 部分应用的精确上游版本（例如 GeoServer 2.23.1、Metabase 0.46.6）；
- ClaimDesk、Kestrel、Stagehand 等自定义应用源码；
- ground_truth/ 中的漏洞真值；
- 一些高级场景把输入藏在 Cookie、路径段、嵌套 JSON、Base64、WebSocket 或 GraphQL 字段中。

但它整体是多 Lab/多服务的扫描器基准，不是一个单机靶机。只把其中某个真实应用作为素材研究，不将多个独立目标拼成一台目标主机。

### 20.3 本轮推荐顺序

1. **WhiteRabbit**：高难度、多业务应用、状态页/文档/工作流/备份的完整发现链。
2. **vuln-lab ClaimDesk**：Spring Boot 业务应用、ground truth、真实服务端漏洞。
3. **vuln-lab Kestrel Courier**：PHP 8.3 高级应用，适合研究盲测和多步骤漏洞。
4. **JavaVulnerableLab**：Java/Tomcat 单应用多 Challenge。
5. **SecureStay**：单体预订业务、多条攻击路径；先源码审查。
6. **vulnerable-api-lab**：REST/GraphQL/WebSocket 多协议 API。
7. **crAPI**：业务逻辑与 API 安全参考，单机化后再决定。
8. **AttackForge / LabVulnerabilities**：只作为应用和服务发现目录。

### 20.4 本轮质量说明

- WhiteRabbit 的攻击链来自一篇近期公开 Writeup，状态标记为 writeup_verified，不是原始镜像独立复现。
- vuln-lab README 提供了 Compose、ground truth 和版本信息，但仍需读取 Dockerfile、应用源码和测试代码，才能升级为 source_verified。
- GitHub 项目的漏洞列表仅作为检索线索；只有实际源码路径和可重复请求验证后才可确认。
- 多容器平台不等于单机目标。抽取素材时必须明确单一目标服务边界，不考虑多台目标主机。


---

## 21. 第十一轮：开源应用源码审查与复用边界（Round 11）

本轮对上一轮发现的 GitHub 应用素材做源码、Ground Truth、Dockerfile 和依赖核查。目标是区分真实上游漏洞组件、自定义应用中真实实现的脆弱代码、扫描器基准/诱饵，避免把 README 的漏洞清单直接当成可复刻的真实攻击链。

### 21.1 cepexeo/vuln-lab：源码审查结果

来源：[cepxeo/vuln-lab](https://github.com/cepxeo/vuln-lab)

该项目 README 明确说明它是面向 DAST/AI Pentest/网络扫描器的 benchmark，包含多个 Lab profile、Ground Truth、负例和可选 AI prompt injection bait。它是很好的源码研究来源，但不是一台完整单机靶机。

| 组件 | 已核对的源码/配置事实 | 可复用价值 | 限制与判断 |
|---|---|---|---|
| ClaimDesk | Spring Boot 2.7.18、Java 17、H2、Thymeleaf、Actuator；Ground Truth 将 SQLi、IDOR、XSS、Traversal、SSTI、反序列化、Actuator/H2 暴露映射到真实路径 | 自定义保险理赔业务应用，适合多 Challenge；ClaimController 中可见无 owner check 的 claim 查询、拼接 SQL、未 canonicalize 的文件路径 | 这些是项目自定义代码中故意植入的漏洞，不应误称为 Spring Boot 本身的 CVE |
| GeoServer | Dockerfile 固定上游 GeoServer 2.23.1 镜像 digest；README/ground truth 指向 CVE-2024-36401 | 真实上游受影响组件，可作为单独服务或与 ClaimDesk 组成同机多服务环境 | 原始 Lab A 的 ClaimDesk 与 GeoServer 是两个 Compose 服务；若 TryToPwn 只发布一个目标容器，需要重新做单容器构建/进程管理，不能把两个目标端口误认为已在一个镜像内 |
| Kestrel Courier | PHP 8.3 + Apache + SQLite，Dockerfile 单容器；Ground Truth 定义 14 个漏洞、4 个 decoy；源码包含 Cookie、path segment、JSON、XML、上传、mail outbox 等输入 | 轻量单应用、多 Challenge 素材；D7 SSRF、D8 XXE、D11 PHP loose comparison、D12 .phtml 上传、D13 IDOR、D14 unsigned role cookie 等路径有明确代码 | 这是自定义 benchmark 应用，漏洞由作者在应用代码中有意编写；不是每项都对应一个受影响上游产品/CVE。Ground Truth 还包含对 AI Agent 的提示注入 bait，默认需确认是否启用；不应把 bait 当作靶机漏洞 |
| Stagehand | React 18/Vite + Node 22/Express 单容器；Express 4.22.3、GraphQL 16.15.0、Nunjucks、Mingo、ws；Ground Truth 定义 14 个漏洞、4 个 decoy | 单容器现代 Web/API 素材；GraphQL 无授权成员查询、WebSocket 无会话订单流、NoSQL operator injection、SSRF、path traversal、blind command injection 等有对应实现 | 同样属于自定义 benchmark 应用。React 前端与 Express 后端在同一目标服务中，适合抽取多个关联 Challenge；需要审查每个漏洞的稳定性、权限前置条件和浏览器/时序依赖 |

#### 已直接核对的代码证据

- ClaimDesk ClaimController：/claim/{id} 仅检查是否登录，没有检查 claim owner；/claims/search 将 q 直接拼入 SQL；/document 将用户文件名直接拼入 document root 路径。
- ClaimDesk ToolsController：/tools/preview 使用 Thymeleaf StringTemplateResolver 处理用户提供的模板；/recent 将 Base64 Cookie 解码后直接交给 ObjectInputStream。
- ClaimDesk Ground Truth：GeoServer 2.23.1 对应 CVE-2024-36401；同时明确区分 /register 的参数化 SQL 为负例。
- Kestrel api.php：D7 SSRF 仅按 host 字符串前缀阻断内网地址；D8 XML 解析使用 LIBXML_NOENT，并只过滤 file:// 字符串；D11 使用 PHP loose comparison 比较 reset token。
- Stagehand gql.js：GraphQL introspection 被关闭，但 members resolver 没有 session/role check，并返回可用 magic sign-in link；Ground Truth 同时定义多项负例，避免把所有类似输入误报为漏洞。

#### 复用结论

1. **Kestrel Courier：P1 源码素材。** 单容器、单应用、多个输入位置和业务功能，最接近当前 Docker Lab 的实现边界。建议选取 3–5 个存在业务联系的 Challenge，而不是机械复制 14 个漏洞。
2. **Stagehand：P1 源码素材。** React/Express 单容器，适合现代 Web/API 综合题；建议选择 GraphQL、WebSocket、NoSQL、SSRF 等相互关联的部分，保留浏览器/时序依赖的真实条件。
3. **ClaimDesk：P2 源码素材。** 自定义 Spring Boot 业务应用本身值得研究；GeoServer 是真实上游 CVE 组件，但原始 Compose 将其作为独立服务。只有完成单目标容器化方案后，才考虑把它们组成同一 Lab。
4. **GeoServer CVE-2024-36401：独立组件候选。** 不依赖 ClaimDesk 也可设计为地理数据服务管理面/OGC 请求场景，但需核实受影响版本、真实 OGC 请求和初始化数据。

### 21.2 其他开源素材：当前证据等级

| 项目 | 本轮结论 | 下一步 |
|---|---|---|
| [JavaVulnerableLab](https://github.com/CSPF-Founder/JavaVulnerableLab) | README 明确提供 Java/Tomcat + MySQL Compose 和多类 OWASP 页面；当前已确认项目支持安装式初始化和演示账户，但尚未逐项核对每个漏洞 handler | 逐个审查控制器、数据流、依赖版本、安装步骤和初始化自动化 |
| [OWASP crAPI](https://github.com/OWASP/crAPI) | 官方项目，真实汽车业务模型和 API 用户流程；原始部署是多微服务 | 仅研究业务流程/源码；若要纳入单 Lab，需设计一个单目标版本，不能把原始多服务目标直接合并 |
| [SecureStay](https://github.com/RaulAlcauter/web-pentesting-lab) | Flask/SQLite 单体业务应用方向有价值；当前未完成源码验证 | 不升级为已验证候选；先审查 SQLi、IDOR、恢复流程是否真实存在于当前代码 |
| [vulnerable-api-lab](https://github.com/vkj-007/vulnerable-api-lab) | Django REST/GraphQL/WebSocket 素材方向有价值；当前未完成 handler 和 cloud metadata mock 审查 | 先审查实际 resolver/view、数据库关系、SSRF 目标和模拟服务 |
| [OWASP AttackForge](https://github.com/hackThacker/OWASP-AttackForge) | 多应用统一反向代理和 Compose 初始化参考；不是单机单容器靶机 | 只借鉴代理、初始化、健康检查和应用隔离设计 |
| [VulnLabV2](https://github.com/AnonShield/LabVulnerabilities) | 大型服务/CVE 目录；不是一个完整单机 Lab | 作为服务候选发现入口，不整体部署 |

### 21.3 本轮推荐顺序

1. **Kestrel Courier**：最适合先做单应用源码审查和 Challenge 重组。
2. **Stagehand**：最适合做现代 React/Express 多协议综合题。
3. **GeoServer 2.23.1 / CVE-2024-36401**：真实上游漏洞组件，可研究为独立服务型 Lab。
4. **ClaimDesk**：值得保留，但先解决自定义业务应用与独立 GeoServer 服务如何形成单目标的问题。
5. **JavaVulnerableLab**：下一轮继续逐页源码审查。
6. **crAPI / SecureStay / vulnerable-api-lab**：先审查业务模型和真实漏洞代码，不因 README 声称漏洞多就直接纳入正式制作。

### 21.4 质量标签规则补充

- upstream_vulnerable_component：漏洞来自真实上游产品/版本/CVE。
- intentionally_vulnerable_custom_app：漏洞由靶场作者在自定义业务应用代码中有意实现，但仍是真实服务端代码路径。
- benchmark_fixture：主要为扫描器/检测器基准设计，包含 ground truth、decoys 或评分规则。
- reference_only：只适合架构/技术参考，不作为直接靶机素材。

同一项目可以同时有多个标签。例如 vuln-lab 是 benchmark_fixture；其 Kestrel/Stagehand 是 intentionally_vulnerable_custom_app；GeoServer 是 upstream_vulnerable_component。

---

## 22. 第十二轮：JavaVulnerableLab 与 SecureStay 源码审查（Round 12）

本轮继续审查 JavaVulnerableLab 与 SecureStay 的 README、Dockerfile、Compose、依赖和关键处理代码。两者都能提供学习素材，但质量和复用成本不同。

### 22.1 JavaVulnerableLab：覆盖广，但不建议原样制作

来源：[CSPF-Founder/JavaVulnerableLab](https://github.com/CSPF-Founder/JavaVulnerableLab)

**已核实技术栈与部署：**
- Java 8 构建阶段，Maven WAR。
- 运行时为 Tomcat 7.0.82。
- MySQL 5.7 独立 Compose 服务。
- MySQL Connector/J 5.1.26、Hibernate 4.0.1.Final。
- Log4j 2.12.1、Commons Collections 3.1、Commons FileUpload 1.3.3 等旧依赖。
- Docker Compose 将 9080:8080 绑定所有接口；README 明确提醒应在不可信网络环境改为 loopback。
- 安装需要手动访问 /JavaVulnerableLab/install.jsp 并提交安装表单；MySQL 数据默认持久化在宿主目录。

**已核对的真实代码路径：**
- LoginValidator.java 使用字符串拼接构造 SQL 查询。
- XPathQuery.java 将用户名和密码拼入 XPath 表达式。
- xxe.java 使用默认 DocumentBuilderFactory 解析用户 XML，没有显式禁用外部实体。
- AvatarUpload.java 接受客户端文件名并写入 Webroot /uploads，未限制扩展名/内容类型。
- URLPreview.jsp 使用 URL/URLConnection 由服务端请求用户给定 URL。
- preferences.jsp 对用户可控数据使用原生 ObjectInputStream 反序列化；Commons Collections 3.1 位于 classpath。
- JwtUtil.decodePayload() 只解析 JWT payload，不校验签名；真正的授权缺陷需结合调用它的页面/控制器确认。
- Transfer.java 先给收款方加余额，再扣付款方余额，失败时没有事务回滚，产生真实业务逻辑错误。

**教学价值：**
- OWASP 覆盖面广：SQLi、XPath、XXE、SSRF、上传、JWT、CSRF、反序列化、Log4Shell、OTP、业务逻辑和日志注入。
- Transfer 的余额不一致是业务流程/异常处理缺陷，不只是 payload 练习。
- 可作为 Java/Tomcat 技术栈和多 Challenge 设计素材。

**主要问题：**
- Tomcat 7.0.82、Java 8、MySQL 5.7 和多项依赖都非常旧；必须精确固定镜像和架构，不能直接使用浮动标签。
- 原始 Compose 是两个服务/容器；当前项目希望一个 Lab 对应一个目标实例，需重新定义目标边界。
- 安装依赖人工操作，不适合直接纳入现有 CI 镜像制作流程；需要自动化数据库初始化和数据种子。
- 端口默认绑定所有接口，不能照搬。
- 默认账户/明文密码和多个 RCE 功能意味着隔离要求高；需要以非 root 用户运行 Tomcat、限制文件系统写权限，并确认利用链不依赖宿主机权限。
- README 指出 OVA/JAR/WAR 等旧分发包不包含当前新版挑战，应以当前源码 Docker 构建为准。
- GPL-2.0：若修改并分发派生作品，必须履行 GPL 对应源码、版权和许可义务。

**结论：** 分类 intentionally_vulnerable_custom_app；原题复刻价值 4/5；组合重构价值 5/5；当前状态 source_verified（关键路径抽查），Docker feasibility 为 high risk。建议不原样制作，抽取 2–4 个真实业务/Java 技术场景重新实现或重构，优先考虑 XPath/XXE/SSRF/业务转账逻辑；Log4Shell 单独作为真实上游依赖漏洞场景。

### 22.2 SecureStay：单体业务链有价值，但源码质量需要重构

来源：[RaulAlcauter/web-pentesting-lab](https://github.com/RaulAlcauter/web-pentesting-lab)

**已核实技术栈与部署：**
- Python 3.12 slim + Flask + SQLite。
- Dockerfile 单容器，Compose 暴露 8080。
- requirements.txt 只声明 Flask，没有固定版本。
- 应用启动时直接调用 init_db() 创建数据库和测试数据。
- 数据库包含 Alice、Bob、Admin 等固定用户和静态 reset token。
- Compose 中提供固定 ADMIN_PASSWORD；应用还有固定 SUPPORT_CODE 和固定 Flask session secret。

**已核实的代码问题/教学线索：**
- database.py 的 property search 将 location 直接拼接进 SQL。
- /profile/<user_id> 仅要求登录，没有检查请求用户是否拥有目标 profile，构成 IDOR。
- /download 将用户提供的 filename 与 files 目录拼接后交给 send_file，没有明确的 canonical path containment check。
- /admin/support 只比较静态 SUPPORT_CODE，成功后返回 admin reset token。
- 密码恢复流程对 reset token 直接查找用户；管理员密码通过进程内全局变量修改。
- 应用使用固定 session secret，用户密码以明文保存在 SQLite。
- 应用接受 X-Lab-Source-IP 请求头作为日志 IP；若没有可信反向代理清洗该头，会产生日志来源伪造。

**教学价值：**
- 住宿预订业务模型简单直观，能承载 SQLi、IDOR、文件路径处理、账户恢复和管理功能。
- 两条公开攻击路径都以真实应用功能收敛到管理员身份，适合设计一个多阶段业务 Challenge。
- 单体 Flask + SQLite 资源轻，容易适配单容器。

**主要问题：**
- Flask 依赖未 pin，构建结果可能随时间变化。
- 固定密钥、固定支持码、静态重置 token 和明文密码过于直接，部分路径更像预设解题线索，不一定形成高质量侦察体验。
- /admin/support 直接泄露管理员 reset token 的设计需要确认是否存在其他必要发现步骤；否则会让整条链退化为找静态码。
- README 声称的多条攻击链仍需完整黑盒验证；目前源码抽查不等于每个环节均验证通过。
- 自定义 X-Lab-Source-IP 头不是可靠的来源 IP 设计，若被当作真实代理行为会误导学员。
- 当前没有平台 CI 固定 Flag 同步流程说明。

**结论：** 分类 intentionally_vulnerable_custom_app；原题复刻价值 3/5；组合重构价值 4/5；当前状态 source_verified（关键代码路径抽查），Docker feasibility 为 low risk。建议作为轻量业务应用素材，不原样复刻。先把 SQLi、IDOR、文件下载、恢复流程拆开审查，去掉过于直给的固定秘密，再按真实业务关系设计自然发现链。

### 22.3 本轮素材排序

| 素材 | 原题复刻价值 | 组合重构价值 | Docker 风险 | 当前建议 |
|---|---:|---:|---|---|
| JavaVulnerableLab | 4/5 | 5/5 | 高 | 抽取 Java 场景，不原样部署 |
| SecureStay | 3/5 | 4/5 | 低 | 轻量业务素材，需重构固定秘密/恢复链 |
| Kestrel Courier | 4/5 | 5/5 | 低–中 | 优先正式 Lab Design |
| Stagehand | 4/5 | 5/5 | 低–中 | 优先正式 Lab Design |

本轮没有将任何项目直接批准制作；源码审查结论不等于攻击链的独立黑盒验证。
---

## 23. 研究范围调整：停止主动搜集通用开源漏洞应用（用户决策）

从本轮起，候选研究的主要目标恢复为**寻找优秀的完整靶机/Boot2Root 原题**，而不是搜集通用开源漏洞应用供用户自行配置。

### 后续不再主动开展
- 不再系统搜索 JavaVulnerableLab、SecureStay、crAPI、vuln-lab、WebSploit 等通用漏洞练习应用。
- 不再把用户可以自行部署的漏洞演示应用、扫描器 benchmark、多应用练习平台作为主要候选来源。
- 不再投入多轮时间审查通用开源应用的漏洞清单、Ground Truth 或可配置菜单，除非用户明确要求。

### 后续重点
- HTB、OffSec Proving Grounds、TryHackMe、VulnHub 等有完整攻击体验的单机靶机。
- 社区公认优秀、拥有可信 Writeup、技术栈和攻击路径可追溯的 Linux Boot2Root。
- 非 Web-first 但包含真实 Web/API/管理面的服务型机器；Web 可以是初始入口、中间发现的服务或其中一个攻击面。
- 可以从多台原题抽取真实组件和攻击机制，重新设计为一台有自然业务/配置/凭据关系的单机综合靶机。
- 多 Flag、多 Challenge 的单机设计，包括 HTB Fortress 的公开设计理念。

### 已有开源项目记录的处理
- Round 09–12 对 JavaVulnerableLab、SecureStay、crAPI、vuln-lab 等的研究记录保留为历史资料，不再扩展。
- Kestrel、Stagehand、ClaimDesk 等不自动进入制作队列；除非用户之后明确要求使用某个项目，否则不继续源码审计。
- 正式候选库的主要排序和研究时间应投入完整原题，而非通用应用菜单。

本调整不影响真实上游产品漏洞作为某台原题攻击链组件被研究；区别在于不再主动寻找可供用户自行部署的通用漏洞应用。
---

## 24. 第十三轮候选扩充：PG Linux 单机原题补充（Round 13）

本轮继续从 TheNorthernLights/ProvingGrounds-Walkthroughs 的 115 台索引中检查尚未逐台研究的 Linux 机器。重点保留具有完整单机攻击体验、真实 Web/API/管理界面，或能与 Web 形成自然关联的原题。

### 24.1 新增 PG Linux 候选

| 机器 | PG 难度 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Assertion101](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Assertion101) | Easy | PHP 页面参数 LFI → assert 风格代码执行/文件读取 → Shell 路径 | 轻量 PHP 应用，适合研究 LFI 到代码执行的真实过滤/解释器边界 | 候选；攻击链需复核原始版本 |
| [BBSCute](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/BBSCute) | Easy | CuteNews 应用 → 未认证 RCE → hping3 SUID | 真实 PHP 新闻系统和本机网络工具权限 | 候选；较直接，适合初级 |
| [BrokenGallery](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/BrokenGallery) | Easy | Gallery/README 文件线索 → 解码图像 → SSH 凭据 → sudo timedatectl | Web 静态文件/线索发现与系统权限配置组合 | 低优先级；原攻略依赖 SSH 口令破解 |
| [Deception](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Deception) | Easy | WordPress → 多页面 HTML/API Token 片段 → 组合隐藏路径/凭据 → SSH → SUID Python | 多页面信息关联，隐藏线索而非直接暴露入口 | 候选；需评估是否过度依赖口令猜测 |
| [Dibble](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Dibble) | Intermediate | 第二个 Node.js Web 应用 → Base64 Cookie role 篡改 → 服务端 JavaScript 注入 → SUID cp | 多端口 Web 应用发现、认证状态和服务端 JS 执行 | 高价值候选；需核实 cookie 签名/应用实现 |
| [EvilCorp-One](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/EvilCorp-One) | Easy | 隐藏 PHP 路径 → LFI 读取 SSH 私钥 → SSH → 可写 /etc/passwd | LFI 的实际价值是发现 SSH Key，后续是系统文件权限问题 | 中等；原题含私钥口令破解 |
| [GlasgowSmile](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/GlasgowSmile) | Hard | Joomla → 管理端模板编辑 RCE → MySQL 多用户凭据 → 多层编码/用户切换 → Root Cron 文件 | 长链 CMS、数据库、用户横向切换和计划任务；适合高难度综合题 | 高价值但较重，原攻略含口令破解步骤 |
| [Nappa](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Nappa) | Intermediate | 第二个论坛 Web 应用 → 注册页源码泄露凭据 → DOM 隐藏输入恢复命令功能 → 命令执行 → Base32 SSH Key | 多 Web 应用、源码检查、DOM 调试和隐藏管理功能 | 高价值候选；攻击链具有发现过程 |
| [NoName](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/NoName) | Intermediate | 隐藏管理页面 → Ping 工具 → 命令注入过滤绕过 → SUID find | 运维功能/API 风格输入和命令注入过滤分析 | 候选；适合中级 |
| [SoSimple](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/SoSimple) | Hard | WordPress 插件文件读取 → SSH Key → 两阶段 sudo 用户切换 → Root 脚本 | 文件读取、凭据发现、跨用户权限和 sudo 配置形成完整链 | 高价值；原攻略含密码破解，设计时可审查是否保留 |
| [SunsetMidnight](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/SunsetMidnight) | Intermediate | WordPress + 暴露 MySQL → 数据库密码哈希覆盖 → Theme Editor RCE → 凭据复用 → PATH Hijacking | Web 与数据库管理、系统账户和 PATH 提权自然关联 | 中高价值；原题含 MySQL 暴力破解，不作为优先复刻 |

> 攻击链摘要来自 PG Walkthroughs 对应 README，不代表已独立复现原始镜像。正式 Lab Design 前仍需核对原题镜像、组件版本、利用前置条件和 Docker 行为。

### 24.2 明确不纳入当前 Linux Docker 优先队列

- Access、Algernon、Craft、Heist、Hutch、Internal、Jacko、Resourced、Shenzi、Slort 等为 Windows/AD 目标；保留为未来 Windows 架构参考，不纳入当前 Linux Docker 候选。
- Peppo、Pwned1 等包含 Docker 组挂载宿主机文件系统提权；这属于容器/宿主机边界风险，不符合当前不做容器逃逸/宿主机逃逸的约束。
- Gaara、BlackGate、ClamAV 等没有有价值 Web/API/管理面，保留为纯服务型参考，不强行归入 Web 候选。
- BrokenGallery、EvilCorp-One、Funbox 等把 SSH/服务口令暴力破解作为核心环节的机器，不优先推荐；只有其余攻击路径有独立价值时才保留参考。

### 24.3 本轮优先候选

1. **Nappa**：第二个 Web 应用、DOM 隐藏功能、源码线索和命令执行，发现体验好。
2. **Dibble**：多端口 Node.js 应用、Cookie 权限边界、服务端 JavaScript 注入。
3. **GlasgowSmile**：Hard 难度长链 CMS、数据库、用户切换和 Cron，适合研究多阶段单机综合设计。
4. **SoSimple**：文件读取、SSH Key、两级 sudo 用户切换，攻击链完整。
5. **Deception**：多页面线索和 Token 片段拼接，适合信息收集/逻辑发现。
6. **Assertion101**：轻量 PHP LFI/代码执行，适合入门 LFI 训练。
7. **NoName**：Ping 运维功能与命令注入过滤绕过。
8. **SunsetMidnight**：WordPress、MySQL 和 PATH Hijacking，但暴力破解环节降低优先级。

本轮仍只增加完整原题候选，不收集通用开源漏洞应用，不启动靶机制作。
---

## 25. 第十四轮候选扩充：PG 单机 Web/API 与多服务原题（Round 14）

本轮继续核对 PG Walkthroughs 中尚未纳入候选库的 Linux 目标。重点关注 API 文件操作、SMB/邮件与 Web 凭据关联、Node.js 业务应用、CMS/数据库链以及 LFI/上传的组合。仅记录具有可学习攻击路径的完整原题。

### 25.1 新增候选

| 机器 | PG 难度 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Amaterasu](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Amaterasu) | Intermediate | 自定义 REST API 信息枚举 → 文件上传路径穿越 → 写入 SSH authorized_keys → SSH → Cron 脚本劫持 | API 文件处理、任意文件写入和后台任务之间形成自然链条 | P1；很适合单机 Docker 重建 |
| [Photographer](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Photographer) | Intermediate | SMB 共享泄露邮件/备份 → 邮件泄露 Koken CMS 凭据 → Burp 修改上传文件名 → PHP Shell → SUID PHP | SMB、邮件、CMS 和文件上传跨服务关联，入口发现体验较好 | P1；高组合价值 |
| [ProStore](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/ProStore) | Intermediate | Node.js 电商注册/购物车/结账 → CAPTCHA 字段服务端 JavaScript 注入 → 自定义 SUID 日志程序参数注入 | 真实业务流程中的服务端 JS 执行，Web 与自定义本机程序结合 | P1；需审查自定义 SUID 二进制源码 |
| [PwnLab](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/PwnLab) | Hard | PHP Filter LFI → 配置/数据库凭据 → 多用户凭据 → 上传绕过 → Filter Chain LFI-to-RCE → 自定义 SUID 程序/PATH | LFI、PHP Filter、数据库、上传与自定义二进制形成完整高级链 | P1；高价值但复现和维护成本较高 |
| [Quackerjack](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Quackerjack) | Intermediate | rConfig 管理应用 → 密码重置漏洞 → 文件上传 Content-Type 绕过 → Shell → SUID find | 网络设备配置管理平台、账户恢复与上传处理 | P2；需要固定 rConfig 真实版本 |
| [My-CMSMS](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/My-CMSMS) | Intermediate | CMS Made Simple + MySQL → 数据库修改管理员凭据 → User Defined Tags RCE → 编码凭据 → sudo Python | CMS、数据库和系统账户之间的关系清楚 | P2；原攻略依赖弱 MySQL 凭据，需评估 |
| [Apex](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Apex) | Intermediate | 文件管理器任意文件读取 → SMB 中 OpenEMR 配置 → MySQL → OpenEMR 管理面 RCE → 密码复用 | 文件管理器、SMB、医疗记录 Web 应用和数据库组成多服务链 | P2；破解/口令复用成分较重，资源和依赖较大 |
| [HAWordy](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/HAWordy) | Easy | WordPress + Reflex Gallery 插件上传 RCE → SUID wget/cp 文件读取 | CMS 插件漏洞与系统文件读取 | P3；路径直接，组合增量一般 |

> 以上摘要来自对应 PG Walkthroughs README。尚未独立复现原始镜像；版本、漏洞前置条件和 Docker 可行性仍需正式设计前核实。

### 25.2 低优先级或不纳入主候选

- BTRSys2.1、JISCTF、Exfiltrated、ZenPhoto：主要是默认凭据/简单上传或公开 CMS RCE，再接旧内核漏洞；可以保留入门参考，但当前组合增量有限。
- Banzai、Born2Root、Funbox、Potato、Covfefe、SunsetDecoy、SunsetNoontide、Vegeta1：公开攻略中口令暴力破解、弱密码或直接修改系统关键文件占比较高，不作为当前优先候选。
- OnSystemShellDredd：主要为匿名 FTP 获取 SSH Key + SUID mawk 文件读取，服务链有参考价值，但 Web 关联较弱。
- Inclusiveness：当前 README 只覆盖初始匿名 FTP 枚举，攻击链证据不足，暂不升级为正式候选。
- Flimsy：此前轮次已收录 APISIX + APT hook，不重复计数。
- Windows 目标（Billyboss、Helpdesk 等）继续保留未来参考，不进入当前 Linux Docker 队列。

### 25.3 本轮优先研究顺序

1. **Photographer**：SMB → 邮件 → Koken，跨服务发现关系清楚。
2. **Amaterasu**：REST API 文件上传路径穿越 → SSH Key → Cron，适合真实 API 安全与 Linux 组合。
3. **ProStore**：Node.js 业务逻辑流程 → 服务端 JS 注入 → 自定义 SUID 程序。
4. **PwnLab**：经典高级 PHP Filter LFI-to-RCE，攻击链技术密度高。
5. **Quackerjack**：rConfig 管理应用与上传校验绕过。
6. **My-CMSMS**：CMS/数据库/用户凭据链。

### 25.4 与现有 Lab 去重

本轮新增候选与 main 的 EXISTING_WEB_LAB_INVENTORY.md 名称核对，未发现上述优先候选已作为现有完成 Lab 记录。正式排期前仍需再检查结构化 Lab catalog 和 Challenge 映射，避免只按名称漏掉别名或复刻来源重复。
---

## 26. 第十五轮候选扩充：HTB 2026 Linux 多服务原题（Round 15）

本轮从 HTB 2026 Season 10 机器中筛选 Linux 单机目标，重点关注多 VHost、真实上游 CVE、内部监听服务和管理平台。候选来自逐台公开 Writeup，不把机器索引中的技术标签当作独立复现证明。

### 26.1 新增候选

| 机器 | 难度 / OS | 公开攻击路径摘要 | 原题复刻价值 | 组合重构价值 | 状态 |
|---|---|---|---:|---:|---|
| [VariaType](https://www.hackthebox.com/machines/variatype) | Medium / Linux | Git VHost 历史泄露凭据 → fontTools CVE-2025-66034 任意文件写入 → FontForge CVE-2024-25082 命令注入 → setuptools CVE-2025-47273 路径穿越写入 Root SSH Key | 5/5 | 5/5 | writeup_verified |
| [Interpreter](https://www.hackthebox.com/machines/interpreter) | Medium / Linux | Mirth Connect CVE-2023-43208 XStream 反序列化 RCE → 安装配置泄露 MySQL 凭据 → 数据库哈希/SSH → localhost-only Python Channel 服务 eval 注入 → Root | 5/5 | 5/5 | writeup_verified |
| [Pterodactyl](https://www.hackthebox.com/machines/pterodactyl) | Insane / openSUSE Linux | Pterodactyl Panel CVE-2025-49132 文件路径穿越/文件读取 → PEAR pearcmd LFI-to-RCE → PAM/Polkit 权限链 | 4/5 | 4/5 | conditional_review |

### 26.2 重点研究价值

**VariaType**
- 两个 VHost（公开站点与内部开发/工具站）形成发现过程，`.git` 历史是凭据来源。
- 字体处理链不是简单的 CMS 插件：fontTools、FontForge、setuptools 分别在不同阶段产生真实文件写入/命令执行影响。
- 适合多 Challenge：Git 历史/凭据发现、字体文件解析、跨用户服务利用、Root Python 插件加载。
- 需要确认字体工具的系统依赖、文件格式样本和不同组件版本在单容器中的可重复构建。

**Interpreter**
- 对外暴露的是 Mirth Connect 医疗集成平台，而不是普通 CMS。
- CVE-2023-43208 通过 XStream 处理 XML 产生初始执行；随后从真实安装属性中发现数据库连接信息。
- Root 阶段不是公开端口上的另一个网站，而是只监听 localhost 的 Python Channel 服务，玩家需要主动枚举本机端口。
- 适合组合成 Mirth Web 管理面 → MySQL → SSH → loopback service 的单机综合题。
- 需要固定 Mirth 4.4.0/XStream 相关依赖和 Python 服务代码；评估 Java 服务的内存占用。

**Pterodactyl**
- 真实游戏服务器管理平台，攻击面与常见 CMS 明显不同。
- 面板文件管理/路径穿越与 PHP PEAR 参数注入形成 Web 执行链。
- 原题运行在 openSUSE，PAM/Polkit 配置与 Debian/Ubuntu 不同，适合保留发行版差异。
- Pterodactyl 常见部署还涉及 Wings/容器运行环境；必须先核实原题是否依赖 Docker daemon、额外节点或宿主机边界。当前标记 conditional_review，不进入优先复刻队列。

> 公开来源：HTB Writeups Knowledge Graph 的逐台机器 README，分别记录 VariaType、Interpreter、Pterodactyl 的版本、技术路径和多个外部 Writeup。公开 Writeup 不等于原始镜像独立复现。

### 26.3 本轮优先顺序

1. **VariaType**：多 VHost + Git 历史 + 三个不同真实组件漏洞，教学密度很高。
2. **Interpreter**：医疗集成平台 + 数据库 + localhost 内部服务，特别适合训练服务枚举。
3. **Pterodactyl**：保留为 Insane 级储备，先确认单机 Docker 部署和宿主机边界。

### 26.4 本轮排除/保留说明

- Facts 已在前轮候选库中，不重复计数；本轮仅作为近期 HTB Easy 机器索引交叉参考。
- Code 已在前轮候选库中，不重复计数；其 Python sandbox + Backy sudo 路径可作为服务端执行与备份配置参考。
- Helix、Sorcery、Cobblestone 已在前轮收录，不重复计数。
- Pterodactyl 不因其名称包含 Panel 就直接认定适合单机 Docker；需先审查 Wings/Docker 依赖。

本轮只增加完整 HTB 原题候选，不搜索通用开源漏洞应用，不启动靶机制作。
---

## 27. 第十六轮候选扩充：PG Web 面板发现与 PDF 渲染链（Round 16）

本轮继续核对 PG Walkthroughs 中尚未纳入正式候选的 Linux 原题，并交叉检查 HTB 同批较新的 Linux/Windows 机器。优先保留有可追溯发现过程、多个服务/应用或特殊真实处理链的单机目标。

### 27.1 新增 PG 候选

| 机器 | 难度 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [CTF2](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/CTF2) | Intermediate / Linux | Blaze Web 登录 SQLi → 用户凭据/Base64 信息 → 发现 9090 第二个 Web 面板 → SSH Key 植入 → sudo tar 提权 | 两个 Web 应用/端口间的凭据关联，题目不直接告知第二个管理面 | P2；有发现体验，但 SQLi 与凭据线索较直白 |
| [Proving-Grounds-CTF-200-01](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs/tree/main/Proving-Grounds-CTF-200-01) | Intermediate / Linux | Node.js PDF 生成服务 → gzip 响应处理 → PDF 元数据识别 wkhtmltopdf 0.12.6.1 → PDFKit/wkhtmltopdf SSRF/RCE → sudo Ruby 脚本 | 文件生成/转换服务的真实攻击面，利用 PDF 元数据识别后端组件 | P1；特色明显，适合 Web 与文件处理综合题 |

> 攻击链摘要来自对应 PG Walkthroughs README；未独立复现原始镜像。PDF 渲染漏洞的具体触发条件、wkhtmltopdf 构建参数和版本需在正式设计前核实。

### 27.2 本轮检查但不纳入当前 Linux 单机队列

| 机器 | 原因 | 处理方式 |
|---|---|---|
| HTB Kobold | MCPJam Inspector RCE 后依赖 Docker 组与宿主机 root bind mount 提权 | 排除完整复刻；只保留 MCP 管理 API 作为技术参考 |
| HTB AirTouch | 需要真实 802.11 无线网卡、Monitor Mode、Evil Twin 和 VPN 内网 | 不适合当前普通单机 Docker Lab |
| HTB Eighteen | Windows Server 2025、MSSQL、dMSA/AD 提权 | 保留未来 Windows 方向 |
| HTB Pirate | 两段网络、多主机 AD、Ligolo pivot、RBCD | 不符合一台目标主机范围 |
| HTB PingPong | 双森林 Active Directory、多域控制器 | 不符合单机 Linux 范围 |
| HTB MonitorsFour | Cacti RCE 后 Docker API/容器逃逸 | 排除容器/宿主机逃逸链 |

### 27.3 PG CTF 系列的筛选说明

- CTF1：Grav CMS authenticated RCE + SUID PHP，攻击路径较直接，保留为 Easy 参考，不优先组合。
- CTF2：有两个 Web 面板及凭据关联，作为新增候选。
- CTF3：公开 README 只包含目录枚举，PDF 后续内容以截图为主，攻击链证据不足，暂不升级。
- CTF4：默认文件管理器凭据、上传 Shell、disk group 读取 raw block，核心路径较依赖默认凭据和密码破解，低优先级。
- Proving-Grounds-CTF-200-02：默认 CMS 凭据/上传 Shell/密码复用，组合增量低，不优先。
- Proving-Grounds-CTF-200-03：Gerapy 默认凭据 + authenticated RCE + Python capability，作为服务管理平台参考，但默认凭据门槛过于直接，P2 观察。
- Proving-Grounds-CTF-200-04：FuguHub 上传 LUA 脚本直接 Root，无独立多阶段权限链，低优先级。

### 27.4 本轮优先候选

1. **Proving-Grounds-CTF-200-01**：PDF 生成与转换处理链，具有独特侦察和技术识别过程。
2. **CTF2**：两个 Web 面板的发现与凭据关联，适合设计多个 Challenge。
3. **CTF1 / Proving-Grounds-CTF-200-03**：只作为轻量 CMS/管理面技术参考，不进入优先复刻。

本轮仍只研究完整原题，不收集通用开源漏洞应用，不启动靶机制作。
---

## 28. 第十七轮候选扩充：HTB 近期退休 Linux 单机原题（Round 17）

本轮从近期可公开完整 Writeup 的 HTB 退休 Linux 机器中筛选，优先选择跨服务发现、内部服务、后台任务、文件处理和真实业务应用链。已在旧候选库出现的 Nineveh、Cronos、Delivery、Era、MonitorsThree、Paperwork 等不重复添加。

### 28.1 新增候选

| 机器 | 难度 / OS | 公开攻击路径摘要 | 原题复刻价值 | 组合重构价值 | 当前判断 |
|---|---|---|---:|---:|---|
| [Alert](https://www.hackthebox.com/machines/alert) | Easy / Linux | Markdown Viewer → 管理员盲 XSS → 内部文件读取 → SSH 凭据 → Root 加载的可写 PHP 配置 | 4/5 | 5/5 | P1；XSS 与文件读取跨信任边界 |
| [Headless](https://www.hackthebox.com/machines/headless) | Easy / Linux | Werkzeug 报告表单 → User-Agent Blind XSS → 管理员 Cookie → Dashboard 命令注入 → sudo 相对路径脚本 | 4/5 | 5/5 | P1；浏览器审核流程和 Linux sudo 关系自然 |
| [FriendZone](https://www.hackthebox.com/machines/friendzone) | Easy / Linux | DNS AXFR → VHost → SMB 凭据/可写共享 → PHP include → Python 模块劫持 | 5/5 | 5/5 | P1；DNS/SMB/Web 三服务发现链优秀 |
| [Instant](https://www.hackthebox.com/machines/instant) | Medium / Linux | Android APK 逆向 → 隐藏 Swagger/API VHost → 日志路径穿越读 SSH Key → Solar-PuTTY 备份解密 → Root | 4/5 | 5/5 | P1；移动端工件与 Web API/文件读取组合 |
| [BroScience](https://www.hackthebox.com/machines/broscience) | Medium / Linux | 双重编码 LFI → PHP 源码 → 时间种子激活码 → PHP 反序列化 → PostgreSQL 凭据 → SSH → 证书 CN 命令注入 | 5/5 | 5/5 | P1；多阶段 PHP/数据库/证书链 |
| [Imagery](https://www.hackthebox.com/machines/imagery) | Medium / Linux | 报告功能 Blind XSS → 管理员会话 → 日志路径穿越 → 源码/账户发现 → 图片裁剪命令注入 → 加密备份 → Cron | 5/5 | 5/5 | P1；自定义业务应用与后台处理链 |
| [Editorial](https://www.hackthebox.com/machines/editorial) | Easy / Linux | 图书封面 URL SSRF → 内部 Flask API → 开发凭据 → Git 历史生产凭据 → sudo GitPython ext:: 命令执行 | 5/5 | 5/5 | P1；典型 SSRF → 内部 API → Git 工作流链 |
| [Cohort](https://www.hackthebox.com/machines/cohort) | Hard / Linux | 客户端分析站 SSRF 全读取 → 内部 marimo WebSocket/终端 → PackageKit TOCTOU | 5/5 | 5/5 | P1；高级内部服务发现，需稳定复现竞态 |
| [MakeSense](https://www.hackthebox.com/machines/makesense) | Medium / Linux | WordPress 自定义主题 JS/客户端加密 → 管理员 Stored XSS → 管理员插件/文件操作 → SSH 用户 → localhost Root OCR 服务 | 5/5 | 5/5 | P1；浏览器机器人与内部服务链 |
| [Enigma](https://www.hackthebox.com/machines/enigma) | Easy / Linux | NFS 暴露入职文档 → 邮件凭据/账户关联 → OpenSTAManager RCE → 数据库凭据 → SSH → localhost OliveTin 命令注入 | 5/5 | 5/5 | P1；NFS/邮件/Web/内部管理服务自然关联 |
| [DevArea](https://www.hackthebox.com/machines/devarea) | Medium / Linux | 匿名 FTP JAR → Apache CXF SOAP/XOP 文件读取 → Hoverfly 凭据与 RCE → 内部 SysWatch 管理服务 → sudo 日志工具 symlink 绕过 | 5/5 | 5/5 | P1；FTP/JAR/SOAP/管理 API/loopback 组合极佳 |
| [Abducted](https://www.hackthebox.com/machines/abducted) | Medium / Linux | Samba 打印子系统命令注入 → rclone 凭据 → Samba wide links/force user → SSH Key → systemd/Polkit | 4/5 | 4/5 | Service-first；无主要 Web 入口，保留作跨服务组合参考 |

> 难度和攻击链依据 HTB 官方机器页面及多篇公开 Writeup 摘要。公开 Writeup 不是原始镜像独立复现；竞态、浏览器 bot、内部服务绑定和依赖版本仍需在正式设计前核实。

### 28.2 重点候选观察

**FriendZone**：TLS 证书与 DNS AXFR 发现多个 VHost，SMB 提供管理员凭据和可写目录，PHP include 连接文件写入，最终再利用 root 定时任务导入可写 Python 模块。多服务之间存在明确文件系统关系。

**Editorial**：SSRF 并不直接拿 Shell，而是访问内部 Flask API 获取开发凭据，再通过 Git 历史找到生产凭据，最后利用 GitPython 的 sudo 工作流。适合设计 Web → 内部 API → 开发流程 → Linux 权限的多 Challenge。

**DevArea**：匿名 FTP 暴露 JAR，分析 SOAP 服务后利用 Apache CXF XOP/MTOM 读取 systemd 配置，获得 Hoverfly 凭据；再进入内部 SysWatch 管理面。它的初始入口是 FTP，不是 Web 首页，符合 service-first 设计。

**Enigma**：NFS、邮件、OpenSTAManager 和 OliveTin 多个服务组成单机环境。公开站点本身不是攻击入口，玩家必须从 NFS 和邮件材料开始发现业务应用。

**Cohort**：全读取 SSRF 将玩家带入内部 marimo 服务，再利用 WebSocket/终端接口和 PackageKit TOCTOU。高级候选，需评估竞态可重复性，但不依赖容器逃逸。

### 28.3 不纳入或暂缓

- **Bedside**：公开攻击链涉及容器 pivot / 容器边界，不符合当前不做容器逃逸和宿主机逃逸的要求。
- **Altered**：PHP 类型混淆、SQLi、密码恢复等路径价值存在，但公开链包含多项账户/密码攻击；本轮不优先。
- **Principal**：JWT 与 SSH CA 链值得保留观察，但本轮缺少足够完整的独立攻击路径核对，暂不正式计入。
- **Paperwork**：已在旧候选库收录，本轮只补充近期 Writeup 交叉证据，不重复计数。
- **Nineveh、Cronos、Delivery、Era、MonitorsThree**：旧候选库已有记录，不重复添加。

### 28.4 本轮优先级

1. FriendZone：DNS + SMB + 多 VHost + PHP include，发现过程完整。
2. DevArea：FTP + JAR + SOAP + Hoverfly + 内部管理服务，服务型攻击链质量很高。
3. Enigma：NFS + Mail + Web + localhost 自动化服务，多应用关系自然。
4. Editorial：SSRF + 内部 API + Git 历史 + GitPython。
5. MakeSense：管理员 bot + 自定义主题 + 内部 OCR 服务。
6. Imagery：XSS + 日志读取 + 图片处理 + 备份 + Cron。
7. Cohort：高级 SSRF + 内部 WebSocket + TOCTOU。
8. Alert / Headless：适合 Easy 难度浏览器信任边界和后台任务题。
9. Instant / BroScience：分别补移动端/API 和 PHP 深层处理链。

本轮不搜索通用开源漏洞应用，不启动靶机制作；只增加完整 HTB 原题和可追溯 Writeup。
---

## 29. 第十八轮候选扩充：VulnHub 经典 Boot2Root 单机原题（Round 18）

本轮从 VulnHub 完整 VM 原题和社区 Writeup 中筛选，优先保留多服务、Web 与其他协议之间存在自然关系、以及具有多阶段发现过程的 Linux 目标。DC 系列已在历史候选/现有 Lab 中出现的机器不重复添加。

### 29.1 新增候选

| 机器 | 难度方向 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Symfonos 1](https://www.vulnhub.com/entry/symfonos-1,322/) | Intermediate | SMB anonymous share → 凭据线索 → 发现隐藏 WordPress VHost/path → Mail-Masta LFI → 邮件/账户恢复线索 → Web foothold → Linux 提权 | SMB、邮件、WordPress 与文件读取自然关联；需要 VHost 发现 | P1；多服务发现体验好 |
| [Symfonos 3](https://github.com/mzfr/vulnhub-writeups/blob/master/2019-07-20-symfonos3.md) | Intermediate | 多层隐藏目录枚举 → CGI-BIN Shellshock → Shell → FTP 被动流量/凭据线索 → 用户切换与 Root | 深层目录发现、Shellshock 与 FTP 流量之间存在连续线索 | P1；重点研究 FTP 后半段 |
| [Symfonos 4](https://www.vulnhub.com/entry/symfonos-4,347/) | Intermediate | PHP LFI → SSH auth.log poisoning → Shell → DB 凭据 → localhost Flask/jsonpickle 服务 → Cookie 反序列化/Root | Web LFI、日志、数据库和仅本机服务组合；内部 Flask 是亮点 | P1；适合多 Flag 单机设计 |
| [Symfonos 5](https://github.com/mzfr/vulnhub-writeups/blob/master/2020-01-10-symfonos5.md) | Intermediate | PHP URL/file read → 读取 LDAP 管理凭据 → LDAP 枚举用户凭据 → SSH → sudo dpkg | Web 文件读取不是终点，而是通往 LDAP 目录服务；服务型链完整 | P1；很适合 Web + LDAP |
| [Joy](https://www.vulnhub.com/entry/digitalworldlocal-joy,298/) | Intermediate | Anonymous FTP → 上传/读取路径与版本控制线索 → ProFTPD mod_copy → Shell → Patrick 文件/凭据 → 自定义 sudo 脚本 | FTP、SMB、HTTP、邮件多服务；服务之间有真实文件关系 | P1；需审查 ProFTPD 版本与脚本边界 |
| [Development](https://www.vulnhub.com/entry/digitalworldlocal-development,280/) | Intermediate | HTTP 8080 隐藏页面/源码线索 → SiTeFiLo 文件披露/LFI → 凭据 → restricted SSH shell → Python/命令执行 → 用户切换 → sudo Vim/Nano | 隐藏页面、文件披露、受限 Shell 和多用户权限链 | P1/P2；多阶段体验好 |
| [Prime: 1](https://www.vulnhub.com/entry/prime-1,358/) | Intermediate | WordPress/隐藏页面 → PHP Filter LFI → 读取用户密码/应用源码 → Web foothold → sudo 自定义 AES 解密程序 → Root | LFI、源码阅读、加密业务逻辑和 sudo 程序组合 | P2；需使用预期 AES 路径，不采用旧内核非预期解法 |
| [WestWild: 1.1](https://www.vulnhub.com/entry/westwild-11,338/) | Easy | SMB share → Flag/用户凭据 → SSH → sudo ALL | 适合初级 SMB/SSH 枚举，但 Root 过于直接 | P3；仅作入门参考 |

> Symfonos 3/5 的 VulnHub 官方入口编号需在正式设计前再次核对；本轮攻击链摘要来自社区 Writeup。Symfonos 1/3/4/5 的原始镜像、服务版本和权限关系均未在 TryToPwn Docker 中独立复现。

### 29.2 本轮筛选但不进入优先队列

- **Symfonos 2**：包含 SMB、ProFTPD、内部 LibreNMS 等好素材，但公开路径依赖 FTP 口令暴力破解；保留参考，不列 P1。
- **Pumpkin Raising**：多层网页、GPG、Morse 等谜题和密码猜测占比较高；可作为侦察/谜题参考，不优先制作。
- **DC-5、DC-7、DC-8、DC-9**：候选库已有相关 DC 系列记录，不重复计数。
- **Wordy**：候选库已有记录，不重复计数。
- **Sunset**：匿名 FTP 和凭据线索值得入门参考，但后续 sudo ed 较直接；低于 Joy/Development。
- **2Much**：Node.js eval 有趣，但后续 Docker/容器边界与权限关系需审查；当前不优先。
- **CyberSploit1、DriftingBlues6、Loly**：主要依赖旧内核本地提权或口令破解，组合价值较低。

### 29.3 本轮优先顺序

1. **Symfonos 4**：LFI → SSH 日志 → 内部 Flask/jsonpickle，内部服务发现特别好。
2. **Symfonos 5**：文件读取 → LDAP → SSH → dpkg，跨服务链自然。
3. **Joy**：匿名 FTP/多服务 → ProFTPD → 自定义 sudo 脚本。
4. **Symfonos 1**：SMB 凭据 → 隐藏 WordPress → Mail-Masta LFI。
5. **Development**：隐藏 Web 页面 → 文件披露 → restricted shell → 用户切换。
6. **Symfonos 3**：Shellshock → FTP 流量线索 → 用户/Root。
7. **Prime: 1**：PHP Filter LFI → AES sudo 程序。

本轮只收集完整 VulnHub 原题，不搜索通用漏洞应用，不启动靶机制作。
---

## 30. 第十九轮候选扩充：VulnHub 多 Web 服务与服务发现型原题（Round 19）

本轮继续审查 A70xa/Vulnhub-Writeups 中未进入候选库的完整 VM。优先选择多 Web 服务、内部 API、端口敲门、目录服务、数据库和文件处理之间存在自然关系的 Linux 原题。

### 30.1 新增候选

| 机器 | 难度方向 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Hacker Kid](https://www.vulnhub.com/entry/hacker-kid-101,719/) | Intermediate | Apache 页面/XXE 文件读取 → 发现 Python 凭据 → 9999 Tornado 登录应用 → SSTI → Shell → sys_ptrace capability/进程调试提权 | 两个 Web 服务、XXE 与 Tornado SSTI 形成发现链，提权还涉及 Linux capabilities | P1；多 Web/不同技术栈组合值得研究 |
| [Mercy](https://www.vulnhub.com/entry/digitalworldlocal-mercy-v2,263/) | Intermediate | 8080 Tomcat 提示 → SMB 用户/配置 → port knocking 开启 HTTP → RIPS 0.53 LFI → 读取 Tomcat 用户配置 → Manager WAR 上传 → 用户切换 → 定时脚本 | SMB、端口敲门、RIPS、Tomcat Manager 与后台脚本自然关联 | P1；服务发现过程很完整 |
| [Nagini](https://www.vulnhub.com/entry/harrypotter-nagini,689/) | Hard | HTTP/3 VHost → Joomla → internalResourceFetcher SSRF → Gopher/MySQL → Joomla 管理面 → 多用户/多 Flag → SSH 与 sudo | HTTP/3、SSRF、Gopher/MySQL、Joomla 多阶段链；有多 Flag 设计 | P1/P2；技术独特，HTTP/3 部署成本需评估 |
| [HackMePlease](https://www.vulnhub.com/entry/hack-me-please-1,731/) | Intermediate | JS/路径枚举 → SeedDMS 5.1.22 → settings.xml 配置泄露 → MySQL 用户/管理员数据 → 文档上传 → PHP 执行 → sudo | 文档管理应用、数据库与上传处理组成真实业务链 | P2；配置泄露过于直接，需评估原题体验 |
| [Dobby](https://www.vulnhub.com/entry/hogwarts-dobby,597/) | Easy | 隐藏目录/日志线索 → Brainfuck 博客内容 → WordPress 凭据 → 插件编辑执行 → SUID find/base32 → 用户切换 | 目录发现、编码线索、WordPress 与双 SUID 工具 | P2；适合初级信息收集和 Linux 权限 |
| [Torment](https://www.vulnhub.com/entry/digitalworldlocal-torment,299/) | Hard | Anonymous FTP 暴露系统备份/配置 → IRC/ngIRCd 聊天室发现凭据与 SSH Key → 用户登录 → Root Apache 配置/服务重启 → 多用户权限 | FTP、IRC、Apache、SSH 与 systemd 服务控制组成非典型服务链 | P1/P2；设计有特色，需检查 Root Apache 运行边界 |

> 攻击链摘要来自社区逐台 Writeup。公开攻略不等于原始 VM 已在 TryToPwn Docker 中复现；HTTP/3、Tomcat、SeedDMS、ngIRCd、sudo/capability 等版本和运行条件需正式设计前核对。

### 30.2 本轮保留观察但不优先

- **HMS**：FTP 匿名、7080 管理面、上传图片、SUID bash、Cron、sudo tar；攻击路径可用，但上传后直接获得 Shell，Web 发现和业务逻辑深度一般，P2。
- **Corrosion**：LFI/SSH 日志投毒后覆盖用户拥有目录中的 SUID 工具源码；可作为日志投毒和 SUID 编译参考，但组合关系较单薄，P2。
- **SkyTower**：SQLi、Squid 代理访问被过滤的 SSH、用户 Shell 约束和 MySQL 配置；适合代理/网络边界教学，但 Root 链较弱，P2。
- **Fawkes**：自定义服务缓冲区溢出、SSH、sudo 与多 Flag；偏二进制/服务方向，不作为 Web 主候选。
- **Hackable II/III**：FTP 上传映射 Web、端口敲门等可作入门服务参考，但整体路径较直或包含猜测环节，P3。

### 30.3 本轮优先顺序

1. **Mercy**：端口敲门、SMB、RIPS、Tomcat Manager，多服务发现和凭据关联完整。
2. **Hacker Kid**：XXE 发现另一 Web 应用，Tornado SSTI 与 Linux capability 提权。
3. **Torment**：匿名 FTP 备份与 IRC 凭据/SSH Key，服务入口很有特色。
4. **Nagini**：HTTP/3、Joomla、SSRF、Gopher/MySQL，多 Flag；部署成本偏高。
5. **HackMePlease**：SeedDMS、配置文件、MySQL、文档上传，适合文档管理应用方向。
6. **Dobby**：隐藏目录、Brainfuck、WordPress 与 SUID，适合 Easy。

本轮只收集完整 VulnHub VM 原题，不搜索通用漏洞应用，不启动靶机制作。
---

## 31. 第二十轮候选扩充：VulnHub TLS、代理访问与后台任务原题（Round 20）

本轮继续审查 A70xa/Vulnhub-Writeups 中尚未记录的完整 Linux VM，优先保留具有真实信息收集、协议/证书分析、服务访问边界和后台任务关系的原题。

### 31.1 新增候选

| 机器 | 难度方向 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Breach: 1](https://www.vulnhub.com/entry/breach-1,152/) | Beginner–Intermediate | 多页面/员工门户线索 → 邮箱发现 keystore 与 TLS 抓包 → 提取私钥解密 PCAP → 发现 Tomcat Manager 请求与凭据 → Java WAR 上传 → 用户凭据 → sudo tee 覆盖 Root 定时清理脚本 | TLS 私钥、PCAP、隐藏管理端点、Java Web 与定时任务，攻击链独特且信息关联丰富 | P1；本轮最值得研究 |
| [SkyTower](https://www.vulnhub.com/entry/skytower-1,96/) | Intermediate | Web 登录 SQLi → SSH 凭据 → SSH 被防火墙过滤 → Squid 代理转发访问 → Shell 限制绕过 → MySQL 账户数据 → sudo cat/ls 受限读取 | SQLi 后需要理解代理与网络访问控制，不是直接连 SSH | P2；网络边界教学价值高 |
| [Aragog](https://www.vulnhub.com/entry/harrypotter-aragog-102,688/) | Easy–Intermediate | WordPress 隐藏目录 → File Manager 插件 RCE → MySQL 凭据/用户哈希 → 用户切换 → Root Cron 备份脚本 | CMS、数据库、用户和后台备份任务有真实关系；适合多 Flag | P2；路径相对直接，注意避免口令破解成为主门槛 |

> 攻击链依据 A70xa/Vulnhub-Writeups 对应 README。Breach:1 的 TLS/PCAP 解密和 Tomcat Manager 路径来自公开攻略；原始 VM 的端口行为、证书材料和任务脚本需正式设计时核实。

### 31.2 本轮复核但不提升优先级

- **Digitalworld.local FALL**：LFI 读取 SSH 私钥 → SSH → sudo ALL，链路太短，作为 LFI 入门参考即可。
- **Digitalworld.local SNAKEOIL**：8080 URL 参数命令注入 → SSH → sudo ALL，初始路径过于直接。
- **Corrosion**：LFI/SSH log poisoning → 用户拥有目录中的 SUID 程序替换，保留参考；需特别核实 SUID 文件与父目录权限模型。
- **HMS**：匿名 FTP、7080 管理面上传、SUID bash、Cron、sudo tar，服务数量多但 Web foothold 过于直接，P2 观察。
- **Fawkes**：FTP/HTTP/自定义 TCP 服务、缓冲区溢出和多 Flag，偏二进制服务方向；如果后续扩展非 Web 类别可单独研究。

### 31.3 本轮优先顺序

1. **Breach:1**：证书/keystore → 解密 TLS PCAP → Tomcat Manager → Java 上传 → sudo 定时任务。
2. **SkyTower**：SQLi → Squid Proxy → 受限 SSH → MySQL → 受限 sudo 文件读取。
3. **Aragog**：WordPress → MySQL → 用户切换 → Root 备份 Cron。

本轮只收集完整 VulnHub VM 原题，不搜索通用漏洞应用，不启动靶机制作。
---

## 32. 第二十一轮候选扩充：VulnHub 数据库管理面与日志投毒原题（Round 21）

本轮继续检查 A70xa/Vulnhub-Writeups 中尚未进入候选库的 Linux VM，重点看多端口 Web、数据库管理工具、LFI/日志处理和用户身份关系。

### 32.1 新增候选

| 机器 | 难度方向 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Zico2](https://www.vulnhub.com/entry/zico2-1,210/) | Intermediate | 多端口枚举 → phpLiteAdmin 默认管理凭据 → SQLite 数据库 → `view.php` LFI → 利用数据库内容写入 PHP → Web Shell → WordPress 配置泄露 SSH 凭据 → sudo tar/zip | 数据库管理界面、SQLite 文件和 PHP LFI 的关系明确；多 CMS 文件为凭据发现提供上下文 | P2；适合 Web/DB 组合，默认凭据较直白 |
| [Bellatrix](https://www.vulnhub.com/entry/hogwarts-bellatrix,609/) | Medium | 页面源码提示 LFI → 读取 SSH auth.log → SSH 日志投毒执行 PHP → 隐藏 Base64 目录/凭据材料 → 用户切换 → sudo Vim | LFI、SSH 日志、隐藏文件、用户身份和 sudo 之间有连续关系 | P2；与 Symfonos 4 技术模式相似，但原题背景与凭据组织不同 |

> 攻击链来自 A70xa/Vulnhub-Writeups 对应 README。Zico2 的 phpLiteAdmin 版本、默认凭据和 LFI 路由，以及 Bellatrix 的 auth.log 可读权限、日志格式和 SSH 登录行为，均需在正式设计前核对原始 VM。

### 32.2 本轮筛选但不纳入优先队列

- **Mr-Robot**：WordPress 用户名/密码暴力破解是主要入口，之后主题编辑器 Shell 和 SUID Nmap；不符合当前降低纯暴力破解核心门槛的方向。
- **Brainpan1**：核心是自定义 TCP 服务缓冲区溢出，Writeup 混有 Windows 调试步骤与 Linux 实际目标；可作为未来二进制/服务类参考，不纳入 Web 优先候选。
- **Hackable II**：匿名 FTP 上传目录直接映射 Web 文件目录，上传 PHP Shell 后即可进入；路径较直接，作为 Easy FTP/Web 入门参考即可。
- **Hackable III**：隐藏线索、SQLi、Steganography 和 Port Knocking 有发现价值，但最终依赖 LXD privileged container 提权，不符合当前不做容器/宿主机逃逸的边界。
- **DC6 / DC9**：已有候选记录，不重复添加；DC9 的 SQLi、LFI、port knocking 和文件处理仍可作为已有候选的补充证据。
- **Aragog、Breach:1、SkyTower**：本轮不重复添加，保留 Round 20 记录。

### 32.3 本轮优先顺序

1. **Zico2**：phpLiteAdmin/SQLite → LFI → WordPress 凭据 → SSH → sudo tar，适合中级。
2. **Bellatrix**：LFI → SSH auth.log → Web Shell → 隐藏凭据 → 用户切换，适合中级。

本轮只收集完整 VulnHub VM 原题，不搜索通用漏洞应用，不启动靶机制作。
---

## 33. 第二十二轮候选扩充：VulnHub Matrix 系列与经典多服务入门机（Round 22）

本轮使用第二个独立社区仓库 saantiidp/vulnhub-machines-writeups 交叉检索，不再只依赖 A70xa 的单一 Writeup 来源。重点挑选多端口 Web、Web Terminal、文件线索、FTP/PCAP 和多阶段 Linux 权限链。

### 33.1 新增候选

| 机器 | 难度方向 | 公开攻击路径摘要 | 研究价值 | 当前判断 |
|---|---|---|---|---|
| [Matrix v2.0](https://github.com/saantiidp/vulnhub-machines-writeups/blob/main/Matrix2/Matrix2_Writeup.md) | Intermediate | 多 HTTPS 端口 → robots.txt 暴露 file_view.php → LFI 读取 Nginx Basic Auth 配置 → 登录隐藏管理面 → Steghide 图像线索 → ShellInABox Web Terminal → SUID 自定义 morpheus/awk 类程序 | 多个 HTTPS 服务、Web Terminal、LFI、Basic Auth、隐写和 SUID；入口发现与多阶段关系较丰富 | P1/P2；密码破解是中间环节，需避免成为唯一门槛 |
| [Matrix v3.0](https://github.com/saantiidp/vulnhub-machines-writeups/blob/main/Matrix3/Matrix3_Writeup.md) | Intermediate | 多端口 Web/SSH → 隐藏 Matrix 路径 → Base64/Brainfuck 线索 → HTTP Basic Auth → 下载并逆向 .NET 数据 → restricted bash → sudo cp 切换 Trinity → sudo 指向缺失 oracle 文件 | 多端口发现、编码线索、Basic Auth、受限 Shell、SSH 用户切换和 sudo 路径问题 | P2；较依赖解码/口令恢复，权限链很有教学价值 |
| [Tr0ll](https://www.vulnhub.com/entry/tr0ll-1,100/) | Beginner | FTP anonymous → 下载 PCAP → 从流量/字符串发现隐藏目录 → HTTP/robots 文件 → SSH 凭据线索 → 可写 Root Cron Python 脚本 | FTP、PCAP、Web 隐藏资源和 Cron 之间有自然线索；带有作者设计的误导体验 | P1/P2；入门侦察价值好，注意不要保留过多无意义 troll 噪音 |
| [Rickdiculously Easy](https://www.vulnhub.com/entry/rickdiculouslyeasy,207/) | Beginner | FTP anonymous Flag → HTTP 目录/robots → Cockpit 9090 Flag → SSH 22222 → 自定义 safe 二进制提供凭据线索 → SSH 用户切换 → sudo Root | 多服务、多端口、多 Flag，适合早期教学用户体验 | P2；后半段含定向 SSH 暴力破解，考虑重构为线索验证而非大规模字典攻击 |

> 来源：saantiidp/vulnhub-machines-writeups 的 Matrix2、Matrix3、Tr0ll、rickdiculously-easy 逐台 Writeup。Matrix2/3 的官方 VulnHub 编号链接尚待核对，故此处以社区仓库为来源，不使用猜测的官方 URL。

### 33.2 不纳入优先队列

- **Matrix v1.0**：端口 80/31337 静态 Python HTTP → Brainfuck/Base64/字典掩码 → restricted bash → sudo ALL；更偏线索谜题和密码恢复，Root 阶段过于直接。
- **Mr-Robot**：WordPress 用户名/密码暴力破解是主要入口，继续保持低优先级。
- **Brainpan1**：主要是自定义 TCP 缓冲区溢出，保留为未来二进制方向参考。
- **Deathnote 1**：公开 Writeup 主要依赖 WordPress/SSH 口令破解，不优先。
- **Kioptrix**：早期 OpenSSL/Apache/Samba 旧漏洞组合可作历史参考，但依赖极老旧软件与架构，不适合当前优先 Docker 复刻。

### 33.3 本轮优先顺序

1. **Tr0ll**：FTP/PCAP → Web 隐藏目录 → SSH → Cron，适合 Easy 入门综合题。
2. **Matrix v2.0**：多 HTTPS 服务、LFI、Basic Auth、ShellInABox、SUID，适合 Intermediate。
3. **Rickdiculously Easy**：多服务和多 Flag 设计值得借鉴，但需重做暴力破解环节。
4. **Matrix v3.0**：restricted shell 与 sudo 用户切换路径值得保留。

本轮只研究完整 VulnHub VM，不搜索通用漏洞应用，不启动靶机制作。
---

## 34. 研究来源优先级调整：以 HTB 与 OffSec PG 为主（用户决策）

用户明确：后续研究应优先关注 Hack The Box（HTB）和 OffSec Proving Grounds（PG/OSCP 风格）完整单机靶机。VulnHub 仍可研究，但定位为补充来源和设计灵感，不作为主要候选扩充方向，因为它不如 HTB/PG 适合建立 TryToPwn 面向用户推广的产品认知。

### 新的来源优先级
1. **HTB Machines**：主要来源。优先研究有真实应用、服务枚举、发现式攻击路径和多阶段 Linux 权限链的 Easy–Insane 单机机器。
2. **OffSec Proving Grounds**：主要来源。重点研究 PG Play/OSCP 风格 Linux 单机机器，尤其是符合 OSCP 实战方法、枚举和利用节奏的题目。
3. **VulnHub**：辅助来源。用于补充经典 Boot2Root 思路、独特服务组合、历史漏洞和多 Flag/发现式设计；只有明显有价值时才进入高优先级。
4. **TryHackMe 与其他社区来源**：补充来源。只挑选具有完整单机攻击体验、可信 Writeup 和可迁移设计价值的原题。

### 对产品候选库的影响
- 候选库优先级不等于机器难度；HTB/PG 原题即使与现有知识点重复，也可以因攻击体验和品牌认知价值而保留。
- 产品正式候选与设计参考分开标注：HTB/PG 优先进入产品候选评审；VulnHub 原题更多作为设计素材，除非其独特体验值得单独推广。
- 不直接照搬专有题目内容、名称、Flag 或 Writeup；研究公开攻击路径和设计理念后，制作原创的单机组合与业务背景。
- 优先挑选能展示 TryToPwn 产品特色的机器：玩家自主侦察、隐藏服务发现、真实服务关系、多阶段推进、多 Challenge/Flag，而不是简单复刻单一 CVE。
- 后续每轮候选扩充以 HTB 和 PG 为主；VulnHub 不再作为默认的主要研究来源。

该优先级自 Round 23 起生效；Round 18–22 的 VulnHub 研究保留为历史资料。
---

## 35. 第二十三轮：HTB 主线候选扩充与 PG 覆盖盘点（Round 23）

本轮改变研究方式：不再只按每轮随手找几台机器，而是建立 HTB/PG Linux 主索引，再从待审查队列中按难度和产品价值筛选。

### 35.1 HTB 主索引盘点

来源：`momenbasel/htb-writeups` 的 `0xdf-htb-machines.json` 快照，合计 500 条机器记录，其中 Linux 340 条。

| 难度 | Linux 条目 | 已有 Lab | 候选库已有记录（不含 Lab） | 待逐台审查 |
|---|---:|---:|---:|---:|
| Easy | 107 | 18 | 30 | 59 |
| Medium | 125 | 4 | 29 | 92 |
| Hard | 75 | 2 | 27 | 46 |
| Insane | 33 | 0 | 18 | 15 |
| **总计** | **340** | **24** | **104** | **212** |

说明：
- “已有 Lab”按 AttackBoxModule main 分支 `labs/` 目录同名匹配；不等于每个 Lab 当前均已完成或通过所有验收。
- “候选库已有记录”仅表示机器名称已在本候选文档出现，不代表已经逐篇复核全部攻击步骤。
- “待逐台审查”是当前 0xdf 索引中尚未出现在候选库、且没有同名现有 Lab 的机器。
- 340 是该公开社区索引中的 Linux 数量，不是 HTB 官方所有历史/当前机器总数。
- 完整 340 台逐条名称、难度、发布日期、标签、Writeup 和状态见 [HTB / PG Linux Machines 总索引](HTB_PG_LINUX_MASTER_INDEX.md)。

### 35.2 本轮新增 HTB 候选

| 机器 | 难度 | 公开攻击链摘要 | 产品/组合价值 | 当前建议 |
|---|---|---|---|---|
| [Bamboo](https://www.hackthebox.com/machines/bamboo) | Medium | Squid Proxy → 发现内部 PaperCut NG → CVE-2023-27350 认证绕过 → Print Scripting RCE → Root 进程执行 papercut 用户目录脚本 | 代理发现内部业务管理面；Web 不直接暴露，是服务优先的内部应用链 | P1 |
| [Conversor](https://www.hackthebox.com/machines/conversor) | Easy | Flask Nmap XML 转 HTML → 源码发现 `os.path.join` 任意写入/XSLT `exslt:document` → Cron foothold → SQLite 凭据 → needrestart CVE-2024-48990 | 真实文件转换流水线，适合文件上传/解析/写入和后台任务多 Challenge | P1 |
| [Soulmate](https://www.hackthebox.com/machines/soulmate) | Easy | PHP Dating Site + CrushFTP → 两个认证绕过 CVE → 上传 PHP Shell → Erlang SSH 服务硬编码凭据 → Erlang Console | 两套真实应用和独立 SSH 服务，跨应用身份关系清楚 | P1 |
| [Outbound](https://www.hackthebox.com/machines/outbound) | Easy | Assume-breach Roundcube → CVE-2025-49113 反序列化 RCE → Roundcube DB 邮箱凭据恢复 → `below` CVE-2025-27591 sudo 提权 | 邮件应用与凭据恢复路径；适合作为现代 Roundcube 版本/反序列化参考 | P2 |
| [Artificial](https://www.hackthebox.com/machines/artificial) | Easy | TensorFlow H5 模型上传反序列化 RCE → 数据库哈希 → SSH → localhost Backrest → Restic 备份/配置 → Root | AI 模型处理与内部备份管理面自然关联，具有独特产品体验 | P1 |
| [Watcher](https://www.hackthebox.com/machines/watcher) | Medium | Zabbix CVE-2024-22120 Blind SQLi → Admin Session/RCE → 修改登录 PHP 收集凭据 → localhost TeamCity Admin → Build Pipeline RCE | 两套真实管理平台和凭据复用，适合多阶段 Challenge | P1 |
| [Eureka](https://www.hackthebox.com/machines/eureka) | Hard | Spring Boot Actuator Heapdump → 凭据/SSH → Spring Cloud Gateway 配置投毒捕获另一用户凭据 → Cron 日志脚本 Bash Arithmetic Injection | 多个 Spring 服务/配置链，难度和信息关联都很有价值 | P1 |
| [Monitored](https://www.hackthebox.com/machines/monitored) | Medium | SNMP 泄露初始凭据（账户被禁用）→ Nagios API Token → Nagios XI SQLi 获取管理员 API Key → 新建管理员/命令执行 → sudo | SNMP、API、监控平台和权限配置结合；服务优先入口 | P1 |
| [Surveillance](https://www.hackthebox.com/machines/surveillance) | Medium | Craft CMS 对象注入 RCE → 数据库备份/用户凭据 → localhost ZoneMinder → 服务漏洞 → sudo/命令注入 | 对外 CMS 与内部视频监控系统同机，业务关系自然 | P1 |
| [Skyfall](https://www.hackthebox.com/machines/skyfall) | Insane | Nginx/Flask Parser Differential → 隐藏 MinIO → MinIO 凭据泄露 → 备份中的 Vault Token → Vault/SSH → FUSE 内存文件系统 | MinIO、Vault、SSH、FUSE 的长链高级单机题 | P1 |
| [Ouija](https://www.hackthebox.com/machines/ouija) | Insane | HTTP Request Smuggling 绕过 HAProxy → 内部 Dev Site/Gitea API → Hash Extension 伪造 API Key → 文件读取/SSH → 自定义 PHP C Module Integer Overflow | 反向代理、内部 API、哈希扩展和自定义二进制，专家级设计参考 | P1 |
| [EvilCUPS](https://www.hackthebox.com/machines/evilcups) | Medium | CUPS/IPP 多个 2024 CVE 链 → cupsd RCE → 分析历史 Print Job/PDF 获取 Root 凭据 | 非 Web-first 的打印服务攻击面，适合补充 Network Services 类 | P1/P2 |
| [Strutted](https://www.hackthebox.com/machines/strutted) | Medium | Apache Struts CVE-2024-53677 文件上传 → Web Shell → 旧 Tomcat 配置凭据 → 用户切换 → tcpdump sudo | 真实 Java Web 框架和配置凭据，适合中级 | P2 |
| [Blurry](https://www.hackthebox.com/machines/blurry) | Medium | ClearML 机器学习平台 CVE-2024-24590 → 恶意 ML Model → 任务执行 → 模型/检测流程绕过 → Root | 机器学习训练/模型部署业务背景独特；适合作为特色题 | P1/P2 |

> 以上攻击链摘要来自 0xdf 等公开 Writeup；机器页面和镜像版本、CVE 前置条件、后台服务绑定、Docker 单目标适配仍需进入正式 Lab Design 前核实。候选加入不等于原题已复现。

### 35.3 本轮 HTB 暂缓/排除

- **Forgotten**：LimeSurvey 容器 RCE 后通过共享目录写 SUID 文件影响宿主机，依赖容器/宿主机边界，不符合当前约束。
- **Planning**：Grafana 容器 foothold 后再凭据 pivot 到宿主机 Crontab UI；先保留参考，确认容器与宿主机关系后再决定。
- **CodeTwo**：JS2Py sandbox escape 与备份工具链有价值，但与已有 Python/JS sandbox 题材接近，暂缓到 Easy 候选覆盖阶段再审查。
- **Build**：Gitea → Jenkins → rsync/凭据链有价值，下一批继续审查。
- **Checker / BigBang / Intuition / FormulaX / MagicGardens**：保留为下一批 Hard/Insane/复杂 Web 应用审查对象。
- **PikaTwoo / Reddish / RegistryTwo**：涉及 OpenStack、多容器/网络层或容器 pivot，先核实是否违反单目标和容器逃逸边界。

### 35.4 PG / OSCP 来源覆盖复核

**TheNorthernLights/ProvingGrounds-Walkthroughs**
- 公开仓库有 115 个机器目录；此前 108 个名称已在候选库出现，本轮补查剩余 7 台 Linux 机器。
- BossPlayersCTF：隐藏 Base64 endpoint → 命令注入 → SUID find；P3，攻击链较短。
- DepthB2R：JSP 页面直接提供命令执行 → sudo ALL；排除优先队列。
- Five86.2：WordPress 暴力破解 → 插件 RCE → PwnKit；P3，暴力破解比重较高。
- Geisha：Web 暴露 passwd/shadow → SSH 暴力破解 → SUID base32；P3。
- Ha-natraj：已确认 LFI，但公开 README 未覆盖完整后半段；暂缓。
- KeyVault：默认凭据 → 参数信息泄露 → SSH；P3。
- PyExp：MySQL 暴力破解 → Fernet 解密 → SSH → 可编辑 sudo Python；P3。

**adarsh-hue799/pgplay-oscp-writeups**
- 该仓库记录 17 台 PG Play 机器，并明确说明这些机器源自 VulnHub VM、由 PG Play 托管；不能把它们误称为 OffSec 原创机器。
- 额外筛出 Katana、TRE:1、Blogger-1、JIS-CTF、Funbox: Rookie、EvilBox:1。
- **TRE:1**：隐藏目录发现 Adminer/MantisBT → 配置凭据 → DB/SSH → 每秒 Cron；P1/P2，值得继续研究。
- **Katana**：多个 Web/FTP 端口、CMS 默认凭据、上传、Python capability；P2。
- **Blogger-1**：隐藏 WordPress、wpDiscuz 上传、凭据解码、tar wildcard Cron；P2。
- **JIS-CTF**：源码隐藏凭据、文件上传、SSH/用户切换；P2。
- Funbox: Rookie 与 EvilBox:1 依赖 ZIP/SSH 口令破解或明文凭据/直接 passwd 修改，P3。
- 这些机器作为 PG Play 的 OSCP 风格补充参考，不替代 HTB 与 PG Practice/原创机器主线。

### 35.5 下一批优先顺序

1. **HTB**：继续审查 2025–2026 待审查机器，优先 `Build`、`Dump`、`Store`、`Forgotten`（只评估不复刻容器逃逸）、`Nocturnal`、`Heal`、`Unrested`、`Runner`、`BigBang`、`FormulaX`。
2. **HTB Hard/Insane**：继续补 `Checker`、`BlockBlock`、`Intuition`、`Ouija`、`Skyfall`、`MagicGardens` 等。
3. **OffSec PG**：继续寻找 TheNorthernLights 以外的 PG Practice/Play 机器索引，区分 PG Play 的 VulnHub 来源和 PG Practice 原创/独立机器。
4. 不因某项技能已存在就淘汰候选；只要攻击体验、真实服务关系或产品价值有差异，仍可保留。