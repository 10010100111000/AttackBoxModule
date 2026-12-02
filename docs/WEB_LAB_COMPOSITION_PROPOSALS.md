# 单机综合靶机组合研究（第一轮）

> **历史研究档案，非当前计划：** 本文件包含历史组合假设，不等于当前批准制作的复合靶机方案。 当前状态请查 [web-curriculum.json](../catalog/web-curriculum.json) 和 [main 靶机清单](EXISTING_WEB_LAB_INVENTORY.md)。旧的“下一台”“已完成”“进行中”文字仅代表当时记录，不应据此开新分支或修改发布流程。

> 状态：架构假设 / 待验证，不是制作批准  
> 研究轮次：2026-12-02 / Round 01  
> 候选总表：[WEB_MACHINE_CANDIDATE_CATALOG.md](WEB_MACHINE_CANDIDATE_CATALOG.md)

## 1. 范围约束

本文件只研究**一台目标主机组成一个 Lab** 的组合设计。

- 不考虑多台独立目标主机、多个 IP 的网络靶场、ProLab 或 AD 域环境。
- 一个 Lab 可以包含多个真实 Web 应用、VHost、端口、数据库、内部监听服务和系统服务，但它们必须属于同一个目标主机/实例边界。
- 组合可以来自多个 HTB、PG、THM 或开源项目，但不意味着必须照搬原题全部内容。
- 不因技能重复而排除候选。组合依据是应用/服务之间的关系、技术栈兼容性、攻击路径连贯性和资源成本。
- 不强制所有攻击步骤线性串联；可以保留多个可发现入口和可选路径。
- 不将题面写成攻略。玩家只获得目标 IP 和必要实验说明，自行发现 VHost、端口、路径、内部站点及漏洞。
- 所有组合必须在正式设计前核实上游版本、真实漏洞行为、依赖和复现证据。

## 2. 组合判断标准

| 维度 | 可以组合的条件 | 不应强行组合的情况 |
|---|---|---|
| 应用关系 | 同一产品、同一业务流程、真实前后端关系 | 两个应用没有业务/数据/权限联系 |
| 技术栈 | 运行时和依赖可在一个镜像内稳定共存 | 版本冲突严重、需要完全不同 OS/内核 |
| 网络关系 | 同机 localhost、不同端口、VHost、Unix socket 等 | 必须依赖第二台目标主机或真实外部服务 |
| 攻击路径 | 前一步自然暴露下一服务/凭据/接口 | 只能靠题面提示或人为塞入线索连接 |
| 真实性 | 每一段使用真实组件与真实漏洞/配置错误 | 模拟漏洞、伪接口、虚构提权条件 |
| 资源成本 | Docker 镜像与运行资源可接受 | 需要大型桌面环境、多个重型服务且无教学必要 |
| 教学增量 | 多个阶段有独立发现或利用价值 | 仅为了多 Flag 把一次漏洞拆成许多步骤 |

## 3. 优先组合假设

### C01 — Internal Application via SSRF

**参考来源：** HTB Health、Forge、Editorial；内部 Gogs 真实案例参考 Health。

**拟议单机环境：**
- 对外 Web 应用提供真实 URL fetch / webhook 功能。
- 同一目标上运行内部代码托管/管理应用（例如经版本核实的 Gogs 或其他轻量应用）。
- 内部应用只监听 loopback 或目标内部接口，不直接暴露给玩家。
- 通过真实 SSRF 访问内部应用；后续由内部应用自身的真实漏洞、配置泄露或授权缺陷继续推进。
- 根据原题证据决定是否存在数据库、SSH 或本地提权阶段。

**玩家体验：** 玩家先发现外部应用的 URL 请求功能，自行测试 SSRF；通过响应、错误或行为差异发现内部服务；再枚举内部服务，不在题面给出内部域名/路径。

**可能的 Challenge 划分：**
- 外部 Web 入口与 SSRF
- 内部应用访问/数据获取
- 综合 Web compromise
- 若原始路径确实存在，再独立设计 Linux foothold / privesc Challenge

**研究重点：**
- Gogs 或替代应用的真实受影响版本、漏洞和数据库行为。
- SSRF 目标限制、重定向和 URL 解析行为。
- 单机网络绑定和隔离；内部服务不能从攻击端直连。
- 不能简单复制 Forge 已有的 SSRF→FTP→SSH 路径；应保留 Health 的内部代码托管应用和 SQLi 增量。

**初步判断：** 高价值，优先做原题复现研究。不要在没有验证时预先承诺某个 CVE。

### C02 — DNS / VHost Discovery to Web Compromise

**参考来源：** HTB Cronos、Trick 和其他多 VHost 案例。

**拟议单机环境：**
- 一个目标 IP 同时提供 DNS（若可轻量复现）、HTTP 和 SSH。
- IP 首页可以是默认站点或有限信息。
- 通过 DNS 配置/枚举自然发现额外 VHost。
- 隐藏站点提供真实业务登录/管理功能，漏洞继续导向命令执行或文件访问。
- 后续 Linux 阶段必须使用原题或可核实的真实权限机制。

**玩家体验：** 不告诉玩家域名；需要从服务枚举、DNS 记录、Zone Transfer、证书或应用线索中自行发现。

**可能的 Challenge 划分：**
- External Recon / Virtual Host Discovery
- Hidden Application Exploitation
- Integrated foothold / privilege escalation

**研究重点：**
- 与 Trick 已有 DNS、VHost、SQLi、LFI 内容的场景差异。
- DNS 服务是否值得和 Web 同机运行；是否可用轻量 authoritative DNS。
- 保持不同 VHost 对应真实应用和不同内容，不仅是同一个页面换 Host header。

**初步判断：** 高价值。即使技术主题与已有 Lab 重叠，也允许保留，因为侦察和应用上下文可能不同。

### C03 — Multiple Business Applications on One Host

**参考来源：** HTB Delivery、Horizontall、Facts。

**拟议单机环境：**
- 同机运行一个主要业务网站和一个协作/存储/管理应用。
- 应用之间存在真实的账户、邮件、工单、文件或凭据关联。
- 玩家从主站发现信息，再主动识别另一个服务。
- 通过真实授权缺陷、信息泄露或凭据复用推进。

**可能的组合：**
- Helpdesk + collaboration app（Delivery 风格）
- CMS + S3-compatible object storage（Facts 风格）
- CMS + 内部框架应用（Horizontall 风格）

**研究重点：**
- 每个应用的最低可运行依赖、数据库和运行内存。
- 是否能在同一 Linux Docker 镜像/同一实例中部署。
- 不同应用间是否有真实数据流或凭据关系。
- 只组合存在关系的应用，不为增加服务数量而堆叠。

**初步判断：** 高价值，但需要控制镜像体积和进程数量。

### C04 — Modern Framework and Local Service Chain

**参考来源：** HTB Previous、Interpreter。

**拟议单机环境：**
- 现代 Web 框架或 Java 企业应用作为外部入口。
- 应用配置、源码、数据库或服务凭据自然暴露。
- 本机存在只监听 loopback 的辅助服务。
- 初始权限后玩家通过本机枚举发现辅助服务，并利用真实输入处理问题取得更高权限。

**研究重点：**
- Next.js / Node 与 Python、Java 服务是否值得组合；不要无理由混搭。
- Interpreter 的 Mirth Connect 依赖和 Java 运行时资源。
- 内部 Flask 服务应是真实应用，不是专门伪造的提权后门。
- 对照现有 Inject、NodeBlog、Headless，保留新技术栈和新攻击边界。

**初步判断：** 高价值，适合中高级单机综合题。

### C05 — File Management / Upload to System Access

**参考来源：** PG Amaterasu、Apex、Banzai、Assertion101；HTB Nineveh、Down。

**拟议单机环境：**
- 真实文件管理器、上传端点、FTP 或下载/转换功能。
- 文件处理逻辑存在路径规范化、扩展名、MIME 或参数边界问题。
- 文件写入/读取影响真实 Webroot、配置或 SSH 凭据。
- 后续系统权限链依据真实 sudo、Cron 或凭据路径。

**研究重点：**
- Amaterasu 的上传路径遍历与 SSH authorized_keys 写入行为。
- Apex 的文件读取、SMB 凭据与 MySQL 关系。
- Banzai 的 FTP/Webroot 关系。
- Nineveh 的 phpLiteAdmin/LFI 路径。
- 不要把多个不同文件上传 CVE 混成一个虚构漏洞；每个场景固定真实版本与实际代码路径。

**初步判断：** 高价值，适合轻量 Docker 复现；候选之间可比较，也可在技术栈兼容时组合。

## 4. 暂不组合 / 应保持独立的场景

| 场景 | 原因 | 处理 |
|---|---|---|
| HTB Interpreter | Mirth Connect + Java 依赖有鲜明整体性，且内部 Flask 提权链已自然闭环 | 优先考虑忠实单机复刻，不为增加漏洞混入 CMS |
| HTB Cobblestone | 原题本身是高密度高级 Web 攻击链 | 先做原题研究，保留原始复杂度 |
| HTB Down | SSRF/curl/参数注入/密码库链条本身完整 | 优先保持原题体验，后续再考虑真实旁支 |
| PG Apex | SMB 与 MySQL 的凭据关系是场景特色 | 若依赖和网络模型无法同机稳定复现则保持独立 |
| PG BlackGate | Redis 模块加载机制是关键点 | 不为 Web 标签强行加入不相关 Web 应用 |

## 5. 单机部署约束

每个候选组合必须在设计前明确：

- 一个 Lab 对应一个目标实例/IP。
- 允许同机多个监听端口、VHost、loopback 服务、数据库及系统服务。
- 不依赖第二台目标主机、外部公网服务或真实云元数据。
- 内部服务对玩家的不可达性必须由真实网络绑定/访问控制实现，而不是题面隐藏。
- 不使用 privileged 容器、宿主机逃逸或不必要的宿主机 capability。
- 优先单镜像、少进程、multi-stage 构建和健康检查。
- CI 检查镜像能启动、服务健康、预期端口可用；独立攻击端只验证预期真实攻击路径和精确 Flag。
- CI 辅助攻击端和测试工具不进入正式靶机镜像。
- Worker 部署与平台调度不在本研究文档范围。

## 6. 当前推荐顺序

| 顺序 | 组合方向 | 代表来源 | 下一步 |
|---:|---|---|---|
| 1 | SSRF → 内部应用 | Health | 核实 Gogs 版本、SQLi 路径、单机网络拓扑 |
| 2 | DNS → 隐藏 VHost | Cronos | 对照 Trick，寻找新的真实应用和攻击路径 |
| 3 | 多业务应用关联 | Delivery / Facts / Horizontall | 比较应用依赖、数据关联和资源成本 |
| 4 | 现代框架 → 本机服务 | Previous / Interpreter | 优先研究单机可行性和真实依赖 |
| 5 | 文件管理 → 系统访问 | Amaterasu / Apex / Banzai / Nineveh | 逐台核实原题和依赖，选轻量方案 |

## 7. 下一轮研究要求

1. 先完成候选库扩充，不启动靶机实现。
2. 每个组合假设至少找到两个可靠来源或一个原题 + 一个独立交叉验证 Writeup。
3. 写出单机服务拓扑，不允许出现第二台目标主机。
4. 标明哪些内容忠实复刻、哪些是组合新增。
5. 对组合新增部分说明上游组件、版本、漏洞机制和真实可复现证据。
6. 完成后再单独提交正式 Lab Design，不直接把组合假设写进开发 backlog。


---

## 8. 第二轮组合研究（Round 02）

本轮以逐台 Writeup 的实际链路为依据，新增以下组合模式。所有方案均为**单机**；不依赖多台目标主机。

### C06 — WordPress / LFI → Redis → Web Shell

**参考来源：** OffSec PG Readys。

**原题观察：**
- WordPress + Site Editor 插件的真实 LFI。
- LFI 读取本机 Redis 配置，发现 Redis 认证信息。
- Redis 可写入 Web 可访问位置，形成 Web Shell。
- 本机 Cron/Tar 通配符处理形成后续提权条件。

**为什么值得研究：**
- WordPress、Redis、文件系统和 Cron 都在同一目标内。
- 玩家需要从插件枚举进入 LFI，再由配置文件发现 Redis；不是题目直接告诉玩家 Redis 密码。
- 具有多个可独立教学的边界：插件漏洞、文件读取、配置凭据、Redis 文件写入、Cron。

**实现注意：**
- 固定真实 WordPress 和 Site Editor 插件版本。
- Redis 认证、目录权限和 Webroot 写入必须真实生效。
- 不要用模拟 Redis 接口或脚本代替 Redis。
- 检查与现有 WordPress/CMS 场景的应用复用可能，但技能重复不是淘汰原因。

**初步判断：** 高优先级；轻量服务组合值得优先做 Docker 可行性评估。

### C07 — 双 Web 应用 / 多端口枚举

**参考来源：** OffSec PG Silicon。

**原题观察：**
- 同一目标开放 SSH、HTTP 和另一个非标准 HTTP 端口。
- 默认 Web 站点运行 Winter CMS。
- 另一个端口运行 Kortex Lite 法律事务管理应用。
- 通过第二个应用中的 SQLi 获得 SSH 凭据，再通过 sudo Ruby 提权。

**为什么值得研究：**
- 一台主机内存在两个不同业务 Web 应用。
- 玩家必须扫描完整端口并识别第二个应用；主站不直接暴露攻击入口。
- 两个应用有各自技术栈和入口，适合 Challenge 拆分，也适合做一个综合 Challenge。

**实现注意：**
- Winter CMS 与 Kortex Lite 的实际依赖和版本需锁定。
- 核实 SQLi 是否来自可公开复现的真实源码/版本；不能只复刻 Writeup 页面描述。
- 评估两个 Web 应用能否同机稳定运行，以及数据库/进程开销。

**初步判断：** 高优先级；是“一个目标 IP、多个 Web 应用”的直接参考。

### C08 — 源码泄露 → PHP 逻辑缺陷 → LFI / Log Poisoning

**参考来源：** OffSec PG Lunar。

**原题观察：**
- 备份 ZIP 意外暴露 PHP 源码。
- PHP strcmp 数组类型处理导致认证绕过。
- 应用文件展示参数存在 LFI。
- Apache 日志投毒与 LFI 组合形成代码执行。
- 后续通过 SSH 私钥和 NFS 配置完成权限提升。

**为什么值得研究：**
- 一个应用中串联信息泄露、认证、文件读取和日志处理。
- 需要玩家先理解源码，而不是直接套用一个 CVE。
- 同一应用不同功能之间的漏洞关系比较自然。

**实现注意：**
- PHP 版本必须匹配原始类型比较语义。
- LFI 必须包含真实 Apache 日志文件。
- NFS 是否值得同机模拟需要独立评估；如果 Docker 无法忠实复现，则保留其他真实提权路径或仅做 Web 专项 Challenge，不伪造 NFS 行为。
- 原题公开资料对难度标注存在差异，最终难度按复现体验重新评定。

**初步判断：** 高优先级研究；可做单 Web 应用多阶段靶机。

### C09 — SSRF / Gopher → 内部 Next.js → 认证与 2FA

**参考来源：** TryHackMe Extract。

**原题观察：**
- 外部 PHP 预览功能存在 SSRF。
- 使用 gopher 协议与内部服务交互。
- 内部 Next.js 应用的 Middleware 认证绕过（CVE-2025-29927）。
- 发现凭据后继续访问管理界面。
- PHP 序列化 Cookie 的状态验证缺陷导致 2FA 绕过。

**为什么值得研究：**
- SSRF 的结果是发现并访问另一个真实 Web 应用，而非只读 /etc/passwd。
- 内部应用与外部应用在同一目标上形成清晰信任边界。
- 后半段仍然是 Web 认证和会话问题，没有强行添加系统提权。

**实现注意：**
- 核实 Next.js 受影响版本及 Middleware 配置条件。
- gopher 支持必须来自真实 URL fetch 实现。
- PHP 序列化对象必须真实参与认证状态判断。
- 不应将不同语言应用做成虚假 API；需要保留各自真实运行时。
- 该房间的专有题目素材不可直接复制；只重建漏洞机制与独立业务应用。

**初步判断：** 非常高价值；是单机内部 Web 服务和 Web-only 多阶段 Challenge 的优秀参考。

### C10 — SQLi → LFI → Port Knocking → SSH

**参考来源：** VulnHub DC-9。

**原题观察：**
- 外部 Web 搜索功能 SQLi，枚举数据库和用户凭据。
- 管理界面进一步暴露文件读取/LFI。
- 读取 knockd 配置发现 SSH 端口开放序列。
- 玩家自行发现 SSH 原先不可用的原因并完成 Port Knocking。
- 通过用户凭据/本机文件线索继续到 sudo 自定义程序提权。

**为什么值得研究：**
- 初始扫描时 SSH 可能表现为 filtered；玩家必须保存和解释枚举结果。
- LFI 的价值不是立即 RCE，而是揭示另一个服务的访问条件。
- 具有清晰的侦察、Web、网络服务和系统权限阶段。

**实现注意：**
- knockd/防火墙行为必须真实；若 Docker 网络模型不能准确表达 filtered/open 状态，不应假装实现了 Port Knocking。
- SQLi、LFI 和 sudo 程序必须是不同真实功能，不要为了多个 Flag 人为拆段。
- 评估是否能在单个容器内以受限 capability 实现端口规则；优先考虑不需要宿主机网络管理权限的设计。

**初步判断：** 教学价值高，但 Docker 网络与防火墙可行性是关键 Gate。

### C11 — HTTP Proxy → CMS → Credentials → SSH

**参考来源：** VulnHub SickOS 1.1。

**原题观察：**
- 外部端口枚举发现 Squid Proxy。
- 通过代理访问原本不可直接访问的 Web 服务。
- 发现 Wolf CMS 管理入口和上传能力。
- Web Shell 获得 foothold，配置文件泄露凭据后 SSH 登录。

**为什么值得研究：**
- 代理本身是初始攻击面，玩家需要理解代理和目标服务之间的关系。
- CMS、上传、配置凭据与 SSH 构成自然的完整链。
- 与单纯 CMS 漏洞题的入口体验不同。

**实现注意：**
- Squid 必须是实际代理服务，访问控制要真实。
- 确认 Wolf CMS 版本和上传功能行为。
- 评估代理与 Web 应用同机运行是否能保持预期访问边界。

**初步判断：** 中高优先级；适合初中级综合环境。

### C12 — WebDAV PUT → PHP 执行 → Cron 提权

**参考来源：** VulnHub SickOS 1.2。

**原题观察：**
- WebDAV 目录暴露 PUT 等 HTTP 方法。
- 玩家通过 HTTP 方法枚举发现可写目录。
- 上传真实 PHP 文件并取得 Web 执行。
- 利用本机 chkrootkit Cron 执行路径提权。

**为什么值得研究：**
- 不需要把漏洞入口直接写在题面；HTTP OPTIONS/方法枚举是发现过程。
- 适合将 WebDAV、上传和 Linux 服务配置连成一台轻量机器。

**实现注意：**
- WebDAV 方法与文件权限必须真实生效。
- 锁定实际 WebDAV 服务及配置。
- chkrootkit 利用条件要固定到真实受影响版本。

**初步判断：** 轻量、适合早期候选，但需要与现有上传类场景比较实现增量。

### C13 — 多端口多服务综合枚举

**参考来源：** VulnHub Stapler: 1。

**原题观察：**
- 同一主机开放 FTP、SSH、DNS、HTTP、SMB、MySQL 等服务。
- Web/WordPress 插件、FTP/SMB 文件线索、数据库配置之间存在多个发现路径。
- 不同 Writeup 可能采用不同初始入口和提权方式。

**为什么值得研究：**
- 很接近 OSCP 单机综合枚举：不能只盯着 80 端口。
- 有多条可探索路径，适合训练信息收集和攻击面优先级判断。

**实现注意：**
- 只保留确实有教学价值的服务，不机械复制所有端口。
- 优先选择一条主路径和一条可选旁路，避免镜像体积和维护成本失控。
- 必须明确哪些攻击路径是预期路径，哪些是允许的替代路径。

**初步判断：** 高教学价值；适合作为初级/中级综合实战参考。

## 9. 第二轮组合对比与建议

| 组合 | 应用/服务数量 | Web 阶段密度 | Docker 风险 | 当前建议 |
|---|---:|---|---|---|
| C06 Readys | WordPress + Redis + SSH/Cron | 高 | 低至中 | 优先评估 |
| C07 Silicon | Winter CMS + Kortex + SSH | 高 | 中至高（双应用） | 优先评估 |
| C08 Lunar | PHP 应用 + Apache + SSH/NFS | 高 | 中至高（NFS） | 先做 Web 端研究 |
| C09 Extract | PHP SSRF + Next.js + PHP 管理端 | 很高 | 中（多运行时） | 优先评估 |
| C10 DC-9 | Web + DB + knockd + SSH | 高 | 高（网络规则） | 先验证网络模型 |
| C11 SickOS 1.1 | Squid + Wolf CMS + SSH | 中高 | 中 | 候选 |
| C12 SickOS 1.2 | WebDAV + PHP + Cron | 中 | 低至中 | 候选 |
| C13 Stapler | 多服务 + WordPress + DB | 高 | 高（服务较多） | 评估裁剪 |

## 10. 当前组合研究优先顺序（更新）

1. **C09 Extract**：内部 Web 应用发现与 SSRF/gopher/认证链。
2. **C06 Readys**：WordPress LFI、Redis 配置、真实文件写入和 Cron。
3. **C07 Silicon**：同机多个真实 Web 应用，隐藏非标准端口入口。
4. **C01 Health**：SSRF 进入 Gogs 内部应用。
5. **C08 Lunar**：源码泄露、PHP 逻辑缺陷和 LFI。
6. **C10 DC-9**：SQLi/LFI/Port Knocking，先验证 Docker 网络行为。
7. **C11 SickOS 1.1**：代理与 CMS。
8. **C13 Stapler**：多服务枚举，谨慎控制范围。

以上仅是研究优先级。正式进入 Lab Design 前，必须锁定原题组件/版本、验证真实利用条件、确认单机网络边界和 Docker 资源成本。


---

## 11. 第三轮组合研究：服务优先的单机环境（Round 03）

本轮不再要求 Web 是初始入口。服务可以是攻击链起点，Web 可以在中途被发现；也可以直接把真实 Web 管理平台作为一个服务组件。每个方案仍然只有一台目标主机。

### C14 — File Parser → Local Database / Service

**参考来源：** HTB Chemistry。

**构想：**
- 对外提供真实文件上传/预览/转换功能。
- 文件由真实解析器处理（例如 CIF 解析器），不使用模拟处理逻辑。
- 应用数据保存在 SQLite 或其他真实数据库。
- 本机存在真实的辅助 Web/API 服务，玩家从应用文件、数据库或本机枚举中发现。

**研究价值：** 上传不只是扩展名绕过，还可训练文件格式解析、解析器漏洞、数据库文件分析和本机服务发现。

**关键 Gate：** 固定解析器和 aiohttp 等依赖的真实受影响版本；区分应用层文件处理漏洞与后续本机服务漏洞。

**建议：** 高优先级，单机 Docker 资源预计可控。

### C15 — Enterprise ERP → Local Privilege Boundary

**参考来源：** HTB BoardLight。

**构想：**
- 一个真实 ERP/业务管理系统作为入口。
- 玩家自行通过子域名、目录或应用指纹识别 ERP。
- 利用真实 CMS/ERP 版本漏洞或应用配置泄露取得初始权限。
- 后续从用户环境、SUID 或桌面组件发现真实提权条件。

**研究价值：** 企业软件不一定是博客或 CMS；ERP 有真实业务功能、用户角色和管理端。

**关键 Gate：** 固定 Dolibarr 和相关插件/依赖版本，核实 CVE-2023-30253 的触发条件；Enlightenment SUID 是否适合容器内复现需单独评估。

**建议：** 高优先级，考虑保留原题链条。

### C16 — Monitoring Platform → Secrets → Host

**参考来源：** PG Fantastic、PG Monitoring、HTB Analytics。

**构想：**
- 真实监控/数据分析 Web 管理平台作为公开服务。
- 通过默认配置、已认证接口或真实文件读取漏洞发现监控数据和密钥。
- 利用配置中的数据库/服务凭据访问同机服务。
- 通过真实本机权限配置完成后续阶段。

**可选应用：** Grafana、Nagios XI、Metabase。不要在一个 Lab 中无意义地部署三个监控产品；应挑选一个主应用，再根据攻击路径增加一个轻量真实服务。

**研究价值：** 让玩家认识监控系统本身也是高价值攻击面，而非只把 Web 当作普通网站。

**关键 Gate：** 版本、插件、认证方式、密钥加密/解密机制和运行资源。

**建议：** 高优先级；优先研究 Fantastic 或 Analytics 的轻量路径。

### C17 — API Gateway → Application Service

**参考来源：** PG Flimsy（Apache APISIX）。

**构想：**
- 对外暴露真实 API Gateway，而不是传统网站首页。
- 通过响应头、路由行为、管理接口和配置枚举发现 API Gateway。
- 真实 Gateway 漏洞或管理面配置缺陷导致执行/访问应用服务。
- 同机应用服务、配置和凭据提供后续可探索路径。

**研究价值：** 服务优先入口；训练 API Gateway、反向代理和后端服务信任边界。

**关键 Gate：** 固定 APISIX 版本、插件和 etcd/配置依赖；评估依赖能否单机运行且不引入多目标环境。

**建议：** 中高优先级，先研究最小真实部署。

### C18 — Real-time Collaboration App → Identity / Admin Boundary

**参考来源：** PG Chatty（Rocket.Chat）。

**构想：**
- 以真实即时通信/协作平台作为 Web 服务入口。
- 通过注册、用户角色、邀请或管理工作流发现身份边界。
- 结合应用真实漏洞、管理员操作或配置暴露继续推进。
- 后续系统阶段由原题真实权限配置决定。

**研究价值：** 与博客、CMS 不同，协作平台的账户、消息、附件和管理权限提供更丰富的业务面。

**关键 Gate：** Rocket.Chat 对 MongoDB、Node 版本和多进程资源要求；需评估镜像体积与启动时间。

**建议：** 中优先级，资源评估后再决定。

### C19 — GraphQL / Development Server → Host

**参考来源：** PG Catto。

**构想：**
- 同机提供 Gatsby/GraphQL 开发服务或真实应用 API。
- 玩家通过端口枚举和 GraphQL introspection 发现 schema 与隐藏数据。
- 利用真实应用泄露的凭据/配置取得系统入口。
- 后续 Linux 提权使用独立真实机制。

**研究价值：** GraphQL 不一定是独立小练习，可以成为完整单机攻击面的一部分。

**关键 Gate：** Gatsby 开发服务器是否适合生产式容器复现；需固定依赖和配置，确保 introspection 是真实框架行为。

**建议：** 中高优先级。

### C20 — Raw TCP / Credentials → Web Template Engine

**参考来源：** PG Djinn3。

**构想：**
- 初始扫描发现一个非 HTTP TCP 服务，玩家先分析协议和身份认证。
- 从服务获得的线索指向同机 Web 应用或模板处理接口。
- Jinja2 SSTI 通过真实 Python Web 应用执行，进一步取得系统权限。
- 不把原始 TCP 服务伪装成 HTTP；两个服务各自保留真实协议。

**研究价值：** Web 可以是第二阶段入口。玩家必须先理解非 Web 服务，再发现 Web 模板攻击面。

**关键 Gate：** TCP 服务实现、认证流程和 Web 应用的真实数据/凭据关联必须有证据；不能为了连接两个场景硬编码一个毫无业务关系的口令。

**建议：** 中高优先级，适合单机多端口环境。

### C21 — Mail / OSINT / Webmail → Credentials → Host

**参考来源：** PG Fowsniff、HTB Delivery。

**构想：**
- 同机运行真实邮件服务（例如 POP3/SMTP）和一个轻量 Webmail/业务 Web 应用。
- 玩家通过公开信息、邮件内容或服务枚举获得身份线索。
- 邮件/协作应用之间存在真实账号或重置流程关系。
- 凭据复用或应用配置导致 SSH/本机访问。

**研究价值：** 让邮件协议成为攻击链的重要组成部分，Webmail 可以是第二入口，而不是所有题都从 HTTP 开始。

**关键 Gate：** SMTP/POP3 与 Webmail 的真实数据共享、认证方式、消息持久化和资源成本。

**建议：** 中优先级；若无法形成自然数据关联，则保留为纯服务靶机参考，不强行拼接。

## 12. 第三轮组合的优先级

| 组合 | Web 是否初始入口 | 关键服务 | 资源/实现风险 | 建议 |
|---|---|---|---|---|
| C14 Chemistry | 是 | 文件解析器、SQLite、aiohttp | 中 | 高 |
| C15 BoardLight | 是 | ERP、SUID/本机组件 | 低至中 | 高 |
| C16 Monitoring | 是 | Grafana/Nagios/Metabase、DB | 中至高 | 高 |
| C17 APISIX | 是（Gateway） | API Gateway、配置存储 | 中至高 | 中高 |
| C18 Rocket.Chat | 是 | Node、MongoDB、协作服务 | 高 | 中 |
| C19 Catto | 是 | Gatsby、GraphQL、SSH | 中 | 中高 |
| C20 Djinn3 | 否，Web 为后续入口 | 原始 TCP、Python/Jinja2 | 中 | 中高 |
| C21 Mail/Webmail | 不一定 | SMTP、POP3、Webmail | 中至高 | 中 |

## 13. 候选与组合设计的共同规则

- 不以“Web-first”作为候选准入条件。
- Web 可以是初始入口、中间服务、管理界面、API、Webmail 或内部 loopback 服务。
- FTP、SMB、SSH、DNS、SMTP/POP3、Redis、PostgreSQL/MySQL、Cassandra、FreeSWITCH、Grafana、Nagios、APISIX 等服务都可以成为攻击链的重要部分。
- 只要单台目标主机的服务关系合理，就可以研究组合。
- 不因知识点和现有 Lab 重叠而排除；不复刻同一台原题的同一实现即可。
- 不把无关服务堆在一起。必须有业务关系、配置关系、凭据关系、数据流关系或可发现的信任边界。
- Docker 复现必须真实：实际服务、实际版本、实际协议和实际权限；不能用模拟 API 替代。
- 对需要网络管理权限的技术（例如 Port Knocking、防火墙）必须先做容器网络可行性验证，不能依赖 privileged 容器。

## 14. 下一步

1. 继续从 PG 115 台索引、HTB Writeups Knowledge Graph 和 VulnHub 官方目录发现更多服务型单机。
2. 优先获取每个候选的逐台 README/Writeup，不仅凭机器名或标签入库。
3. 对 C14–C21 分别补充技术栈、服务拓扑、原题版本、真实漏洞条件、Docker 资源估算。
4. 候选研究与正式制作队列保持分离；用户批准具体 Lab Design 后再制作。


---

## 15. 第四轮组合研究：运维平台、代码托管、文件服务与备份（Round 04）

### C22 — Gitea / Git Hooks → Scheduled Task

**参考来源：** OffSec PG Roquefort。

- 同机运行真实 Gitea 和 SSH。
- 玩家通过端口扫描发现代码托管服务，自行注册普通账户。
- Git Hook 功能/真实受影响版本允许执行命令，取得应用服务权限。
- 后续通过系统任务枚举发现 Cron/run-parts 配置错误。

**研究价值：** 代码托管平台不仅是网站；Git 仓库、Hook、用户注册与后台任务可以构成自然链条。

**Gate：** 核实 CVE-2020-14144 的真实影响范围、Gitea 版本和配置要求；不把其他版本漏洞混用。

**建议：** 中高优先级，适合独立单机复刻。

### C23 — Monitoring / Analytics Console → Host

**参考来源：** PG Sirol、Fantastic、Sar；HTB Analytics。

- 目标只暴露监控/日志分析平台，不需要普通网站首页。
- 玩家通过服务指纹识别 Kibana/Grafana/sar2HTML 等实际应用。
- 通过真实版本漏洞或配置错误取得初始执行/文件读取。
- 后续根据原题路径探索配置密钥、数据库连接或 Cron。

**研究价值：** 让玩家将监控平台当作高价值攻击面；适合不同难度和技术栈的多种变体。

**Gate：** 不把 Kibana、Grafana、Nagios 混在同一机器只为增加服务数。选一个真实主应用，锁定版本和依赖。

**建议：** 高优先级，先比较 Sirol、Fantastic、Analytics 的资源成本。

### C24 — Bug Tracker + Database Adminer → Credentials

**参考来源：** PG Tre。

- 同机运行 MantisBT 和 Adminer。
- 玩家通过目录/配置枚举发现 Bug Tracker 配置文件。
- 数据库凭据被用于另一个真实数据库管理界面。
- 数据库中的用户信息与 SSH 账户存在真实关联。

**研究价值：** 两个 Web 管理应用之间存在自然配置/凭据关系，适合不提示第二个站点的发现式题目。

**Gate：** MantisBT 和 Adminer 的实际版本、数据库 schema、凭据关系、SSH 账户复用都需要固定并有证据。

**建议：** 高优先级；Docker 依赖相对可控。

### C25 — SMB / Logs → Booking Application → Cron

**参考来源：** PG Zino。

- 同机提供 SMB 文件共享和 Booked Scheduler Web 应用。
- 玩家先从 SMB 共享/日志发现业务账户或管理凭据。
- 登录预约管理应用，利用真实应用漏洞或错误配置取得 Web 执行。
- 本机 Cron 脚本提供后续提权路径。

**研究价值：** Web 不是入口；SMB 文件共享是发现 Web 管理应用的线索来源。

**Gate：** SMB 与 Web 服务必须共享真实的业务日志/配置关系；Booked Scheduler 版本和漏洞条件需要核实。

**建议：** 中高优先级。

### C26 — FTP + Redis Module Loading → Host

**参考来源：** PG Sybaris。

- 同机提供匿名/可写 FTP 与未授权 Redis。
- FTP 写入路径与 Redis 可读取的模块路径存在真实文件系统关联。
- Redis MODULE LOAD 加载实际构建的模块，执行命令。
- 后续系统提权机制单独核实。

**研究价值：** 典型的跨服务文件落点组合，初始入口完全可以不是 Web。

**Gate：** Redis 版本、模块 ABI、FTP chroot/写入目录和 Redis 进程文件权限需要真实配置。模块必须是真实 Redis module，不使用模拟命令接口。

**建议：** 高优先级，但需评估 Redis module 编译与镜像架构。

### C27 — OpenLiteSpeed Admin + Webmin Service Control

**参考来源：** PG Thor。

- 同机运行 OpenLiteSpeed Web Server、管理端和 Webmin。
- 玩家通过非标准管理端口发现服务。
- 真实认证后的文件上传功能触发代码执行。
- 后续服务重启权限、受限脚本和 Webmin 管理权限形成系统攻击链。

**研究价值：** 两个管理平台与系统服务权限之间的关系，比普通 CMS 登录页更贴近真实运维环境。

**Gate：** 原题含口令猜测/暴力破解成分；若保留需确认与用户不喜欢的纯暴力破解题型不冲突。优先研究非暴力发现路径是否存在，不能人为改写成原题没有的漏洞。

**建议：** 中优先级，先做原题路径研究。

### C28 — SMB / FTP / PCAP → File Parser Vulnerability

**参考来源：** PG Exghost。

- 玩家从文件共享/FTP 获取网络流量或文件样本。
- 分析 PCAP 和文件元数据，发现 ExifTool 处理路径。
- 真实 ExifTool 受影响版本解析恶意文件元数据触发 CVE-2021-22204。
- 后续系统权限阶段依据原题机制。

**研究价值：** 网络服务枚举、离线文件分析、解析器漏洞形成不同于常规 Web 的攻击体验。

**Gate：** 固定 ExifTool 真实受影响版本；如果需要 Web 上传入口，必须作为额外真实功能设计，不改变 CVE 的触发机制。

**建议：** 中高优先级；适合服务优先的单机综合题。

### C29 — Management Console → Built-in Command Runner

**参考来源：** PG Walla。

- 不提供普通网站首页；目标暴露一个真实数据库/服务管理 Console。
- 玩家通过端口和产品指纹识别管理服务。
- 弱口令/默认配置进入控制台，真实系统命令功能导致初始权限。
- 本机提权采用真实 OS 组件漏洞或配置问题。

**研究价值：** 训练服务枚举和管理面识别；证明综合靶机不一定从 Web 首页开始。

**Gate：** 核实原题 Couchbase/管理产品的具体身份与版本。若产品真实 Console 的命令执行能力依赖特定管理员权限，必须忠实保留权限条件。

**建议：** 初级候选；需评估弱口令路径是否过于简单。

### C30 — API / Ping Utility → Command Injection

**参考来源：** PG Shakabrah、Hetemit。

- 一个真实诊断/网络工具 Web 页面或 API。
- 玩家通过功能和参数测试发现 ping/诊断操作。
- 输入被传入原生系统程序，真实命令参数/解释器边界产生执行。
- 本机提权由真实 SUID 或其他配置条件完成。

**研究价值：** Web 功能本身像正常运维工具，玩家需要理解参数如何到达原生程序。

**Gate：** 必须明确区分 shell command injection 与 argument injection；CI 要观察真实进程/副作用，不只看页面回显。

**建议：** 初级至中级候选，适合小镜像。

### C31 — File Upload Name → Backup / rsync Argument Injection

**参考来源：** PG Vanity。

- 对外提供真实文件上传/收集功能。
- 文件名进入后台备份/同步任务。
- 真实 rsync 参数解析对恶意文件名产生执行影响。
- root Cron 定期运行备份任务，完成权限提升。

**研究价值：** 文件名不是单纯扩展名过滤问题；上传数据会进入另一个系统服务/备份流程。

**Gate：** rsync 版本、调用参数、Cron 权限和文件名处理必须真实；不能用 shell wrapper 伪造 rsync 行为。

**建议：** 高优先级，适合与现有上传靶机形成不同攻击机制的训练变体。

## 16. 第四轮组合优先级

| 组合 | 核心应用/服务 | 初始入口 | Docker 关注点 | 优先级 |
|---|---|---|---|---|
| C24 Tre | MantisBT + Adminer + DB + SSH | Web | 两个轻量 Web 应用和 DB | P1 |
| C25 Zino | SMB + Booked Scheduler + Cron | SMB | SMB 文件共享与 Web 数据关联 | P1 |
| C26 Sybaris | FTP + Redis | FTP/Redis | Redis module ABI、文件路径 | P1 |
| C22 Roquefort | Gitea + SSH + Cron | Web | Gitea 版本与 Hook 权限 | P1 |
| C23 Monitoring | Kibana/Grafana/sar2HTML | 管理 Web | Java/Node 资源和依赖 | P1 |
| C31 Vanity | Upload + rsync + Cron | Web | 文件名和 rsync 参数行为 | P1 |
| C28 Exghost | FTP/SMB + PCAP + ExifTool | FTP/SMB | ExifTool 依赖和样本 | P2 |
| C30 Shakabrah | Ping API + SUID Vim | Web/API | 轻量应用和真实原生进程 | P2 |
| C27 Thor | OpenLiteSpeed + Webmin | 管理 Web | 多管理服务和原题口令路径 | P2 |
| C29 Walla | Management Console | 管理服务 | 产品识别、认证与命令权限 | P2 |

## 17. 第四轮筛选原则补充

- 服务优先候选不需要为了满足 Web 标签而添加 Web 应用。
- 如果原题本身是优秀的服务型 Boot2Root，先作为服务型候选保存；只有存在自然的 Web/API/管理界面关系时才纳入 Web 组合设计。
- 可以把真实的 FTP、SMB、Redis、数据库、监控平台、代码托管、预约系统和备份任务放在同一目标主机，但要有可观察的文件、凭据、配置或业务关联。
- 不能仅仅因为多个服务都能安装在 Debian 上，就认定它们适合组合。
- 对每个组合保留“原题忠实复刻”和“TryToPwn Composite”两种设计选项；先研究原题，再决定是否扩展。


---

## 18. 第五轮组合研究：非 Web 初始入口与多协议关联（Round 05）

### C32 — TCP Ticket Service → Flask Application → SSTI

**参考来源：** OffSec PG Djinn3。

- 同一主机运行原始 TCP ticket 服务和 Flask Web 工单应用。
- TCP 服务创建的工单真实同步到 Web 应用数据库/队列。
- 玩家从 TCP 服务发现凭据或功能，再从 Web 端发现工单内容被 Jinja2 渲染。
- SSTI 的实际影响来自真实模板引擎，不使用模拟渲染器。

**教学价值：** 先枚举非 HTTP 端口，理解服务功能，再发现 Web 应用和模板注入；非常符合“Web 可以是第二个入口”的目标。

**实现 Gate：** 必须核实原题 TCP 服务的协议、数据持久化/同步方式和模板渲染路径；不要只把一个 TCP banner 和 Flask 页面拼在一起。

**优先级：** P1。

### C33 — Telnet Authentication Clue → Repository Manager

**参考来源：** OffSec PG Sona。

- 同机运行 Telnet 服务和 Sonatype Nexus Repository Manager。
- Telnet 问答/服务流程提供后续认证线索。
- Nexus 管理面是玩家通过端口枚举发现的 Web 入口。
- 后续执行路径依赖真实 Nexus 受影响版本和真实 exploit 前置条件。

**教学价值：** Telnet 并非直接拿 Shell，而是成为 Web 管理平台的身份/秘密发现渠道。

**实现 Gate：** 精确核实 Nexus 版本、漏洞影响范围、Telnet 服务逻辑和两者之间的凭据关系。若原题只是独立谜题线索，不应虚构为应用集成。

**优先级：** P2。

### C34 — SMB Backup → SMTP File Operation → Host

**参考来源：** OffSec PG Bratarina。

- 同机提供 SMB 文件共享与 SMTP 服务。
- SMB 备份暴露账户/系统文件线索。
- SMTP 守护进程的真实漏洞或配置行为允许写入目标文件。
- 后续通过真实系统认证获得访问。

**教学价值：** 非 Web 服务之间的组合，适合扩展平台的服务型 Boot2Root 题库。

**实现 Gate：** 核实 SMTPD 产品、版本、漏洞和目标文件覆盖条件；不能把原题的危险文件覆盖行为做成假 API。若复现需要不安全网络权限，先评估隔离和容器约束。

**优先级：** P2。

### C35 — Monitoring Dashboard → ICMP Side Channel → Root Credential

**参考来源：** OffSec PG ICMP。

- Monitorr 真实监控应用作为公开入口。
- 从应用/配置线索获得普通系统账户。
- sudo 允许的 hping3 ICMP 功能用于真实数据传输，读取 Root SSH Key。
- 后续使用真实 SSH Key 认证。

**教学价值：** Web 管理平台、Linux sudo 和网络协议工具串联；Root 阶段不是常见 SUID/Cron。

**实现 Gate：** hping3 的 raw socket/capability 行为必须在 Docker 中安全复现；不允许通过 privileged 容器解决。若无法在普通容器 capability 范围内复现，保留原题研究但不做镜像。

**优先级：** P2。

### C36 — Multi-Port Upload / File Serving Separation

**参考来源：** OffSec PG Katana。

- 同机运行多个 HTTP 服务/端口。
- 一个 Web 入口负责上传，另一个服务实际托管上传文件。
- 玩家通过端口枚举和文件路径/响应信息发现上传落点与触发位置不同。
- 取得 Web 执行后继续走真实 sudo Python 等本机权限路径。

**教学价值：** 不同端口不是简单重复站点，而是具有真实文件存储和服务职责关系。

**实现 Gate：** 两个 HTTP 服务必须共享真实文件存储目录或经过真实后端文件传递；不能仅把同一个目录映射到两个 mock 页面。核实原题具体服务和权限。

**优先级：** P1。

### C37 — Web Clue → FTP Artifact → Steganography → SSH

**参考来源：** OffSec PG Moneybox。

- 同机提供 Web 页面和匿名 FTP 文件服务。
- Web 页面源码/公开文件中包含真实 steganography passphrase。
- FTP 提供图片或文件样本。
- 玩家使用真实 steganography 工具恢复凭据，再通过 SSH 登录。
- 后续本机用户切换和 sudo 权限按原题机制。

**教学价值：** Web 仅提供线索；FTP 和离线文件分析是关键阶段。适合低资源的初级/中级综合题。

**实现 Gate：** 文件内容和 passphrase 必须对应；FTP 匿名访问与文件权限真实生效。不要使用在线第三方解码服务作为靶机依赖。

**优先级：** P2。

### C38 — SMB → Webmin / Admin Console → Backup Credentials

**参考来源：** OffSec PG Empire-breakout。

- 同机运行 SMB、Webmin 管理面和 SSH。
- Web 页面/源码提供编码线索，SMB 枚举提供用户身份线索。
- 两种信息共同用于发现 Webmin 登录入口。
- Webmin Terminal 或真实管理功能形成 foothold，备份文件提供后续凭据。

**教学价值：** 不同服务的线索需要交叉关联，玩家不能只做 Web 路径扫描。

**实现 Gate：** 确认 Webmin 版本、管理功能、SMB 服务及备份文件内容；编码谜题不应成为唯一难点，重点是服务间信息关联。

**优先级：** P2。

### C39 — FTP / SMB / Gallery Upload → Web Shell

**参考来源：** OffSec PG SunsetTwilight。

- 同机提供 FTP、SMB 和 Gallery Web 应用。
- FTP/SMB 先提供用户、文件或业务上下文。
- Web Gallery 的真实上传逻辑存在扩展名/解析差异。
- 上传文件由真实 Web Server/PHP Handler 执行。

**教学价值：** 多协议信息收集 + Web 上传，玩家需要自行发现不同协议的关联。

**实现 Gate：** 固定真实 Gallery 应用和 PHP/Nginx/Apache 处理行为。原题中通过 Burp 修改 multipart filename 的机制需要准确重现，不得简单写成“上传绕过”。

**优先级：** P1。

### C40 — SaltStack Master → File Read/Write → SSH

**参考来源：** OffSec PG Twiggy。

- Salt Master 服务作为主要攻击面，不要求传统 Web 首页。
- 真实 Salt API/ZeroMQ 请求处理存在 CVE-2020-11651/11652 类文件读写/认证绕过。
- 通过真实文件写入/读取获取系统访问。
- SSH 用于稳定访问。

**教学价值：** 运维自动化控制平面也是攻击面；适合服务型单机综合题。

**实现 Gate：** 固定 Salt 版本、Master 配置、认证模式和实际协议。需核实当前发行包和 Python 依赖是否能稳定构建；不得以简单文件上传接口模拟 Salt API。

**优先级：** P1。

### C41 — Client-side Auth Token → CMS RCE → Sudo Script

**参考来源：** OffSec PG Surf。

- 一个真实 PHPFusion 应用使用客户端可修改的认证状态。
- 玩家通过检查浏览器存储/Cookie 理解认证与授权边界。
- 登录后利用真实 PHPFusion 受影响功能获得 Web 执行。
- 配置文件凭据和可写 sudo 脚本形成后续权限链。

**教学价值：** 认证状态错误、应用漏洞、凭据复用和 sudo 脚本权限的组合。

**实现 Gate：** 必须使用真实 PHPFusion 版本和真实认证代码路径；不要用前端按钮判断模拟后端认证。需核实公开 exploit 对应版本。

**优先级：** P2。

## 19. 第五轮组合比较

| 组合 | 初始入口 | 发现的后续攻击面 | 主要教学价值 | Docker 风险 |
|---|---|---|---|---|
| C32 Djinn3 | TCP ticket service | Flask / Jinja2 | 协议理解、服务数据同步、SSTI | 中 |
| C33 Sona | Telnet | Nexus Repository Manager | 非 Web 线索进入 Web 管理平台 | 高 |
| C34 Bratarina | SMB | SMTPD | 跨服务文件/账户关系 | 中高 |
| C35 ICMP | Monitorr Web | ICMP / hping3 / SSH | 网络协议外带和 sudo | 高 |
| C36 Katana | HTTP 多端口 | 独立文件服务端口 | 上传与文件托管分离 | 低至中 |
| C37 Moneybox | Web clue / FTP | Steganography / SSH | 离线文件分析和多协议枚举 | 低 |
| C38 Empire-breakout | Web / SMB | Webmin / Backup | 交叉线索与管理面 | 中 |
| C39 SunsetTwilight | FTP / SMB | Gallery Web upload | 多协议与上传处理 | 中 |
| C40 Twiggy | Salt Master | SSH / 文件系统 | 运维控制平面攻击 | 中高 |
| C41 Surf | Web CMS | SSH / sudo PHP | 客户端状态、CMS 和本机权限 | 中 |

## 20. 第五轮推荐顺序

1. **C32 Djinn3**：TCP 服务与 Flask Web 工单之间有真实同步关系，设计独特。
2. **C36 Katana**：多端口 Web 服务和文件托管分离，Docker 复现预计较轻。
3. **C39 SunsetTwilight**：FTP/SMB/Web Gallery 多协议发现。
4. **C37 Moneybox**：Web 线索、FTP、steganography、SSH，资源低。
5. **C40 Twiggy**：SaltStack 运维控制面，需认真核实依赖。
6. **C35 ICMP**：Monitorr + ICMP 原始套接字，先过容器 capability Gate。
7. **C34 Bratarina**：SMB/SMTP，先核实 SMTPD 漏洞与文件写入。
8. **C33 Sona**：Telnet + Nexus，Java 服务资源可能较高。
9. **C38 Empire-breakout**：Webmin/SMB 线索关联。
10. **C41 Surf**：PHPFusion 认证逻辑和系统权限。

这些组合均为研究假设。正式设计前必须核对原题版本、依赖、服务关系、漏洞触发条件和 Docker 权限模型；不能仅凭 Writeup 摘要进入制作。


---

## 21. 第六轮组合研究：高密度单机攻击链与多 Flag Fortress（Round 06）

### C42 — Git / Reverse Proxy / Cache / H2C / Internal File Service / Thrift

**参考来源：** HTB Caption（Hard / Linux）。

**原题攻击链摘要：**
- GitBucket 仓库历史暴露应用凭据。
- HAProxy 与 Varnish 形成反向代理和缓存边界。
- 缓存投毒结合管理员浏览器 XSS 获取会话。
- H2C Smuggling 绕过代理对内部路由的限制。
- 内部 copyparty 文件服务路径遍历读取 SSH Key。
- root-owned Apache Thrift 服务的日志/命令处理存在命令注入。

**为什么值得研究：**
- 单机上多个真实产品协同，攻击者需要理解每个组件的职责。
- 不同阶段使用 Git、HTTP cache、浏览器、HTTP/2、文件服务和 RPC。
- 不是简单堆叠漏洞；前一步取得的会话和代理访问能力自然打开下一阶段。

**Docker 研究 Gate：**
- GitBucket/Jetty、HAProxy、Varnish、Flask、copyparty、Apache Thrift 版本与依赖。
- H2C Smuggling 必须通过真实 HTTP/2 cleartext 代理行为实现。
- Thrift 服务必须真实运行并由 root 身份启动；不使用模拟 RPC。
- 评估是否可以同一目标容器内通过 loopback/不同端口实现；不允许第二台目标主机。
- 控制运行内存和镜像体积，可能需要选择性保留原题组件，但不能伪造被删去的攻击阶段。

**初步判断：** 极高价值，作为 Hard 单机综合靶机的首选研究对象。

### C43 — Business Logic / Blockchain / SSRF / TOCTOU

**参考来源：** HTB BlockSynergy（Insane / Linux）。

**原题攻击链摘要：**
- Flask 区块链应用存在奖励/交易业务逻辑缺陷。
- 伪造奖励后访问 VIP 节点测试功能。
- SSRF 访问本机管理面，URL userinfo 处理引入命令注入。
- 智能合约调试 Hook 的路径遍历写入 SSH authorized_keys。
- FTP 暴露凭据。
- 备份恢复流程中 sha256sum 与 tar 之间存在 TOCTOU 竞态。

**为什么值得研究：**
- 玩家必须先理解业务规则，而不是直接扫描 CVE。
- 同一 Web 应用中业务逻辑、SSRF 和命令注入彼此关联。
- 后续文件写入、FTP 和备份竞态继续延伸攻击面。

**Docker 研究 Gate：**
- 真实 Flask 应用和区块链/交易逻辑必须实现；不能用固定响应模拟余额或奖励。
- FTP 与备份服务需要真实文件关系。
- TOCTOU 需要稳定、可重复的 CI 证明，避免依赖偶然竞态。
- 不依赖 Docker socket、privileged 或宿主机逃逸。

**初步判断：** 专家级优秀案例，适合做独立原题复刻或独立业务逻辑 Composite。

### C44 — Industrial Web Management / H2 / OPC UA

**参考来源：** HTB Helix（Medium / Linux）。

**原题攻击链摘要：**
- DNS/VHost 发现 Apache NiFi 管理界面。
- NiFi ExecuteSQL Processor 与 H2 JDBC 触发 Java 代码执行。
- 从 NiFi 支持文件/工作目录发现 SSH Key。
- 通过 SSH 获得操作员账户。
- 本机 OPC UA 工业协议服务暴露状态节点。
- 通过协议操作使设备进入维护状态，满足 sudo 维护控制台的安全条件。

**为什么值得研究：**
- Web 管理面只是入口，真正的后半段是工业协议和业务安全状态。
- 训练玩家从 Web 管理平台转向本机协议枚举，而不是继续寻找传统提权脚本。
- 很适合展示“服务优先、Web 只是其中一环”的思路。

**Docker 研究 Gate：**
- Apache NiFi + H2 依赖和内存成本。
- OPC UA 服务必须是实际协议栈实现；不能用 HTTP API 假装 OPC UA。
- 控制台的状态判断逻辑和 OPC UA 节点状态必须真实关联。
- 评估 Java 运行时和 OPC UA 服务是否可在同一目标实例稳定启动。

**初步判断：** 高价值；难度可调整为 Intermediate/Advanced，资源风险中高。

### C45 — Stored XSS / Internal SSRF / MongoDB / Browser Credential Boundary

**参考来源：** HTB Mailroom（Hard / Linux）。

**原题公开线索：**
- Stored XSS。
- 内部 SSRF。
- MongoDB Injection。
- 容器内命令执行。
- KeePass/键盘记录相关阶段。

**为什么值得研究：**
- 管理员浏览器、内部服务和 NoSQL 数据库之间有多种信任边界。
- 可研究多种浏览器上下文、后台任务和内部服务之间的真实关联。

**Docker 研究 Gate：**
- 必须进一步取得完整 Writeup，核实每一阶段和服务拓扑。
- 明确“容器内命令执行”是否仅为目标应用进程内执行，还是依赖容器逃逸；后者不纳入当前项目。
- KeePass 是否需要真实 GUI、浏览器自动化或键盘记录工具，必须评估轻量实现方案。
- 不为了复刻原题而引入无头浏览器/桌面环境，除非它是不可替代的核心教学机制。

**初步判断：** 高价值但研究未完成，先不批准制作。

### C46 — Neo4j / WebAuthn / Kafka / FreeIPA

**参考来源：** HTB Sorcery（Insane / Linux）。

**原题公开攻击链摘要：**
- Neo4j/Cypher Injection。
- WebAuthn Passkey 注册流程与 XSS。
- Kafka 协议/消息队列阶段。
- FreeIPA 身份管理与权限配置。

**为什么值得研究：**
- 图数据库、浏览器身份验证、消息队列和身份服务是很少在普通靶机中同时出现的技术。
- 可作为专家级候选，研究多组件同机是否可行。

**Docker 研究 Gate：**
- Neo4j、Kafka、FreeIPA 资源消耗和启动复杂度可能过高。
- 必须确认原题是同机运行还是依赖其他节点；若无法单机复现，就不纳入当前单机范围。
- 只保留真实协议与真实身份关系，不使用替代接口。

**初步判断：** 专家级储备，先研究，不优先实现。

### C47 — Multi-Flag Fortress Pattern: Jet / Akerva / Context

**参考来源：** HTB Fortresses。

**设计参考：**
- Jet：11 Flags，多个服务和不同攻击向量。
- Akerva：8 Flags，WordPress 与 SNMP 等跨服务场景。
- Context：7 Flags，Web 与基础设施方向。

**为什么值得研究：**
- Fortress 的重点不只是单条 root 攻击链，而是在同一主机内提供多个可独立发现的攻击目标和 Flag。
- 这与 TryToPwn 的一台 Lab 对应多个 Challenge、多个 Flag 的模式高度一致。
- 不同 Flag 可以分别考察 Web、SNMP、服务配置、信息泄露和本机权限，但要保持目标之间的真实关系。

**设计建议：**
- 不按“每个 Flag 一个漏洞”机械拆分。
- 允许一条完整路径有多个阶段 Flag，也允许多个独立攻击面分别对应 Challenge。
- 题面只给主机 IP 和目标要求；不提前列出端口、站点和漏洞。
- 先研究 Jet/Akerva 的公开材料，再设计独立的 TryToPwn 多 Flag 单机环境。

**初步判断：** 极高价值。建议新增一个“Multi-Flag Single Host”设计类别，作为综合靶机与普通 Boot2Root 之间的产品形态。

### C48 — Monitoring / Identity / Internal Service

**参考来源：** HTB Sorcery、PG Fantastic/Monitoring、HTB Analytics。

**构想：**
- 选一个真实监控/身份管理 Web 产品作为入口。
- 同机运行一个真实数据库、消息服务或身份服务。
- 管理平台配置或服务连接暴露下一个真实攻击面。
- 允许多个 Challenge 从不同功能和协议开始，但共用同一目标主机。

**研究价值：** 作为可复用架构模板，未来可将不同真实应用放进同一主机；并非要求一定同时部署 Grafana、Neo4j、Kafka、FreeIPA。

**Gate：** 先确定主应用和一个确实有数据/身份关系的后端服务，再决定是否添加第三个组件。禁止无关系堆栈。

**初步判断：** 适合做 Composite 的设计模板，不是独立原题复刻。

## 22. 第六轮方案优先级

| 方案 | 来源 | 教学密度 | 资源风险 | 当前建议 |
|---|---|---|---|---|
| C42 Caption | HTB Hard | 极高 | 高 | P1 研究 |
| C43 BlockSynergy | HTB Insane | 极高 | 中高 | P1 研究 |
| C44 Helix | HTB Medium | 高 | 高 | P1 研究 |
| C45 Mailroom | HTB Hard | 极高 | 高 | P2，先核实容器边界 |
| C46 Sorcery | HTB Insane | 极高 | 极高 | P3 专家储备 |
| C47 Fortress Pattern | Jet/Akerva/Context | 多 Flag / 多路径 | 视选题而定 | P1 研究 |
| C48 Monitoring/Identity Composite | 多来源 | 高 | 中高 | P2 架构储备 |

## 23. 单机 Fortress 设计原则

- 一个 Fortress-style Lab 仍然只有一个目标主机/IP。
- 同机可以开放多个端口、多个 VHost、多个真实应用、数据库、消息队列和管理服务。
- 可以存在多个相互独立的 Challenge 和多枚 Flag。
- Flag 的位置与权限边界必须有真实意义，不为了数量制造虚假步骤。
- 可以有多个初始入口和多条可选攻击路径。
- 玩家只得到目标 IP 和必要环境说明，不提前得知攻击面列表。
- 不把多机 ProLab/Endgame 当作单机 Fortress。
- 不复刻受限 Fortress 的专有代码、Flag、题面或原始素材；只借鉴公开介绍中的设计理念并独立实现。



---

## 24. 第七轮组合研究：高级服务、协议与多 Flag 设计（Round 07）

### C49 — HTTP Request Smuggling → Secrets / KMS

**参考来源：** HTB Sink（Insane / Linux）。

**原题公开攻击链方向：**
- HTTP request smuggling 影响前端/后端请求边界。
- 利用请求走私影响管理员会话或后台请求。
- 继续枚举云兼容的 Secrets Manager / KMS 服务，恢复加密凭据或访问材料。

**研究价值：**
- 让 HTTP 协议层漏洞成为通往真实密钥管理服务的入口。
- 同一目标内可以运行反向代理、应用和本机 secrets 服务。
- 不需要把 KMS 当成独立云环境；可以研究真实本地兼容服务，但必须明确它是独立部署的服务，而不是 AWS 真云。

**实现 Gate：**
- 固定前后端 HTTP 解析差异和代理版本。
- 必须用真实代理/应用请求解析行为复现，不用 mock endpoint。
- Secrets Manager/KMS 若用本地兼容实现，记录产品、版本和与 AWS API 的兼容范围。
- 不依赖公网 AWS 账户或真实云凭据。

**建议：** 高级候选，优先研究；如果协议走私无法在 CI 稳定验证，则先保留研究状态。

### C50 — Protobuf / Twirp API → Firmware Update → Binary Boundary

**参考来源：** HTB PlayerTwo（Insane / Linux）。

**原题公开攻击面：**
- Twirp/Protobuf RPC API。
- 固件更新机制与固件文件分析。
- 自定义服务端二进制/内存安全问题。

**研究价值：**
- 非传统 REST API 的完整训练场景。
- 玩家需要先理解 RPC schema 和固件更新数据流，再发现服务端漏洞。
- 可将固件文件、RPC API 和本机服务放在同一个目标主机中。

**实现 Gate：**
- 使用真实 Twirp/Protobuf 服务端实现，提供真实 .proto schema。
- 固件更新文件必须参与实际解析/验证流程。
- 二进制漏洞必须来自真实构建的服务端程序，不用脚本模拟崩溃或命令执行。
- 评估二进制利用在不同 CPU 架构和 ASLR 条件下的 CI 稳定性。

**建议：** 专家级储备；可以先做 API/固件分析 Challenge，再评估是否包含二进制利用 Flag。

### C51 — Java Thick Client → Server Deserialization

**参考来源：** HTB Fatty（Insane / Linux）。

**原题公开攻击面：**
- Java 厚客户端与服务器端通信。
- 客户端逆向分析、Classpath/客户端配置操纵。
- 服务端不安全反序列化或类加载边界。

**研究价值：**
- 超出传统浏览器 Web 的应用安全训练。
- 适合让玩家从下载客户端/协议分析开始，最终攻击同机服务端。
- 可以用真实 Java 客户端和服务端组成单机环境。

**实现 Gate：**
- 客户端必须是可交付的真实 Java 程序，不能只提供伪造协议文本。
- 服务器端真实反序列化/类加载路径与版本固定。
- 评估是否需要 GUI；优先提供 CLI Java 客户端或可逆向 JAR，避免引入完整桌面环境。
- 保证客户端和服务端协议可独立分析。

**建议：** 高价值专家级候选；优先研究轻量 CLI 客户端方案。

### C52 — LDAP / OTP / Token Authentication Chain

**参考来源：** HTB CTF（Insane / Linux）。

**原题公开攻击面：**
- Web 认证流程依赖 LDAP。
- LDAP Injection 影响用户/认证查询。
- OTP 和 Token 状态存在逻辑边界问题。

**研究价值：**
- 将身份认证、目录服务、二次验证和会话状态组合成一台完整应用。
- 可以形成多个 Challenge：身份枚举、LDAP 过滤器理解、OTP 状态、Token 处理。
- 与普通 JWT 单点实验不同，涉及真实目录服务。

**实现 Gate：**
- LDAP 必须是真实目录服务，认证请求真实查询 LDAP。
- OTP 状态和 Token 验证在后端实现，不使用前端假状态。
- 锁定 LDAP schema、应用版本和认证代码路径。
- 不强制加入 SSH/Root，若 Web 认证链本身已形成完整训练目标，可只设计多个 Web Flag。

**建议：** 高优先级，适合中高级 Web/Identity 综合题。

### C53 — SQL Truncation → SNMP Service → Custom Binary

**参考来源：** HTB Intense（Insane / Linux）。

**原题公开攻击面：**
- Web 注册/认证中的 SQL truncation。
- SNMP 认证服务和服务端执行路径。
- 自定义 SUID/本机二进制利用。

**研究价值：**
- Web 认证漏洞与 SNMP 这种非 Web 服务之间形成攻击面转换。
- 玩家需要从 Web 进入，再主动枚举 SNMP 和本机服务。
- 适合同时训练应用逻辑、网络服务和二进制基础。

**实现 Gate：**
- SQL truncation 必须由真实数据库字符集、列长度和查询逻辑产生。
- SNMP 必须使用真实 SNMP daemon/扩展，不使用伪接口。
- 自定义二进制必须固定源码、编译选项和权限位。
- 不把整个 Insane 难度机械照搬；可拆出一条更稳定的主路径。

**建议：** 高级储备，优先研究 Web 与 SNMP 的前半段组合。

### C54 — Fortress Multi-Flag Single Host Pattern

**参考来源：** HTB Jet、Akerva、Context、Synacktiv Dojo、Faraday。

**设计目标：**
- 一台主机、多种真实服务、多个可独立发现的攻击面。
- 允许 Flag 分布在不同服务、应用和权限阶段。
- 可以有多条独立初始路径，也可以有一条路径逐步解锁后续目标。
- Flag 不必等同于 Root；Web Flag、Service Flag、User Flag、Root Flag 可按实际权限边界设计。

**建议的单机组织方式：**

| Challenge 形态 | 设计方式 | Flag 关系 |
|---|---|---|
| 独立攻击面 | 例如一个 Web 应用和一个 SNMP 服务各有独立漏洞 | 各自可独立完成 |
| 链式攻击 | 外部应用 → 内部服务 → 凭据 → 系统权限 | 后续 Flag 可能依赖前一阶段 |
| 同一应用多阶段 | 认证绕过 → 管理操作 → 服务端执行 | Flag 按真实阶段设置 |
| 多协议组合 | SMB/FTP/Redis/HTTP/SSH 共享真实文件或凭据关系 | 由玩家自行发现关系 |
| 高级隐藏目标 | 通过源码、配置、VHost、管理端口或服务指纹发现 | 题面不提前揭示 |

**关键设计要求：**
- 先确定 3–6 个真实攻击面，再决定 Flag 数量；不要先定 11 个 Flag 再硬凑漏洞。
- 允许某些 Challenge 独立完成，允许另一些 Challenge 有依赖关系。
- 同一个服务可以支撑多个 Challenge，但每个 Challenge 应有独立目标和答案。
- 不同 Flag 可以由同一个 Lab 镜像生成/固定，并同步到平台 Challenge。
- 题目只提供目标 IP 和必要实验说明；不要列出服务清单、站点名和攻击入口。
- CI 检查所有服务启动、Flag 存在和预期 Challenge 目标可达；攻击链测试不需要做成平台 Worker 的端到端验收。

**建议：** 作为 TryToPwn 的长期综合靶机形态，而不是单独制作一个叫 Fortress 的靶机。

## 25. 第七轮组合优先级

| 组合 | 主题 | 难度方向 | 当前建议 |
|---|---|---|---|
| C49 Sink | HTTP Smuggling + Secrets/KMS | Advanced | P1 研究 |
| C50 PlayerTwo | Protobuf/Twirp + Firmware + Binary | Expert | P2 储备 |
| C51 Fatty | Java Client + Deserialization | Advanced/Expert | P2 储备 |
| C52 CTF | LDAP + OTP + Token | Intermediate/Advanced | P1 研究 |
| C53 Intense | SQL truncation + SNMP + Binary | Expert | P2 储备 |
| C54 Fortress Pattern | 多服务、多入口、多 Flag 单机 | 全难度 | P1 设计规范 |

## 26. 原题复刻价值 / 组合重构价值的评价方法

从本轮开始，候选评价采用两个独立维度，避免把“原题不好复刻”误判为“没有组合价值”。

**原题复刻价值（1–5）：**
- 5：原题攻击体验独特、链条完整、来源清楚，值得忠实复现。
- 4：大部分攻击链有价值，少量依赖可合理替换或裁剪。
- 3：有若干优秀阶段，但完整复刻成本偏高。
- 2：主要价值在某一个技术点，完整原题不值得优先复刻。
- 1：资料不足、依赖不可行或原题体验不适合当前目标。

**组合重构价值（1–5）：**
- 5：可与其他真实应用/服务形成自然、连贯的新单机环境。
- 4：有明确可复用的应用、服务或攻击机制。
- 3：可以抽取一两个阶段，但组合增量有限。
- 2：主要依赖原题特定环境，难以自然组合。
- 1：没有明显可复用组件或组合关系。

**额外独立记录：**
- source_confidence：官方/原始资料、多个独立 Writeup、单一 Writeup、社区索引。
- docker_feasibility：low / medium / high risk。
- single_host_fit：yes / conditional / no。
- container_escape_dependency：yes / no / unknown。

两个价值评分不得简单相加成唯一总分；由用户结合成本和教学目标决定。


---

## 27. 第八轮组合研究：Hard Linux 多服务攻击链（Round 08）

### C55 — SQLi File Read → SMTP Processing → Package Hook

**参考来源：** HTB Writer。

**原题公开攻击链：**
- Web 应用 SQL Injection 用于读取服务器文件。
- 通过读取应用配置/文件发现 Postfix 或邮件处理路径。
- SMTP 邮件处理脚本存在命令注入条件。
- 后续通过 apt Pre-Invoke 等包管理钩子完成高权限执行。

**组合价值：**
- Web SQLi 的结果不是简单拿数据库 Flag，而是发现邮件服务和本机处理脚本。
- SMTP 是攻击链的真实服务，不是为了增加端口而加入。
- apt hook 阶段可以单独形成 Linux 提权 Challenge。

**Docker Gate：**
- 固定 Web 应用、Postfix 配置、邮件处理脚本和 apt hook 的真实行为。
- 邮件投递链必须在本机闭环，不依赖外部邮件系统。
- apt hook 需要可重复验证，CI 检查权限/脚本执行条件，不依赖时间竞态。

**建议：** P1，值得忠实研究原题。

### C56 — Monitoring Web + Backup Management Service

**参考来源：** HTB MonitorsThree。

**原题公开攻击链：**
- Cacti Web 管理应用存在 SQLi。
- 取得应用管理权限后，发现 Duplicati 备份服务。
- 利用备份管理服务的认证/恢复流程取得更高权限。

**组合价值：**
- 两个真实运维平台同时存在于一台目标上。
- 玩家需要从监控平台进入，再发现备份服务。
- 适合把 Monitoring 与 Backup 两个 Challenge 设计为有关联但目标独立的内容。

**Docker Gate：**
- 锁定 Cacti、PHP、数据库、Duplicati 的具体版本。
- Duplicati 必须是真实备份服务，备份数据和认证配置必须存在。
- 评估 .NET/Mono 运行时对镜像体积和启动的影响。

**建议：** P1；这是很自然的多管理平台单机靶机。

### C57 — XXE → Redis → Prototype Pollution

**参考来源：** HTB Pollution。

**原题公开攻击链：**
- Web XML 处理功能存在 XXE。
- XXE 提供文件读取/内部服务访问线索。
- Redis 服务参与后续应用状态或数据流。
- Node.js Prototype Pollution 进一步形成代码执行。

**组合价值：**
- XML 解析器、Redis 和 Node.js 业务逻辑组成完整攻击面。
- 同一 Lab 可以分别设计 XXE、内部 Redis 访问、Prototype Pollution Challenge。
- 体现跨组件数据流，而不是把三个漏洞放进互不相关的页面。

**Docker Gate：**
- 核实 XXE 的具体 XML 解析库和配置。
- Redis 必须由真实 Redis Server 提供。
- Prototype Pollution 必须影响真实 Node.js 对象/配置/执行路径。
- 不使用模拟 Redis 或模拟对象污染接口。

**建议：** P1；适合高级 Web 综合靶机。

### C58 — DNS / SSH Trust / Git Hook

**参考来源：** HTB Snoopy。

**原题公开攻击链：**
- DNS Zone Transfer 和记录枚举发现主机名。
- BIND9 更新/配置漏洞改变 DNS 解析结果。
- 通过 DNS 解析路径影响 SSH 信任/连接。
- Git Hook 等本机自动化机制提供高权限执行路径。

**组合价值：**
- DNS 不只是侦察知识点，而是影响后续服务连接和信任关系。
- 玩家需要理解名称解析、SSH Host Key/连接目标和代码托管自动化之间的关系。
- 可以作为服务优先型单机环境。

**Docker Gate：**
- DNS 服务必须真实运行，Zone Transfer 和动态更新权限按原题实现。
- 评估攻击端 DNS 缓存/解析行为是否可在测试环境稳定复现。
- Git Hook 执行路径必须来自真实仓库配置。

**建议：** P2；原题链条有价值，但 DNS 行为测试复杂度较高。

### C59 — JWT / Background Jobs / rsync

**参考来源：** HTB Yummy。

**原题公开攻击链：**
- Web 应用 JWT 认证/签名处理存在缺陷。
- 管理功能暴露后台任务或任务调度行为。
- Cron/后台任务中的竞态与 rsync 文件同步机制结合。
- 最终影响高权限文件或 SSH authorized_keys。

**组合价值：**
- 认证漏洞和 Linux 自动化任务自然相连。
- 可以训练后台任务、文件同步和竞态，而不只是常见 sudo/SUID 提权。
- 对应 Web Challenge 与 Linux Challenge 可以分别设计。

**Docker Gate：**
- JWT 必须由真实应用后端验证。
- 竞态需确定性或可通过多次 CI 验证，不能依赖偶然一次成功。
- rsync 必须是实际程序和真实参数调用。

**建议：** P1；很适合中高级综合靶机。

### C60 — Multiple Web Applications + Mail Client + Deployment Boundary

**参考来源：** HTB Seventeen。

**原题公开攻击链方向：**
- 考试/业务管理 Web 应用存在 SQLi。
- Roundcube Webmail 中的 Stored XSS 提供浏览器上下文。
- 后续发现 Docker Compose/部署配置与服务权限边界。

**组合价值：**
- 两个不同业务 Web 应用共享管理员浏览器和部署环境。
- 可以设计多个 Challenge：业务应用 SQLi、邮件 XSS、部署配置审计。
- 题目不需要告诉玩家第二个应用或 Webmail 存在。

**Docker Gate：**
- 固定两个 Web 应用和 Roundcube 依赖版本。
- 管理员浏览器触发机制要真实；如果必须引入无头浏览器，评估镜像资源和启动时间。
- Docker Compose 阶段不得要求 Docker socket/宿主机逃逸；只保留容器内部真实配置权限问题。
- 如果原题 Root 依赖 Docker API/逃逸，则不复刻该部分。

**建议：** P2；多 Web 应用体验优秀，但要谨慎处理容器边界。

## 28. 第八轮组合对比

| 组合 | 真实应用/服务 | 入口类型 | 主要关联 | Docker 风险 | 优先级 |
|---|---|---|---|---|---|
| C55 Writer | Web + Postfix + apt | Web | SQLi 文件读取发现邮件处理 | 中 | P1 |
| C56 MonitorsThree | Cacti + Duplicati + DB | Web 管理面 | 监控配置与备份服务 | 中高 | P1 |
| C57 Pollution | XML Web + Redis + Node.js | Web | XXE 到内部数据/应用对象 | 中 | P1 |
| C58 Snoopy | BIND9 + SSH + Git | DNS | DNS 信任与服务连接 | 中高 | P2 |
| C59 Yummy | Web/JWT + Cron + rsync | Web | 认证与后台文件同步 | 中 | P1 |
| C60 Seventeen | Exam App + Roundcube + deployment config | Web/Email | 管理员浏览器与部署边界 | 高 | P2 |

## 29. 第八轮优先顺序

1. C56 MonitorsThree：两个真实运维 Web 服务，教学关系明确。
2. C57 Pollution：XXE、Redis、Prototype Pollution，Web 技术组合完整。
3. C55 Writer：SQLi、SMTP 和 apt hook，服务关系自然。
4. C59 Yummy：JWT、后台任务、rsync，适合挑战多个阶段。
5. C58 Snoopy：DNS、SSH、Git Hook，服务优先的特色路径。
6. C60 Seventeen：多个 Web 应用和邮件浏览器，先评估资源与容器边界。

以上是研究方案，不是制作承诺。原题版本、配置、服务关系和 Docker 可行性仍需逐项验证。


---

## 30. 第九轮组合研究：SNMP / Redis / gRPC 与业务应用（Round 09）

### C61 — SNMP Enumeration → Web Document Management → Host

**参考来源：** HTB Pit。

- 同机运行 SNMP 服务和 SeedDMS 文档管理 Web 应用。
- 玩家从 SNMP 枚举发现系统、服务或文件线索，再识别 Web 文档管理入口。
- 文档应用的真实版本/配置问题提供初始权限或敏感信息。
- 后续系统权限来自原题中真实服务/凭据路径。

**教学价值：** SNMP 是侦察入口，Web 是后续攻击面；适合训练从 UDP 服务发现转向 HTTP 应用。

**Gate：** 锁定 SNMP 配置、SeedDMS 版本、应用目录/凭据路径和真实提权机制。不要为了多阶段人为添加 SNMP 输出中不存在的线索。

**建议：** P1，优先研究原题。

### C62 — SNMP → Monitoring Platform → Linux Access

**参考来源：** HTB Pandora。

- 同机运行 SNMP 和 Pandora FMS Web 管理平台。
- 通过 SNMP 枚举服务、进程或配置线索，识别监控应用。
- 监控平台存在真实漏洞/配置问题，继续进入 Linux。
- Flag 可按监控应用数据和系统权限阶段划分，但不强制每步设置 Flag。

**教学价值：** 监控软件本身是攻击面，SNMP 是发现工具；比直接给出监控平台 URL 更接近真实侦察。

**Gate：** 固定 Pandora FMS 版本和 SNMP OID/权限配置；确保 SNMP 数据真实来自同一主机。核实 PHP/数据库和本机提权依赖。

**建议：** P1，值得复刻或组合重构。

### C63 — Redis → SSH Key → Web Management Plane

**参考来源：** HTB Postman。

- 同机运行 Redis、SSH 和 Webmin 管理面。
- Redis 的真实未授权/错误配置允许文件写入。
- 文件写入影响 SSH 认证材料或其他真实系统文件。
- Webmin 管理面提供另一个可发现的攻击入口/版本漏洞参考。

**教学价值：** 训练 Redis 不只是缓存；其文件系统权限和 SSH/Web 管理服务可能产生跨服务影响。

**Gate：** Redis 必须真实运行，配置与文件权限固定；SSH key 文件写入必须符合实际用户权限；Webmin 版本与 CVE-2019-12840 影响条件需精确匹配。

**建议：** P1；轻量服务组合，适合初级至中级。

### C64 — Web Information Disclosure → Rocket.Chat Discovery

**参考来源：** HTB Paper。

- 对外站点通过真实 HTTP 响应/页面行为暴露额外应用线索。
- 玩家通过端口、VHost 或应用指纹发现同机 Rocket.Chat。
- Rocket.Chat 的用户/管理功能成为下一阶段攻击面。
- 后续系统访问按原题真实漏洞/配置链实现。

**教学价值：** 主要网站不是最终攻击面；玩家需要发现同机协作平台。适合多应用单机环境。

**Gate：** 核实 Paper 原题 Rocket.Chat 版本和实际攻击条件；MongoDB/Node 运行资源需要评估。不要仅为增加第二个网站就部署完整 Rocket.Chat，需确认其提供的攻击链教学价值。

**建议：** P1 研究，Docker 资源风险中高。

### C65 — gRPC / Protobuf API → Application Logic → Host

**参考来源：** HTB PC。

- 同机暴露真实 gRPC 服务，玩家通过端口枚举和协议识别发现 RPC 接口。
- 通过真实 Protobuf schema/反射或客户端二进制分析理解服务功能。
- 应用 API/认证/输入处理问题提供初始访问。
- 后续 Linux 服务/权限路径依原题核实。

**教学价值：** 不是传统 REST/浏览器 Web；适合训练 RPC 枚举、Protobuf、gRPCurl 和服务端应用逻辑。

**Gate：** 使用真实 gRPC 服务和 .proto 定义；不要用 HTTP JSON endpoint 冒充 gRPC。评估是否能把 RPC 服务与一个轻量 Web 管理页面自然放在同一目标；如果没有业务关系，不强行加 Web。

**建议：** P1，服务优先的中级综合候选。

### C66 — Java Web Application Multi-Challenge Source

**参考来源：** JavaVulnerableLab + VulnerableSpring。

- 以真实 Java/Tomcat 应用为主体，MySQL 为真实数据层。
- 从同一业务应用中选择真实的认证、访问控制、文件处理、SQL、XXE、反序列化和 OTP 功能。
- 以一个 Lab 多 Challenge 方式组织，而不是把每个菜单项目拆成独立靶机。
- 可考虑增加第二个真实 Spring 应用，但只有在业务、认证或服务关系自然时才加入。

**教学价值：** 一套 Java 技术栈可以承载多个独立但有关联的 Challenge；适合补充非 PHP Web 方向。

**Gate：**
- 先审查代码，确认每个漏洞是真实后端行为而不是仅有 UI 演示。
- 固定 Tomcat、Java、MySQL、Log4j/Spring 等组件版本。
- 核实项目许可证与旧漏洞依赖。
- 统一镜像中可运行 Tomcat 和 MySQL，或将数据库初始化为同一 Lab 实例的真实内部服务；不得把 Compose 的多个独立目标误当成一个目标。
- 重写启动/健康检查和 Flag 初始化，避免依赖人工点击安装步骤。

**建议：** P1 应用素材研究，不直接照搬整套题库。

### C67 — API Business Logic / BOLA Composite Source

**参考来源：** OWASP crAPI。

- crAPI 的汽车业务模型包含账户、车辆、订单/业务操作和多种 API。
- 重点研究 BOLA、Mass Assignment、认证与业务逻辑之间的关系。
- crAPI 原始 Compose 是多微服务环境；本项目当前不采用多目标/多机环境，因此只抽取真实业务功能和漏洞机制，重新构建单机应用版本。
- 不直接复制其多服务拓扑或假设多个容器就是一个目标。

**教学价值：** 业务 API 不再是抽象 endpoint 集合，而是有完整用户流程和对象关系的真实业务模型。

**Gate：**
- 必须明确哪些业务行为来自 crAPI 源码，哪些是 TryToPwn 新实现。
- 单机化后保持真实 API 权限检查和数据关系。
- 不用 mock API 或伪造对象 ID 响应。
- 保留其许可证和上游来源说明。

**建议：** P2 组合素材，不直接复刻原始多微服务部署。

### C68 — Single-App Multi-Stage Booking / Business Logic

**参考来源：** SecureStay（Flask + SQLite）。

- 一个单体住宿预订业务应用，包含搜索、用户档案、预订、消息、密码恢复和管理面板。
- 多条公开设计攻击路径包含 SQLi、凭据发现、IDOR、恢复流程和管理账户接管。
- 可以从同一业务应用选择真实可验证的漏洞，组织多个 Challenge/Flag。

**教学价值：** 单应用也可以有完整业务流程和多阶段攻击链，不一定要靠增加端口和服务数制造复杂度。

**Gate：**
- 项目规模和提交历史较小，必须逐行审查真实漏洞和初始化逻辑。
- 不把 README 中声明的漏洞视为证据；每条路径要用真实请求验证。
- SQLite/Flask 的数据、会话和 Flag 初始化要可重复。
- 只保留能形成合理攻击链的漏洞，不照搬明显为演示而写的脆弱接口。

**建议：** P2 素材研究，适合做一台轻量的业务逻辑综合靶机。

### C69 — Django API / WebSocket / GraphQL Composite Source

**参考来源：** vulnerable-api-lab。

- 真实 Django API 应用与 Nginx/Gunicorn/Daphne/Channels 运行栈。
- 同一代码库包含 REST、GraphQL、WebSocket、JWT、SSTI、SSRF、Path Traversal、反序列化等攻击面。
- 适合从真实 API 业务和权限关系中选择多个 Challenge。

**教学价值：** API、WebSocket、GraphQL 可放在同一应用中，训练玩家枚举不同接口和协议。

**Gate：**
- 代码审查确认接口真实连接数据库/业务逻辑。
- 其 cloud metadata SSRF 场景如果是模拟云服务，不纳入真实云攻击链；只保留普通 SSRF 或独立内部服务。
- 依赖版本、数据库初始化、Nginx/Daphne/Channels 进程模型和健康检查需固定。
- 重新设计为单目标服务，不把内部容器当成额外目标主机。

**建议：** P2 应用素材研究，先做真实性审计。

## 31. 第九轮组合优先级

| 组合 | 参考 | 入口 | 价值 | 资源风险 | 建议 |
|---|---|---|---|---|---|
| C61 | Pit | SNMP | SNMP 发现 Web 文档管理 | 中 | P1 |
| C62 | Pandora | SNMP | 监控平台与主机权限 | 中 | P1 |
| C63 | Postman | Redis | Redis 文件权限与 SSH/Webmin | 低至中 | P1 |
| C64 | Paper | Web 信息泄露 | Rocket.Chat 内部应用 | 高 | P1 研究 |
| C65 | PC | gRPC | 非 REST API 与服务端逻辑 | 低至中 | P1 |
| C66 | JavaVulnerableLab | Web | Java 多 Challenge 单应用 | 中 | P1 素材研究 |
| C67 | crAPI | API | 业务逻辑/BOLA | 高（原始拓扑） | P2 单机重构 |
| C68 | SecureStay | Web | 预订业务多阶段攻击 | 低 | P2 代码审计 |
| C69 | vulnerable-api-lab | API/WebSocket | REST/GraphQL/WebSocket 组合 | 中 | P2 代码审计 |

## 32. 第九轮结论

本轮新增的重点不是把所有开源漏洞项目都搬进来，而是把它们分为三种用途：
1. **完整单机原题**：Paper、Pit、Pandora、Postman、PC 等。
2. **可复用真实应用**：JavaVulnerableLab、SecureStay、vulnerable-api-lab。
3. **架构/业务参考**：crAPI、WebSploit Labs。

只有第一类直接进入机器候选；第二类必须代码审查后才能成为正式 Lab 素材；第三类用于设计参考，不直接部署为 TryToPwn 靶机。


---

## 33. 第十轮组合研究：状态页、工作流、备份与可审查应用源码（Round 10）

### C70 — Status Page → Knowledge Base → Workflow → Backup

**参考来源：** HTB WhiteRabbit（Insane / Linux）。

**公开攻击链摘要：**
- Uptime Kuma 状态页暴露内部子域名。
- Wiki.js 知识库文章暴露 GoPhish webhook workflow JSON。
- HMAC webhook 请求中存在 SQL 注入。
- 注入结果暴露 restic 备份仓库地址和密码。
- 恢复备份后发现加密 7z 档案及 SSH Key。
- SSH 进入后，通过分析自定义 PRNG 的时间种子恢复高权限凭据。

**为什么值得研究：**
- 玩家从看似无害的状态页开始，自行发现多个隐藏 Web 应用。
- 文档内容、工作流配置、Webhook、数据库、备份和 SSH 之间存在连续的数据关系。
- SQLi 的作用是发现备份材料，后续还需要理解 restic、加密档案和自定义 PRNG。
- 这是一台很好的高级综合靶机，而不是单漏洞练习。

**Docker 研究 Gate：**
- 核实 Uptime Kuma、Wiki.js、GoPhish/n8n 工作流实际由哪些进程/服务承担；公开 Writeup 中的产品与流程名称需要对照原始机器复核，不能仅凭描述混为同一个产品。
- 备份必须由真实 restic 仓库生成并可恢复。
- 7z 加密档案与 SSH Key 必须真实关联。
- PRNG 算法必须从真实自定义程序/源码行为中恢复，不能直接写死密码。
- 所有服务属于同一目标主机/实例边界；如果必须依赖第二台目标主机则不纳入当前方案。

**建议：** P1 原题复刻研究，专家级；组合重构价值也很高。

### C71 — Spring Boot Insurance Application Multi-Challenge

**参考来源：** cepexeo/vuln-lab 的 ClaimDesk。

**公开项目提供的素材：**
- Spring Boot 保险理赔业务应用。
- SQLi、IDOR、XSS、路径遍历、SSTI、反序列化、Actuator/H2 Console 等攻击面。
- 项目提供 ground truth 文档和 Docker 构建配置。

**建议的单机设计：**
- 将 ClaimDesk 作为唯一主要业务 Web 应用。
- 真实数据库作为同一目标内部服务/进程，应用和数据共享真实业务关系。
- 选择多个有因果关系的 Challenge，例如用户理赔记录访问控制、文件附件处理、管理接口/Actuator、模板或反序列化链。
- 不要求把项目中所有漏洞都塞进一台机器；先审查源码和 ground truth，再选择有价值的路径。

**Gate：**
- 逐个读取源码确认漏洞实际代码位置、路由和数据库操作。
- 锁定 Spring Boot、Java、数据库和依赖版本。
- 核实 ground truth 与当前分支代码是否一致。
- 检查是否存在仅为扫描器测试而设计的简单回显或不完整漏洞。
- 许可证、Dockerfile、初始化数据、Flag 初始化和健康检查需要单独审查。

**建议：** P1 源码审计；不把整个 vuln-lab 的多 Lab Compose 当作单个目标。

### C72 — PHP 8.3 Advanced Business Application

**参考来源：** cepexeo/vuln-lab 的 Kestrel Courier。

**公开项目提供的素材：**
- PHP 8.3 / Apache 的自定义快递/业务应用。
- 高级 Lab 方向，包含输入隐藏位置、非直观参数和多步骤漏洞。
- 仓库提供对应 ground truth/benchmark 说明。

**建议的单机设计：**
- 以一个真实业务流程（寄件、查询、账户、管理）组织应用。
- 把漏洞放在 Cookie、路径段、嵌套 JSON、编码字段或多步骤业务操作中，让玩家从黑盒侦察发现。
- 可将 Web Flag 放在真实业务数据或权限边界中，不强制加入 SSH/Root。

**Gate：**
- 审查 PHP 源码和 Ground Truth，确认漏洞不是只对扫描器制造的测试回显。
- 确认 PHP 8.3 和 Apache 配置真实固定。
- 将 CI 测试与正式靶机分离；测试辅助工具不进入镜像。
- 确认单个应用可独立运行，不依赖 vuln-lab 其他目标服务。

**建议：** P1 源码审计；可能适合高级 Web 多 Challenge Lab。

### C73 — React / Express Advanced Application

**参考来源：** cepexeo/vuln-lab 的 Stagehand。

**公开项目提供的素材：**
- React + Express 应用。
- 高级漏洞位置包括 Cookie、路径段、嵌套 JSON、Base64、WebSocket、GraphQL 字段等非默认爬虫位置。
- 提供 ground truth 和测试基准。

**建议的单机设计：**
- 让 React 前端与 Express API 构成一个真实应用。
- 保留 REST、WebSocket 或 GraphQL 中有业务关系的接口。
- 让玩家自行识别不同请求协议和隐藏输入位置。
- Challenge 可以分别考察 API 权限、WebSocket 消息处理、GraphQL resolver 和后台业务流程。

**Gate：**
- 读取 ground_truth 和 Express handler，确认漏洞实际处理路径。
- 不将所有输入位置都塞进一个 Lab；选取 2–4 个自然关联的攻击面。
- 锁定 Node、React、Express 和 GraphQL/WebSocket 依赖版本。
- 确保只需一个目标主机；应用内部数据库/队列不能变成额外目标。

**建议：** P1 源码审计；适合现代 Web/API 高级综合训练。

### C74 — Single-Application Multi-Stage Source Review

**参考来源：** JavaVulnerableLab、SecureStay、vulnerable-api-lab。

这不是把三个项目直接拼起来，而是建立一个素材审查流程：

1. 选择一个业务模型和主技术栈。
2. 阅读真实路由、控制器、数据模型、认证和授权代码。
3. 为每个漏洞记录代码位置、输入点、数据流、前置条件和真实影响。
4. 只组合共享业务数据/身份/文件/任务流的漏洞。
5. 固定依赖版本，编写独立黑盒测试和 CI。
6. 最后才决定 Challenge 与 Flag 的划分。

**优先审查顺序：**
- JavaVulnerableLab：检查 Java 业务页面、反序列化、Log4j 和访问控制路径。
- SecureStay：检查 SQLi → 凭据 → IDOR → 账户恢复链是否由当前代码真实实现。
- vulnerable-api-lab：检查 REST/GraphQL/WebSocket 是否共享真实业务模型，排除伪造云元数据接口。

**建议：** P2 方法论与素材研究，不作为直接靶机。

## 34. 第十轮组合优先级

| 组合 | 主题 | 难度方向 | 原题/素材价值 | 主要风险 |
|---|---|---|---|---|
| C70 WhiteRabbit | Status → Knowledge Base → Workflow → Backup → SSH | Expert | 极高 | 多服务依赖、PRNG 复现 |
| C71 ClaimDesk | Spring Boot 业务应用多 Challenge | Medium–Advanced | 高 | 需要源码/ground truth 审计 |
| C72 Kestrel Courier | PHP 8.3 高级业务应用 | Advanced | 高 | 需要确认漏洞不是 benchmark mock |
| C73 Stagehand | React/Express 多协议应用 | Advanced | 高 | 需要选取自然关联的攻击面 |
| C74 App Source Review | Java / Flask / Django 单应用审计 | 全难度 | 中高 | 源码质量与许可证 |



---

## 35. 第十一轮组合研究：源码审查后可复用的单容器应用（Round 11）

### C75 — Kestrel Courier: PHP 业务系统多 Challenge

**来源：** cepexo/vuln-lab / Lab D。

**已核实部署边界：**
- PHP 8.3 + Apache + SQLite。
- Dockerfile 将应用、Apache 配置和初始化入口放在一个镜像中。
- 一个服务端业务应用，不依赖原项目的其他 Lab profile。
- Ground Truth 有 14 个漏洞、4 个 decoy；部分漏洞位于 Cookie、path segment、JSON、XML 和文件名等不常见输入位置。

**建议的 TryToPwn 重组：**
- 以 Courier 业务为统一背景，选择 3–5 个互有关联的攻击面。
- 可以从运费/合作承运商功能发现 SSRF，再由文件/配置或 XML 集成扩展攻击面。
- 账户恢复、角色 Cookie、员工功能可以构成另一个阶段，但需要保留真实认证和授权关系。
- 不强制每个漏洞一个 Flag；根据 Challenge 学习目标安排多个答案。

**必须保留的真实性：**
- SSRF 来自 PHP stream wrapper 的真实 URL 请求。
- XXE 来自真实 libxml/SimpleXML 解析路径。
- PHP loose comparison、对象反序列化、文件上传均来自真实 PHP 运行时行为。
- 不将 Ground Truth 中的 AI prompt injection bait 作为漏洞或 Flag；正式靶机可默认关闭这些 benchmark 专用注入内容。
- 对 14 项漏洞做选择，不直接复制扫描器 benchmark 的全部检测项和 decoy。

**Docker Gate：** 低至中。单容器基础已存在；仍需独立重建 Flag 初始化、健康检查、日志和不泄露源码注释的发布镜像。

**建议：** P1，优先进入正式 Lab Design 候选。

### C76 — Stagehand: React / Express 多协议活动管理系统

**来源：** cepexo/vuln-lab / Lab E。

**已核实部署边界：**
- React 18 + Vite 前端构建。
- Node 22 + Express 后端。
- 一个最终容器提供静态前端和 API，运行用户为 node。
- 后端依赖包括 GraphQL、Nunjucks、Mingo、ws。
- Ground Truth 定义 14 个漏洞、4 个 decoy。

**建议的 TryToPwn 重组：**
- 以活动票务/组织平台为统一业务。
- 选择 GraphQL 成员查询、WebSocket 订单流、NoSQL 查询、图片代理 SSRF、票据渲染路径处理等互相关联的攻击面。
- 注册邀请、成员权限、订单 IDOR 和邮件签名预览可以作为账户建立后的阶段。
- 可以设计一个不提示 GraphQL/WebSocket 的题面，让玩家通过 JS bundle、接口响应和端口枚举自行发现攻击面。

**必须保留的真实性：**
- GraphQL resolver 必须真实访问用户数据和 magic-link 状态。
- WebSocket 必须是真实 ws 连接和订单数据，不用 HTTP mock 替代。
- NoSQL operator injection 必须影响真实查询逻辑。
- SSRF 必须由真实图片代理 fetch 行为触发。
- command injection 若保留，需确认其只在目标容器内以非 root 用户执行，且 CI 可稳定验证。
- Ground Truth 的 decoy 和 AI-agent prompt injection 不作为正式玩家目标。

**Docker Gate：** 低至中。原项目已有单容器结构；需评估浏览器 DOM XSS、blind/timing payload 对 CI 稳定性的影响。

**建议：** P1，适合现代 Web/API 高级综合 Lab。

### C77 — ClaimDesk + GeoServer: 保险理赔与地理数据服务

**来源：** cepexo/vuln-lab / Lab A。

**已核实部署边界：**
- ClaimDesk 是 Spring Boot 2.7.18 / Java 17 / H2 的自定义理赔业务应用。
- GeoServer 2.23.1 是单独的真实上游镜像，固定 digest，并对应 CVE-2024-36401。
- 原始 Compose 将 ClaimDesk 与 GeoServer 作为两个独立服务，不是单容器。
- ClaimDesk 自身的 SQLi、IDOR、SSTI、反序列化等是自定义业务代码植入；GeoServer CVE 才是明确的上游产品漏洞。

**可选设计：**
1. **ClaimDesk 独立 Lab：** 只保留保险业务应用和其自定义漏洞，技术栈 Java/H2。
2. **GeoServer 独立 Lab：** 以 OGC 地理数据服务为主，复现真实 CVE-2024-36401。
3. **TryToPwn Composite：** 只有在能证明 ClaimDesk 业务确实会调用 GeoServer、共享数据或存在真实信任关系时，才将二者合为同一个单机环境。不能仅因原 Compose 同时启动就认定两者有攻击链关系。

**Docker Gate：** 中至高。若做 Composite，需要把 Java 应用与 GeoServer 的真实运行时放进一个目标容器/实例边界，设计进程管理和健康检查；不把两个独立容器直接当作一个目标。

**建议：** P2。优先分别评估 ClaimDesk 和 GeoServer，暂不预设合并。

## 36. 第十一轮素材的采用决策

| 素材 | 推荐处理 | 原因 |
|---|---|---|
| Kestrel Courier | 进入 Lab Design 候选 | 单容器、PHP 真实运行时、多输入面、业务背景清楚 |
| Stagehand | 进入 Lab Design 候选 | 单容器、现代 Node/React、多协议 API |
| ClaimDesk | 保留为 Java 应用素材 | 自定义业务应用有价值，但原始 Compose 另有独立 GeoServer 服务 |
| GeoServer 2.23.1 | 独立上游组件候选 | 有明确 CVE 与精确镜像 digest |
| vuln-lab 的 benchmark decoys / AI bait | 不进入正式玩家题目 | 属于扫描器评测/提示注入鲁棒性设计，不是玩家漏洞目标 |

**重要：** “进入 Lab Design 候选”不等于批准制作。下一步仍需审查上游许可、源码、依赖、Flag 位置、实际攻击请求和 Docker 运行稳定性。

---

## 37. 第十二轮组合研究：Java 与轻量单体业务应用素材（Round 12）

### C78 — JavaVulnerableLab：Java Web 多 Challenge 素材重构

**来源：** CSPF-Founder/JavaVulnerableLab。

**适合抽取的真实场景：**
- XPath 注入登录：用户输入直接拼入 XPath 表达式。
- XXE：Servlet 使用默认 XML 解析器处理请求体，未显式禁用外部实体。
- SSRF：URLPreview 使用 Java URL/URLConnection 由服务器请求任意 URL。
- 不安全文件上传：头像上传将文件写入 Webroot，未限制类型/扩展名。
- Java 反序列化：客户端状态传入 ObjectInputStream，Commons Collections gadget 位于 classpath。
- 业务逻辑：转账先 credit 后 debit，缺少事务/rollback。

**推荐重构方向：**
- 不复制整个 OWASP 菜单。选一个统一业务，例如账户门户/在线钱包/客户管理。
- 选择 3–4 个共享用户、数据或文件流的 Challenge，例如 XPath 登录 → 用户资料/文件访问 → 转账业务逻辑。
- XXE/SSRF 可作为独立 Web Challenge，只有当它们自然共享同机内部服务时才组合。
- Log4Shell 需要独立固定 Log4j 版本和真实触发路径，不要把“依赖存在”当作漏洞已可触发。

**Docker Gate：**
- 当前原题运行时为 Tomcat 7.0.82 + MySQL 5.7，依赖旧 Java/Servlet 生态，风险高。
- 需要自动化 MySQL schema/seed，不依赖玩家访问安装页面。
- 将 MySQL 作为目标内部服务时，需明确仍然只有一个目标实例/IP；若项目规范要求单容器，则必须整合进同一容器并管理进程。
- Tomcat 以非 root 运行，限制上传目录和可写路径；不把 RCE 变成宿主机影响。
- GPL-2.0 代码派生与分发需履行许可义务。

**建议：** P2 素材。抽取场景并重构，不原样复刻整个项目。

### C79 — SecureStay：预订平台业务逻辑多阶段 Challenge

**来源：** RaulAlcauter/web-pentesting-lab。

**已核实的应用结构：**
- Flask + SQLite 单体应用，单容器运行。
- 业务包含住宿搜索、物业详情、预订、个人资料、消息、密码恢复和管理面板。
- 搜索 SQL 拼接、profile IDOR、文件下载路径处理和管理恢复流程存在可观察的脆弱代码。

**推荐重构方向：**
- 保留住宿预订业务模型，不保留 README 中所有固定秘密。
- Challenge A：公开搜索 → SQLi → 用户/业务数据发现。
- Challenge B：登录后 profile IDOR → 业务对象/账户关系。
- Challenge C：文件下载 → 路径处理 → 内部支持资料。
- Challenge D：账户恢复 → 管理员身份边界，但必须重做 reset token 生成、存储和验证流程，使线索来自真实业务缺陷，而不是静态 SUPPORT_CODE。
- 不要求必须取得 Root；多个 Web Challenge 可以共用一个 Lab。

**Docker Gate：**
- Flask 版本必须 pin，Python 镜像与系统包版本固定。
- 固定 session secret、ADMIN_PASSWORD、SUPPORT_CODE 和 reset token 必须改为构建/初始化时生成的稳定 Lab 数据，且不能让玩家直接从公开源码或 Compose 环境文件读到答案。
- 保持数据库初始化可重复，Flag 在 CI 生成后同步到平台答案。
- 修复/重构日志 IP 来源逻辑，避免把任意请求头伪装成可信代理头。
- 逐项黑盒验证 SQLi、IDOR、Traversal 和恢复链；README 声明不能替代验证。

**建议：** P2 轻量应用素材。业务模型不错，但需要先重构秘密管理和恢复链。

## 38. 第十二轮素材采用结论

| 来源 | 可复用内容 | 不建议照搬的部分 | 优先级 |
|---|---|---|---|
| JavaVulnerableLab | XPath、XXE、SSRF、上传、反序列化、业务转账逻辑 | 旧 Tomcat/MySQL 组合、人工安装、默认公开绑定、全部漏洞菜单 | P2 |
| SecureStay | 住宿业务、SQLi、IDOR、文件访问、恢复工作流 | 未 pin 依赖、静态秘密、明文密码、未经核实的完整链 | P2 |
| Kestrel Courier | PHP 8.3 单容器多输入面 | benchmark 专用 decoy / AI bait | P1 |
| Stagehand | React/Express 单容器多协议 | benchmark 专用 decoy / AI bait | P1 |

本轮 C78/C79 仅进入素材设计储备，不是制作批准。
---

## 39. 研究范围调整：组合设计以完整原题为来源

根据用户决策，后续不再主动搜集和审查通用开源漏洞应用（例如可由用户自行配置的漏洞演示站、benchmark、通用 API lab）。Round 09–12 中 C66–C69、C71–C79 的开源应用素材方案保留为历史研究记录，但不再作为当前研究队列。

后续组合设计必须主要从完整原题中提取真实攻击阶段、服务和组件。优先使用 HTB、OffSec PG、THM、VulnHub 等单机靶机的公开攻击路径；如组合不同原题，必须说明组件间如何形成自然业务、文件、凭据、数据流或服务信任关系。

不改变既定范围：一台 Lab 对应一台目标主机；同机允许多个真实服务和应用；不因考察点重复而淘汰；Web 不必是初始入口；不考虑多机环境和容器逃逸。
---

## 40. 第十三轮组合研究：PG Linux 原题中的发现式 Web 与多阶段权限链（Round 13）

### C80 — Hidden Forum Application / DOM-Revealed Admin Function

**参考原题：** OffSec PG Nappa。

**原题攻击体验：**
- 初始 Web 服务之外，玩家需要通过端口枚举发现第二个论坛应用。
- 注册页面源码泄露一段凭据线索，再结合论坛帖子中的管理员邮箱识别管理账户。
- 管理页面中有一个隐藏/注释掉的输入控件，玩家通过浏览器开发者工具恢复 DOM 元素，发现 Server Status 功能。
- 服务端状态功能存在命令执行路径，后续从 Shell 环境文件发现编码 SSH Key。

**组合价值：**
- 不是看到首页就能知道攻击入口；需要端口枚举、源码检查、论坛信息关联和 DOM 调试。
- 可把 Web 应用的“隐藏但仍由后端处理的功能”设计成一个自然发现点。
- 可以拆分为源码信息泄露 Challenge、隐藏功能发现 Challenge、服务端执行 Challenge。

**Docker Gate：**
- 固定论坛应用、管理面和命令执行代码路径；隐藏控件不能只是前端假按钮。
- 命令执行必须来自真实服务端处理，不使用前端模拟。
- SSH Key/后续权限路径按真实文件权限配置；不要把 Root 私钥直接暴露给低权限用户。

**建议：** P1 研究。适合中级单机、多 Web 应用发现式题目。

### C81 — Multi-Port Node.js App / Cookie Role Tampering / Server-side JS

**参考原题：** OffSec PG Dibble。

**原题攻击体验：**
- 玩家扫描发现第二个 Node.js Web 应用，而非只盯主站。
- 注册普通用户后分析 Cookie，发现 Base64 编码的角色字段。
- 修改角色状态进入管理功能，计算器/日志输入功能在服务端执行 JavaScript。
- 后续通过 SUID cp 等本机权限配置继续提升。

**组合价值：**
- 将多端口服务发现、Cookie 身份状态、服务端 JavaScript 执行和 Linux 权限结合。
- 适合多个 Challenge 共用同一个 Node.js 应用：会话/角色逻辑、输入处理、服务端执行。

**Docker Gate：**
- 必须确认原题 Cookie 是否仅为 Base64 编码，还是另有签名/校验；重建时不能错误教授“所有 Base64 Cookie 都可篡改”。
- 真实 Node.js 运行时处理用户输入；不使用 eval mock 或只返回命令结果的假接口。
- SUID cp 的文件权限和容器内 root 边界需要按目标模型设置，不能影响宿主机。

**建议：** P1 研究。适合中级 Node.js/Web 与 Linux 综合题。

### C82 — Joomla / Database Credentials / Multi-User Pivot / Scheduled Task

**参考原题：** OffSec PG GlasgowSmile。

**原题攻击体验：**
- Joomla 管理入口与模板编辑功能形成 Web foothold。
- 配置文件泄露数据库凭据，数据库保存多个系统用户的编码凭据。
- 多层编码线索和用户之间的权限/文件关系引导逐步切换账户。
- 最后发现由高权限计划任务执行的可写文件。

**组合价值：**
- 完整体现 Web → Database → 多用户横向移动 → Linux 提权的单机过程。
- 难度来自信息关联和多阶段用户关系，而不只是一个 CVE。
- 可拆分多个 Challenge/Flag：Web foothold、数据库凭据发现、用户切换、计划任务权限。

**Docker Gate：**
- 固定 Joomla/PHP/数据库版本，检查旧版 CMS 依赖和安装资源。
- 账户密码/编码线索必须在真实文件、数据库和用户权限中形成关系。
- root Cron 任务与可写文件必须真实运行且 CI 可稳定检查。
- 原攻略包含口令破解步骤；若保留，不能让暴力破解成为唯一核心知识点，应优先研究其他真实发现阶段是否足够独立。

**建议：** P2，高价值 Hard 原题参考；资源和维护成本高于 Nappa/Dibble。

### C83 — WordPress File Read → SSH Key → Sudo User Pivot Chain

**参考原题：** OffSec PG SoSimple。

**原题攻击体验：**
- WordPress 插件文件读取漏洞可读取本机文件。
- 读取 SSH 私钥后获得普通用户访问。
- 通过 sudo 允许的 service 命令切换到另一个用户。
- 第二个用户的 sudo 规则允许运行尚不存在的健康检查脚本，形成 Root 路径。

**组合价值：**
- 文件读取的价值不止是读 /etc/passwd，而是发现真实 SSH 身份材料。
- 两阶段 sudo 配置训练用户切换、相对路径和脚本信任边界。
- 可拆为 Web LFI、凭据/SSH、sudo 用户切换、Root 脚本四个阶段。

**Docker Gate：**
- 固定 WordPress 插件版本和文件读取触发条件。
- SSH 私钥权限、用户家目录和 sudoers 关系必须真实。
- 缺失脚本与 sudo 执行路径要可重复，不依赖容器宿主机配置。
- 原题含口令破解步骤，正式设计前评估是否保留；避免将破解字典作为主要门槛。

**建议：** P1/P2 之间；技术链有价值，但需审查暴力破解依赖。

### C84 — Multi-Page Clue Discovery / Hidden Token Assembly

**参考原题：** OffSec PG Deception。

**原题攻击体验：**
- WordPress 目录和用户枚举之后，线索分散在 robots 文件、HTML 源码和多个隐藏页面。
- 页面中的 Token 片段需要组合，最终指向隐藏路径/凭据。
- 获得 SSH 后，利用本机 SUID Python 配置完成 Root。

**组合价值：**
- 适合训练浏览、页面源码检查、隐藏资源发现和跨页面信息关联。
- 可将隐藏资源发现设计成一个独立 Web Challenge，再把最终凭据作为后续系统访问入口。

**Docker Gate：**
- 所有线索必须存在于真实静态资源/应用响应中，不由题目说明直接给出。
- 不要设计成随机猜测 token 或纯粹的字谜；线索组合规则应有证据和一致性。
- 原题凭据链包含猜测/破解成分，优先重构为真实信息发现，而不是扩大字典攻击。

**建议：** P2 作为 Web 信息收集/发现式 Challenge 参考。

## 41. 第十三轮组合对比

| 组合 | 主应用/服务 | 核心体验 | 难度方向 | 当前建议 |
|---|---|---|---|---|
| C80 Nappa | 双 Web 应用 / 论坛 / 管理面 | DOM 隐藏功能发现、源码线索 | Intermediate | P1 |
| C81 Dibble | 多端口 Node.js | Cookie 角色状态、服务端 JS | Intermediate | P1 |
| C82 GlasgowSmile | Joomla + MySQL + 多用户 + Cron | 长链信息关联、用户切换 | Hard | P2 |
| C83 SoSimple | WordPress + SSH + sudo | 文件读取、密钥、两阶段提权 | Hard | P1/P2 |
| C84 Deception | WordPress + 隐藏静态资源 | 多页面线索、Token 关联 | Easy | P2 |

本轮组合均从完整 PG 原题攻击路径提取，不引入通用开源漏洞应用。正式设计前需核实原题镜像、版本、凭据关系、权限配置和 Docker 复现条件。
---

## 42. 第十四轮组合研究：API 文件操作、跨服务凭据与业务型 RCE（Round 14）

### C85 — REST API Upload Traversal → SSH Key → Cron

**参考原题：** OffSec PG Amaterasu。

**原题攻击体验：**
- 非标准端口上的自定义 REST API 提供 help/info 等端点，响应暴露用户名和 API 功能。
- 文件上传接口存在路径穿越，允许写入上传目录之外的文件。
- 利用真实文件写入能力植入用户 SSH authorized_keys，获得 SSH。
- 本机 Cron 执行用户可写目录中的脚本，形成 Root 阶段。

**组合价值：**
- 从 API 文档/信息端点开始，玩家需要理解 API 行为，而不是先拿到传统网站后台。
- 任意文件写入的影响由真实 Linux 文件权限决定，SSH 和 Cron 阶段自然衔接。
- 可以拆成 API 枚举、文件上传路径穿越、SSH 身份材料、Cron 权限四个 Challenge/Flag。

**Docker Gate：**
- API 必须是真实 REST 服务，上传写入路径由实际文件系统路径拼接/校验逻辑产生。
- SSH 服务、用户 home、authorized_keys 权限和 Cron 均需在同一目标实例运行。
- Cron 目录权限必须精确设置；不能通过 root 启动整个 API 来简化实现。
- CI 检查服务健康、上传目录和用户目录权限、Cron 配置和 Flag 初始化。

**建议：** P1。适合 Intermediate 的 API + Linux 综合题。

### C86 — SMB / Mail Artifact → Koken CMS → Upload Processing

**参考原题：** OffSec PG Photographer。

**原题攻击体验：**
- SMB 共享包含邮件/备份文件，泄露业务邮箱与账户信息。
- 玩家将邮箱线索与 Koken CMS 管理账户关联，发现第二个 Web 应用。
- Koken 图片上传检查存在请求层与文件名处理差异，可通过 Burp 修改 multipart filename 绕过。
- 上传后的 PHP 文件由真实 Web Server/PHP Handler 执行，后续利用 SUID PHP 权限。

**组合价值：**
- SMB 不只是额外开放的服务，它提供了发现 CMS 身份和访问路径的关键业务材料。
- 邮件内容、邮箱身份、CMS 用户和文件上传流程有自然关系。
- 适合多 Challenge：SMB 发现、邮件凭据关联、CMS 管理、上传处理、Linux 权限。

**Docker Gate：**
- SMB 共享与 Web 应用必须由同一目标主机提供；共享文件和 CMS 账户需真实关联。
- 固定 Koken/PHP/Apache 版本，复现 multipart filename 在代理/应用/文件系统间的处理差异。
- 不用伪造上传 API；必须验证实际文件落点和 PHP Handler 行为。
- SUID PHP 在容器内的权限边界必须明确，不能让宿主机受影响。

**建议：** P1。是本轮最符合多服务发现式体验的候选。

### C87 — E-commerce Checkout → Server-side JavaScript Injection → Custom SUID Program

**参考原题：** OffSec PG ProStore。

**原题攻击体验：**
- 玩家通过注册、商品浏览、购物车和结账流程发现 CAPTCHA 参数。
- CAPTCHA 校验在服务端执行 JavaScript，输入被错误地当作表达式执行。
- 取得 Web 服务进程权限后，枚举发现自定义 SUID 日志读取程序。
- 自定义二进制对参数/命令拼接处理不安全，导致高权限执行。

**组合价值：**
- 利用点隐藏在完整业务流程中，而不是首页直接给出命令执行参数。
- 可拆分账户/购物车业务、验证码处理、服务端 JS 注入、自定义二进制审计多个 Challenge。
- Node.js 应用与本机 C 程序形成真实跨层攻击链。

**Docker Gate：**
- 使用真实 Node.js 服务端处理 CAPTCHA 表达式，禁止只回显执行结果的 mock。
- SUID 程序必须有可审查源码、固定编译器/编译选项和权限位。
- 证明漏洞在容器内可重复利用；限制二进制只能影响目标容器文件系统。
- CI 验证二进制安装权限和预期程序存在，不要求 Worker 自动跑完整利用链。

**建议：** P1。适合 Intermediate，兼顾 Web 业务逻辑与 Linux 二进制基础。

### C88 — PHP Filter LFI → Database → Upload → Filter-chain RCE

**参考原题：** OffSec PG PwnLab。

**原题攻击体验：**
- 页面参数存在 PHP LFI，php://filter 可读取应用配置。
- 配置文件暴露数据库凭据，数据库中有多个应用账户。
- 上传功能存在文件名/扩展名处理问题。
- 通过 PHP Filter Chain Generator 构造无需文件写入的 LFI-to-RCE。
- 后续自定义二进制与 PATH 行为形成 Root 路径。

**组合价值：**
- 一台 PHP 应用自然覆盖 LFI、Wrapper、配置文件读取、数据库凭据、认证、上传和 Filter Chain RCE。
- 可以让多个 Challenge 使用同一个 LFI 根因的不同影响，而不是强制每个 Flag 对应一个漏洞。
- 对高级 Web 学员有较高技术密度。

**Docker Gate：**
- 固定 PHP 版本、SAPI、禁用函数、流包装器和依赖；Filter Chain payload 对运行时环境敏感。
- 数据库凭据和用户数据必须由真实初始化流程创建。
- 上传绕过与 Filter Chain RCE 是不同阶段，必须分别验证。
- 自定义二进制需有源码和可重复编译过程；不依赖宿主机路径。

**建议：** P1 高级候选；实现复杂度中高。

### C89 — rConfig Password Reset → Vendor Upload → SUID

**参考原题：** OffSec PG Quackerjack。

**原题攻击体验：**
- 玩家通过端口枚举发现 rConfig 网络设备配置管理平台。
- 密码重置逻辑存在漏洞，取得管理账户。
- Vendor Management 上传处理只依赖 Content-Type 等请求字段，Burp 修改请求绕过文件类型限制。
- 上传后的 PHP 文件提供执行入口，后续通过 SUID find 提权。

**组合价值：**
- 企业网络配置管理系统提供了与常见 CMS 不同的业务背景。
- 密码恢复与文件上传是同一管理面中的两个独立安全边界。
- 可以在一台主机内增加真实的设备配置样本/备份数据，供玩家枚举和理解业务功能，但不要做成纯模拟 API。

**Docker Gate：**
- 必须锁定 rConfig 真实版本并确认公开漏洞的影响范围和认证条件。
- 文件上传要通过真实 multipart 请求处理，不使用假 Content-Type 检查器。
- 数据库、Web 服务、设备配置文件必须有真实关联。
- SUID find 路径在容器内实现，避免影响宿主机。

**建议：** P2。先核实 rConfig 版本与依赖，避免把已修复版本改成伪漏洞。

## 43. 第十四轮组合对比

| 组合 | 核心服务/应用 | 初始发现方式 | 难度 | 研究优先级 |
|---|---|---|---|---|
| C85 Amaterasu | REST API + SSH + Cron | API help/info 枚举 | Intermediate | P1 |
| C86 Photographer | SMB + 邮件文件 + Koken | SMB 文件/身份线索 | Intermediate | P1 |
| C87 ProStore | Node.js 电商 + SUID C 程序 | 购物车/结账流程 | Intermediate | P1 |
| C88 PwnLab | PHP + MySQL + 自定义二进制 | LFI / PHP wrappers | Hard | P1 |
| C89 Quackerjack | rConfig + 上传管理 | 管理平台枚举 | Intermediate | P2 |

以上设计均以原题公开攻击路径为依据，不代表原始镜像已在 TryToPwn Docker 环境独立复现。
---

## 44. 第十五轮组合研究：字体处理链、医疗集成平台与游戏服务器管理面（Round 15）

### C90 — Git History / VHosts → Font Processing Pipeline → Root Plugin Loader

**参考原题：** HTB VariaType（Medium / Linux）。

**原题攻击体验：**
- 通过 Host/VHost 枚举发现公开站点与内部开发/工具站。
- 暴露的 Git 历史中存在已删除提交和硬编码凭据。
- 字体处理上传流程使用 fontTools，受影响版本的 designspace 解析可造成任意文件写入。
- 后续 FontForge 处理 ZIP 文件名时存在命令注入，获得另一个系统用户。
- Root 权限 Python 插件下载器使用受影响 setuptools 路径，最终可写入 Root SSH authorized_keys。

**组合价值：**
- 多 VHost 与 Git 历史提供自然发现路径，不直接给出漏洞入口。
- 三个真实软件组件在不同阶段被利用，适合拆成多个 Challenge。
- 文件上传、字体格式、ZIP 处理和 Python 插件安装形成有业务关联的处理流水线。

**Docker Gate：**
- 锁定 fontTools、FontForge、setuptools 的真实受影响版本和系统依赖。
- 字体/ZIP 上传必须经过真实处理程序；不能用 shell wrapper 模拟文件解析。
- 不同阶段的文件权限和运行用户必须真实；Root 插件加载器应只影响目标容器。
- 确保字体工具及其依赖可在当前基础镜像稳定构建，控制镜像体积。

**建议：** P1。作为 Medium 难度的多应用/多组件综合靶机非常有价值。

### C91 — Mirth Connect → MySQL → Localhost Python Service

**参考原题：** HTB Interpreter（Medium / Linux）。

**原题攻击体验：**
- 玩家从端口枚举发现 Mirth Connect 医疗集成平台及其 REST/API 面。
- XML 输入进入 XStream 反序列化路径，受影响版本 CVE-2023-43208 导致初始服务端执行。
- 从 Mirth 安装属性/配置中发现 MySQL 凭据，数据库信息再关联到 SSH 用户。
- 获得 SSH 后继续枚举 localhost 监听端口，发现仅绑定 127.0.0.1 的 Python Channel 服务。
- Channel 处理用户可控输入时使用 eval，形成最终 Root 阶段。

**组合价值：**
- 对外 Web 管理平台只是第一层；真正的 Root 攻击面隐藏在本机 loopback 服务。
- 真实数据库和 SSH 身份构成中间阶段，不是直接从 Web RCE 跳 Root。
- 非常适合设计多个 Flag：Mirth foothold、数据库/凭据、SSH 用户、内部服务 Root。

**Docker Gate：**
- 固定 Mirth Connect 4.4.0 和对应 XStream 依赖，确认 CVE 利用前置条件。
- MySQL 必须是真实服务；如果平台要求单容器目标，需在同一目标容器内管理 MySQL 与 Mirth 进程。
- Python Channel 服务必须只监听 127.0.0.1，并由独立低权限/目标权限用户运行；不能通过额外目标容器模拟 localhost。
- CI 验证端口绑定、数据库初始化、服务健康和 Flag 文件/答案同步。
- Java 内存与启动耗时需实测，避免对 Worker 造成过大负担。

**建议：** P1。特别适合服务枚举和内部监听服务发现训练。

### C92 — Game Server Management Panel / PEAR LFI / Linux PAM

**参考原题：** HTB Pterodactyl（Insane / openSUSE Linux）。

**原题攻击体验：**
- 通过 HTTPS 识别 Pterodactyl 游戏服务器管理面。
- 文件管理接口存在 CVE-2025-49132 路径穿越/任意文件读取。
- PHP LFI 与 PEAR pearcmd.php 的 argv 注入组合为 Web 执行。
- 后续通过 openSUSE 特有的 PAM/Polkit 配置完成权限提升。

**组合价值：**
- 企业/游戏运维管理面与普通 CMS 不同，能训练对真实运维平台的识别。
- 发行版差异影响提权，适合高级 Linux 环境理解。

**Docker Gate：**
- 先核实原题 Pterodactyl Panel 是否依赖 Wings、Docker daemon、独立游戏容器或其他节点。
- 如果需要 Docker socket、宿主机文件系统或额外目标主机，不纳入当前复刻。
- 如果可以在单目标边界内只运行 Panel 与必要依赖，才继续研究 CVE-2025-49132 和 PEAR 路径。
- openSUSE 基础镜像、PAM/Polkit 行为需真实复现，不能简单换成 Debian 后假设攻击链相同。

**建议：** P3 条件候选。先完成部署拓扑核实，不批准制作。

## 45. 第十五轮组合对比

| 组合 | 核心服务 | 发现过程 | 难度 | 当前建议 |
|---|---|---|---|---|
| C90 VariaType | 多 VHost / Git / fontTools / FontForge / setuptools | VHost 与 Git 历史发现 | Medium | P1 |
| C91 Interpreter | Mirth / MySQL / SSH / localhost Python | 对外管理平台到内部服务枚举 | Medium | P1 |
| C92 Pterodactyl | Game Panel / PHP PEAR / PAM / Polkit | 管理面识别与文件管理漏洞 | Insane | P3 conditional |

以上为原题攻击路径的单机重构研究，不代表已在 TryToPwn 镜像中复现。
---

## 46. 第十六轮组合研究：PDF 生成服务与双 Web 面板（Round 16）

### C93 — Node.js PDF Renderer / Gzip Fetch / wkhtmltopdf

**参考原题：** OffSec PG Proving-Grounds-CTF-200-01。

**原题攻击体验：**
- 对外是一个 Node.js Web 应用，用户可提交 URL/内容并生成 PDF。
- 初始请求的错误响应暴露服务端支持 gzip 压缩响应处理。
- 通过控制被抓取的压缩内容，并检查生成 PDF 的元数据，识别后端使用 wkhtmltopdf 0.12.6.1。
- PDFKit/wkhtmltopdf 对特定 URL/本地资源处理方式存在可利用的 SSRF/RCE 路径。
- 初始 Shell 后，sudo 允许执行 Ruby 脚本，脚本权限/内容处理问题形成 Root 阶段。

**组合价值：**
- 攻击入口隐藏在文件生成/转换功能中，而不是常见登录表单或 CMS 插件。
- gzip 响应、PDF 元数据和渲染引擎指纹识别构成真实侦察过程。
- 可拆成 HTTP 响应处理、PDF 元数据识别、渲染器漏洞、Ruby sudo 脚本四个 Challenge。

**Docker Gate：**
- 固定 Node.js、PDFKit 和 wkhtmltopdf 版本；确认实际二进制构建是否仍受对应问题影响。
- 必须由真实 wkhtmltopdf 处理 PDF，不使用 mock PDF 或静态元数据。
- 限制渲染器可访问的网络与文件系统，确保 RCE 仅影响目标容器。
- 生成 PDF 的工作目录、临时文件、字体和依赖必须在镜像中稳定存在。
- Ruby sudo 脚本需要真实权限和可重复的执行条件。

**建议：** P1。非常适合 Web + 文件处理 + Linux 权限的综合题。

### C94 — SQLi Credential Discovery / Secondary Web Panel / SSH

**参考原题：** OffSec PG CTF2。

**原题攻击体验：**
- 主 Web 登录表单存在 SQL Injection，认证绕过进入 Blaze 管理界面。
- 管理页面暴露多个用户和编码后的凭据线索。
- 玩家使用端口枚举发现 9090 上另一个 Web 管理面，并将凭据与第二个服务关联。
- 第二个面板允许植入 SSH 公钥，建立稳定 SSH 会话。
- 最后通过 sudo tar 的 checkpoint-action 参数形成 Root。

**组合价值：**
- 两个 Web 服务不是重复站点，而是凭据和功能关系形成的前后阶段。
- 可以让玩家通过 Nmap、页面内容和凭据关联自行发现第二个面板。
- Challenge 可分为 SQLi/Auth、凭据发现与解码、第二管理面、SSH、sudo tar。

**Docker Gate：**
- 两个 Web 应用/端口应由同一目标主机提供；不把它们部署成两个独立目标。
- 认证 SQLi 必须来自真实查询代码；凭据数据和第二面板账户必须有一致关系。
- SSH 公钥写入应由真实应用功能/文件权限控制。
- sudo tar 规则固定并限制在容器内；不要让脚本写入宿主机路径。
- 不要把 Base64 解码本身作为主要难点，重点是发现凭据与第二服务的关联。

**建议：** P2。适合 Intermediate 多 Web 面板发现式体验，但原题初始 SQLi 较直白。

## 47. 第十六轮组合对比

| 组合 | 核心应用/服务 | 关键发现过程 | 难度 | 当前建议 |
|---|---|---|---|---|
| C93 | Node.js + PDFKit + wkhtmltopdf + Ruby | PDF 元数据识别真实渲染器 | Intermediate | P1 |
| C94 | Blaze Web + 第二管理面 + SSH + tar | SQLi 凭据线索引导发现第二 Web 服务 | Intermediate | P2 |

以上设计来自完整 PG 原题的公开攻击路径，尚未在 TryToPwn 镜像中独立复现。
---

## 48. 第十七轮组合研究：近期 HTB 多服务、后台任务与内部 API 原题（Round 17）

### C95 — Markdown Report / Admin Browser / Internal File Read

**参考原题：** HTB Alert（Easy / Linux）。

- Markdown Viewer 接受用户上传并生成共享链接；管理员审核联系表单中的链接。
- Blind XSS 让攻击者获得管理员浏览器上下文，再结合应用的内部文件读取功能取得 SSH 凭据。
- 取得 SSH 后，Root 加载一个攻击者可写的 PHP 配置文件，形成高权限执行。

**组合价值：** Markdown 渲染、管理员审核、文件读取和 Root 配置加载存在连续信任边界。适合拆成 Markdown/XSS、文件读取、SSH、Root include 四个 Challenge。

**Docker Gate：** 固定 Markdown 渲染库、管理员 bot 和 PHP 配置加载方式；如果需要浏览器自动化，评估资源成本；CI 只检查应用和 bot 正常启动，不做 Worker 攻击链。

**建议：** P1 Easy 浏览器信任边界题。

### C96 — Support Form / Blind XSS / Dashboard Command / Sudo Relative Path

**参考原题：** HTB Headless（Easy / Linux）。

- Werkzeug 报告表单保存请求内容和请求头；管理员浏览报告时，恶意 User-Agent 在浏览器中执行。
- 管理员 Cookie 打开 Dashboard，日期参数进入系统命令。
- 普通用户获得 Shell 后，sudo 脚本从当前工作目录调用相对路径脚本，造成 Root 执行。

**组合价值：** 管理员浏览器信任、Cookie、后台命令处理和 sudo 脚本路径解析自然衔接。

**Docker Gate：** 管理员浏览器触发必须真实；命令注入与 sudo 脚本在非 root 用户边界内运行；相对路径行为需固定工作目录和脚本调用方式。

**建议：** P1 Easy，适合多个 Web/Linux Challenge。

### C97 — DNS AXFR / SMB Credential / PHP Include / Python Module Hijack

**参考原题：** HTB FriendZone（Easy / Linux）。

- TLS 证书识别域名，DNS AXFR 暴露多个 VHost。
- SMB 共享分别提供凭据和可写目录；玩家需关联共享映射到服务器真实文件路径。
- 管理 VHost 的 PHP include 加载 SMB 可写目录中的文件，取得 www-data。
- 后续数据库配置提供系统用户凭据；Root 任务导入 world-writable Python 模块。

**组合价值：** DNS、SMB、VHost、PHP 和 Python cron 是真实文件系统关系，不是独立漏洞堆叠。

**Docker Gate：** BIND、Samba、Apache/PHP 和 Cron 必须由同一目标主机提供；Samba share 的实际路径与 PHP include 根路径需要一致；Python 模块导入路径及 Cron 权限固定。

**建议：** P1，极适合多服务单机综合题。

### C98 — Android APK / Swagger API / Log Path Traversal / Backup

**参考原题：** HTB Instant（Medium / Linux）。

- Web 服务提供 Android APK；逆向 APK 后发现隐藏 Swagger/API VHost 和客户端硬编码认证信息。
- Swagger 日志接口存在路径穿越/任意文件读取，获取 SSH 身份材料。
- Root 阶段分析 Solar-PuTTY 备份并恢复其中的凭据。

**组合价值：** 移动端应用只是信息来源，实际攻击目标仍是同机 Web API、日志文件和系统身份。可拆为 APK 静态分析、API 发现、文件读取、SSH、备份解密。

**Docker Gate：** 不需要 Android 模拟器；APK 作为静态附件即可。API 和日志处理必须真实；备份文件与系统用户凭据需由同一初始化流程生成。

**建议：** P1/P2，适合中级并拓展移动端侦察。

### C99 — Double Decode LFI / PHP Deserialization / PostgreSQL / Certificate CN

**参考原题：** HTB BroScience（Medium / Linux）。

- 图片处理端点存在双重 URL 解码，绕过一次路径过滤后读取 PHP 源码。
- 注册激活码由时间种子生成，随后主题 Cookie 使用不安全 PHP 反序列化。
- 反序列化 gadget 写入 Webroot，形成 Web foothold。
- PostgreSQL 凭据关联 SSH 用户；Root Cron 将证书 CN 传给 Shell，产生命令注入。

**组合价值：** 同一 PHP 应用涉及编码、随机数、序列化和数据库；证书处理再连接系统自动化。

**Docker Gate：** 固定 PHP 版本、序列化类和 PostgreSQL；时间种子机制需考虑时钟与 CI 稳定性；证书 CN 进入 Cron 的真实调用链必须固定。

**建议：** P1 高级 PHP 综合题。

### C100 — Admin XSS / Log Traversal / Image Processing / Encrypted Backup

**参考原题：** HTB Imagery（Medium / Linux）。

- 图片/报告应用的 Blind XSS 获取管理员会话。
- 管理功能提供日志下载，路径穿越读取配置和数据库文件。
- 图片裁剪参数进入外部图像处理命令，造成命令注入。
- 加密备份恢复出旧账户数据，Root Cron 提供最终权限路径。

**组合价值：** 自定义业务应用有多个自然相关的功能：报告审核、日志下载、图片处理、备份恢复。适合多个 Challenge 共用一台应用。

**Docker Gate：** 固定图片处理程序和参数拼接方式；加密备份需可重复生成；Cron 脚本的文件权限与执行间隔固定。

**建议：** P1。适合一台多 Challenge 的业务应用 Lab。

### C101 — SSRF / Internal Flask API / Git History / GitPython

**参考原题：** HTB Editorial（Easy / Linux）。

- 图书封面 URL 预览功能允许 SSRF，访问 localhost 内部 Flask API。
- 内部 API 返回开发凭据；用户目录 Git 历史中留有生产凭据。
- 生产用户 sudo 运行 GitPython clone 脚本，ext:: 协议调用触发 Root。

**组合价值：** 这是 SSRF → 内部 API → 凭据 → Git 历史 → 开发运维工具的清晰链条。

**Docker Gate：** Flask 内部 API 必须仅绑定 loopback；SSRF 的 URL 解析/过滤必须使用真实应用代码；GitPython 版本和 sudo 脚本配置固定。

**建议：** P1。可作为 SSRF 与内部服务发现的优质原题。

### C102 — Full-Read SSRF / Internal marimo / WebSocket / PackageKit TOCTOU

**参考原题：** HTB Cohort（Hard / Linux）。

- 客户端分析站的 Report Source Validator 存在全读取 SSRF。
- 访问内部 `/status` 后发现 marimo 服务及其未认证 WebSocket/终端功能。
- 最终通过已安装的易受影响 PackageKit 包和 TOCTOU 竞态取得 Root。

**组合价值：** 真实体现 SSRF 不是直接 RCE，而是发现内部分析平台；内部 WebSocket 服务和系统包管理竞态是两个不同层次。

**Docker Gate：** marimo 必须真实运行并绑定 loopback；WebSocket RCE 要确认版本/配置；PackageKit TOCTOU 需验证可重复性与容器内边界。若竞态不稳定，保留前半段作为独立 Challenge，不强行实现 Root 阶段。

**建议：** P1 高难度候选，竞态可行性为关键 Gate。

### C103 — WordPress Admin Bot / Stored XSS / Internal OCR Service

**参考原题：** HTB MakeSense（Medium / Linux）。

- WordPress 自定义主题的 JavaScript 包含客户端加密逻辑和可逆密钥。
- 管理员审核 bot 查看存储的联系表单内容时触发 Stored XSS。
- XSS 利用管理员上下文进入主题/插件管理，取得 www-data。
- SSH 用户凭据与数据库配置关联；Root 运行的 localhost OCR 服务将用户可控文件名写入自己的 PHP docroot，形成执行。

**组合价值：** WordPress 不是终点；管理员 bot、客户端加密、SSH 和内部 OCR 服务形成完整链。

**Docker Gate：** 固定 WordPress、主题和浏览器 bot；OCR 服务必须真实处理文件并绑定 loopback；输出文件名/路径与 Root docroot 关系需要按原题核实。

**建议：** P1，适合中级多阶段综合题。

### C104 — NFS / Mail / OpenSTAManager / OliveTin

**参考原题：** HTB Enigma（Easy / Linux）。

- NFS 导出包含入职文档和初始邮件凭据。
- 邮件服务中的账户关系与密码复用指向 OpenSTAManager 管理应用。
- OpenSTAManager 漏洞取得 Web 用户；数据库凭据关联 SSH 用户。
- SSH 隧道访问仅本机可达的 OliveTin 自动化面板，利用命令参数处理缺陷取得 Root。

**组合价值：** NFS、IMAP/POP3、Web ERP、数据库和 localhost 自动化面板共享真实身份/业务资料；Web 并不是第一入口。

**Docker Gate：** NFS、邮件、ERP、数据库和 OliveTin 需在同一目标主机边界内；固定各服务版本、用户数据和邮件内容；内部 OliveTin 只能绑定 loopback。

**建议：** P1。非常符合 service-first 多应用综合题。

### C105 — Anonymous FTP / Java SOAP / XOP File Read / Hoverfly / Internal SysWatch

**参考原题：** HTB DevArea（Medium / Linux）。

- 匿名 FTP 暴露员工服务 JAR；分析 JAR 和 WSDL 后发现 Apache CXF SOAP 服务。
- XOP/MTOM 文件读取漏洞读取 Hoverfly systemd unit，提取管理凭据。
- Hoverfly middleware RCE 取得初始 Shell。
- 本机 SysWatch 管理服务通过 SSH 隧道访问，应用源码/配置泄露会话密钥；命令注入与 symlink 检查缺陷组合完成 Root 文件读取。

**组合价值：** FTP → JAR 逆向 → SOAP → 内部服务代理 → loopback 管理面，发现过程非常丰富，且多个组件之间有真实配置和凭据关系。

**Docker Gate：** 固定 Java、Apache CXF、Hoverfly 和 SysWatch 版本；FTP/JAR/SOAP 服务必须在同一目标主机；SysWatch 仅绑定 loopback；Root 阶段使用文件读取型 Flag 设计时需确认 Challenge 目标与权限边界。

**建议：** P1。属于本轮最值得研究的服务型综合原题之一。

### C106 — Samba Printer / rclone / Wide Links / systemd

**参考原题：** HTB Abducted（Medium / Linux）。

- Samba 打印子系统存在命令注入，打印任务名进入未正确转义的 Shell 路径。
- rclone 配置提供下一阶段远程存储凭据。
- Samba wide links 与 force user 共享配置形成跨用户文件写入/SSH Key 路径。
- 最后通过 systemd/Polkit 权限配置完成 Root。

**组合价值：** 纯服务入口，不依赖 Web；可作为 TryToPwn 服务型综合题，训练 SMB 打印、备份配置、共享路径和系统服务关系。

**Docker Gate：** Samba 打印服务和 CUPS/打印后端版本需锁定；共享目录必须在同一目标文件系统；systemd/Polkit 在 Docker 内运行的可行性需评估。若需要完整 systemd 容器或额外特权，不符合当前约束则只保留前半段。

**建议：** P2 服务型参考，不强行归入 Web 分类。

## 49. 第十七轮组合优先级

| 优先级 | 组合 | 关键价值 |
|---|---|---|
| P1 | C97 FriendZone | DNS + SMB + VHost + PHP include，跨服务关系清楚 |
| P1 | C105 DevArea | FTP + JAR + SOAP + Hoverfly + loopback SysWatch |
| P1 | C104 Enigma | NFS + Mail + ERP + DB + localhost OliveTin |
| P1 | C101 Editorial | SSRF + 内部 API + Git 历史 + GitPython |
| P1 | C103 MakeSense | Admin bot + Stored XSS + 内部 OCR |
| P1 | C100 Imagery | XSS + 日志读取 + 图片处理 + 备份 + Cron |
| P1 | C102 Cohort | Full-read SSRF + WebSocket 内部服务 + TOCTOU |
| P1 | C95 Alert / C96 Headless | Easy 浏览器信任与后台任务 |
| P1/P2 | C98 Instant / C99 BroScience | Android/API 与高级 PHP 处理链 |
| P2 | C106 Abducted | SMB 打印服务与系统服务链；非 Web 入口 |

以上组合均来自完整 HTB 原题的公开攻击路径。正式设计前仍需核对镜像版本、真实服务拓扑、运行用户和单机 Docker 可行性。
---

## 50. 第十八轮组合研究：VulnHub 多服务与内部目录服务（Round 18）

### C107 — SMB Credential Discovery → Hidden WordPress → Mail-Masta LFI

**参考原题：** VulnHub Symfonos 1。

- SMB anonymous share 暴露 `attention.txt` 等凭据/业务线索。
- 共享目录中的密码与其他 SMB share、隐藏 WordPress 路径关联。
- WordPress 插件 Mail-Masta 存在未认证 LFI。
- LFI 读取本机邮件文件，进一步关联账户恢复/WordPress 管理权限。
- 后续从 Web foothold 进入 Linux 权限阶段。

**组合价值：** SMB、文件、邮件和 WordPress 不是并列摆放，而是共享账户/邮件线索；适合多 Flag：SMB 情报、隐藏站点发现、LFI、Web 用户、系统权限。

**Docker Gate：** SMB 与 Apache/PHP/WordPress 需共享真实文件/凭据；Mail-Masta 插件版本及 LFI 路由需固定；邮件文件和账户恢复流程需可重复初始化。

**建议：** P1。作为 SMB→Web 的入门/中级综合靶机。

### C108 — Shellshock CGI → FTP Traffic / Credential Discovery

**参考原题：** VulnHub Symfonos 3。

- HTTP 多层目录枚举发现隐藏 CGI-BIN underworld 路径。
- CGI 脚本存在 Shellshock，获得初始 Shell。
- 系统中有 FTP 服务和定时/后台脚本发送数据；观察 FTP 明文流量可发现后续凭据或命令线索。
- 后续用户切换与 Root 路径需要按原题服务配置核实。

**组合价值：** Web 目录发现与 CGI 漏洞之后，玩家需要转向 FTP 协议和流量分析；不是单纯 Shellshock 练习。

**Docker Gate：** CGI 必须由真实 Bash/HTTP Server 调用；固定易受影响 Bash 版本或可验证的受影响行为；FTP 与后台脚本在同一目标网络栈运行；若流量捕获依赖额外网络权限，优先设计可观察的 FTP 服务端日志/文件数据而不是要求 privileged。

**建议：** P2。先复核后半段原题预期路径，避免把 Writeup 中未完整记录的细节写成正式攻击链。

### C109 — PHP LFI / SSH Log Poisoning → Localhost Flask Service

**参考原题：** VulnHub Symfonos 4。

- Web 参数 `file` 存在 LFI，可读取 `/var/log/auth.log`。
- SSH 用户名字段可写入 PHP 代码，借助 SSH 登录日志形成 log poisoning。
- 取得 Web Shell 后，从 Web 源码读取数据库凭据。
- 进程枚举发现只监听 localhost 的 Flask 应用，应用使用 jsonpickle 反序列化 Base64 Cookie。
- 利用内部应用的反序列化边界完成 Root 阶段。

**组合价值：** 非常符合“外部 Web → 系统日志 → 数据库 → localhost 内部 Web 服务”的发现式链条。可拆为 LFI、日志投毒、配置/DB 凭据、内部服务发现、反序列化等 Challenge。

**Docker Gate：** SSH、Apache/PHP、MySQL/数据库和 Flask 必须属于同一目标主机；auth.log 必须由真实 sshd 产生；Flask 仅绑定 127.0.0.1；jsonpickle 版本/类加载行为固定；不要为简化部署将 Flask 放到另一台目标容器。

**建议：** P1。优先研究的内部服务综合题。

### C110 — File Read → LDAP Credentials → SSH → DPKG

**参考原题：** VulnHub Symfonos 5。

- PHP `url` 参数允许读取本地文件或 file URI。
- 读取 Web 管理页面源码得到 LDAP 管理凭据。
- 通过 LDAP 枚举目录对象，发现系统用户凭据。
- 使用 SSH 建立用户会话。
- sudo 允许执行 dpkg，利用真实包安装生命周期脚本形成 Root。

**组合价值：** Web 文件读取带来 LDAP 凭据，LDAP 再成为 SSH 用户发现/身份来源；很适合 Web 与目录服务结合。

**Docker Gate：** LDAP 必须是真实目录服务，Web 页面读取到的凭据必须能认证该 LDAP；目录中的用户/SSH 账户需要一致；dpkg sudoers 和包安装脚本在目标容器内运行。

**建议：** P1。适合中级多服务、多 Flag 单机靶机。

### C111 — Anonymous FTP / ProFTPD mod_copy / Multi-Service Host

**参考原题：** VulnHub Digitalworld.local Joy。

- FTP anonymous 可访问并上传到特定目录；目录中存在版本控制/运维说明。
- SMB、HTTP 和邮件服务同时开放，FTP 配置/版本线索帮助识别 ProFTPD mod_copy 攻击面。
- 利用 mod_copy 的文件复制能力取得初始访问。
- 用户目录中的秘密文件提供凭据或脚本线索；自定义 sudo 脚本形成 Root 阶段。

**组合价值：** 多服务枚举、FTP 版本隐藏、配置文件和用户文件线索组成自然链；比单纯 FTP 暴露更有综合训练价值。

**Docker Gate：** 固定 ProFTPD 受影响版本/模块和真实 FTP 配置；匿名上传路径、SMB share、Web 根目录之间的文件关系必须真实；自定义 sudo 脚本有源码并限定容器内影响。

**建议：** P1。值得研究原题并提取多服务组织方式。

### C112 — Hidden Web Pages / File Disclosure / Restricted SSH / User Pivot

**参考原题：** VulnHub Digitalworld.local Development。

- HTTP 8080 提供 HTML 页面列表，源码和隐藏页面暴露更多路径。
- SiTeFiLo 登录/文件处理组件存在敏感文件披露，获取用户密码哈希并恢复账户。
- SSH 登录后进入 restricted shell，需要理解受限命令环境和 Python 行为。
- 用户切换后通过 sudo Vim/Nano 配置完成 Root。

**组合价值：** 隐藏页面、源码、文件披露、受限 Shell 和多用户 sudo 形成完整过程；适合多个 Challenge 分阶段。

**Docker Gate：** 锁定旧版 SiTeFiLo 组件和 PHP 环境；restricted shell 必须由真实 shell 配置/命令限制实现；用户之间的文件权限和 sudoers 必须真实。

**建议：** P1/P2。适合中级 Linux + Web 综合题。

### C113 — WordPress LFI / PHP Filter / AES Helper via Sudo

**参考原题：** VulnHub Prime: 1。

- WordPress/隐藏页面侦察发现 PHP 图片处理参数。
- PHP Filter LFI 读取用户文件和应用源码，发现 Web foothold 线索。
- 获得 Web 用户后，sudo 允许运行自定义 AES 解密辅助程序。
- 分析程序输入/密钥/密文关系得到 Root 权限。

**组合价值：** LFI 不只是读配置，而是辅助理解应用和加密辅助程序；后半段可独立设计成一个 Linux 程序审计 Challenge。

**Docker Gate：** 固定 PHP 版本和 Filter 行为；AES helper 必须是真实程序，固定编译/解释环境；仅保留原题预期的 AES/sudo 路径，不采用旧内核漏洞的非预期解法。

**建议：** P2。作为 Web LFI + 本机程序分析参考。

## 51. 第十八轮组合优先级

| 组合 | 主要服务/技术 | 难度方向 | 研究优先级 |
|---|---|---|---|
| C109 Symfonos 4 | PHP LFI / SSH log / DB / localhost Flask/jsonpickle | Intermediate | P1 |
| C110 Symfonos 5 | PHP file read / LDAP / SSH / dpkg | Intermediate | P1 |
| C111 Joy | FTP / SMB / HTTP / ProFTPD / sudo script | Intermediate | P1 |
| C107 Symfonos 1 | SMB / WordPress / Mail-Masta / mail | Intermediate | P1 |
| C112 Development | Hidden Web / file disclosure / restricted SSH / sudo | Intermediate | P1/P2 |
| C108 Symfonos 3 | CGI Shellshock / FTP traffic | Intermediate | P2 |
| C113 Prime: 1 | WordPress / PHP Filter / AES helper | Intermediate | P2 |

本轮组合均来源于完整 VulnHub VM 原题。正式设计前仍需核对官方镜像版本、服务配置、原题预期解法与当前 Docker 单目标边界。
---

## 52. 第十九轮组合研究：VulnHub 多 Web 服务、端口敲门与非典型服务链（Round 19）

### C114 — XXE File Read → Secondary Tornado App → SSTI

**参考原题：** VulnHub Hacker Kid。

- 对外 Apache Web 应用存在 XML 输入处理问题，XXE 可读取本机文件。
- 文件读取发现 Python/Tornado 应用的凭据或配置。
- 端口枚举发现 9999 上的第二个 Web 登录应用。
- 登录后 name 参数进入 Tornado 模板上下文，形成 SSTI。
- 初始 Shell 后，利用 sys_ptrace capability 与本机进程关系完成高权限阶段。

**组合价值：** XXE 的主要价值是发现另一套 Web 应用；两个服务使用不同技术栈，适合多个 Challenge：XML 处理、凭据发现、第二 Web 应用、Tornado SSTI、Linux capability。

**Docker Gate：** Apache/PHP 与 Tornado 必须同属一个目标主机；Tornado 端口可对外或按原题绑定策略；sys_ptrace capability 需要在容器内验证，不允许授予影响宿主机的额外权限；若必须 `--cap-add=SYS_PTRACE` 才可复现，需确认 Worker 隔离策略允许，否则仅保留 Web 阶段。

**建议：** P1。很适合 Easy/Intermediate 之间的双 Web 应用综合题。

### C115 — SMB / Port Knocking → RIPS LFI → Tomcat Manager

**参考原题：** VulnHub Digitalworld.local Mercy。

- 通过 8080 Tomcat 页面和 SMB 信息发现系统用户、配置路径及端口敲门线索。
- 按 knockd 配置顺序敲门后，原本不可见的 HTTP 服务开放。
- 隐藏的 RIPS 0.53 代码审计应用存在 LFI。
- LFI 读取 Tomcat 用户配置，发现 Manager 账户。
- Tomcat Manager 部署 WAR 获得 Web Shell；后续切换用户并利用 Root 定时脚本。

**组合价值：** 端口敲门不是孤立谜题，而是将 SMB/服务配置发现与隐藏 Web 面连接起来；RIPS 的文件读取又引导发现 Tomcat 管理面。

**Docker Gate：** knockd/firewall 规则、Tomcat 和 Apache/PHP 必须在同一目标网络命名空间；容器内防火墙/端口动态开放行为需评估。若容器网络无法安全稳定模拟端口敲门，可改为同机 loopback-only 服务发现，不伪造外部端口状态。

**建议：** P1。跨服务发现体验非常好，网络实现是关键 Gate。

### C116 — HTTP/3 Virtual Host → Joomla → Internal Resource Fetcher → MySQL

**参考原题：** VulnHub Nagini。

- Web 服务包含 HTTP/3/QUIC VHost，需通过域名和协议识别隐藏 Joomla 站点。
- Joomla 页面提供 internalResourceFetcher 功能，服务端会请求用户指定资源。
- 通过 SSRF/Gopher 与 MySQL 协议交互，进一步获取数据库/管理员认证信息。
- Joomla 管理面可编辑模板，取得 Web Shell；后续多个用户和 Flag 形成权限阶段。

**组合价值：** HTTP/3 是入口识别特点；SSRF 不直接拿 Shell，而是连接内部数据库服务，体现协议层转换和服务发现。

**Docker Gate：** HTTP/3/QUIC 需要 UDP 端口映射和 TLS/证书配置；Gopher SSRF 需确认 PHP/HTTP 客户端的真实协议支持；MySQL 仅作为同机内部服务；若当前 Worker/平台入口不支持 UDP/QUIC，不能假称复现完整原题。

**建议：** P2 高特色候选。先验证平台对 UDP/QUIC 的支持，再决定是否采用。

### C117 — SeedDMS → Configuration Disclosure → MySQL → Document Upload

**参考原题：** VulnHub HackMePlease。

- 页面 JavaScript/目录枚举发现 SeedDMS 5.1.22 安装路径。
- 配置目录暴露 settings.xml，读取数据库连接信息。
- 连接 MySQL 后修改/恢复管理员账户。
- SeedDMS 文档上传功能处理恶意文件，触发 PHP 执行。
- 后续利用应用用户的 sudo 配置完成 Root。

**组合价值：** 文档管理业务、配置泄露、数据库身份和上传处理自然关联；Challenge 可以覆盖配置文件保护、数据库账户、文档上传与 Linux 权限。

**Docker Gate：** 固定 SeedDMS 版本、PHP/数据库兼容版本和文件存储布局；上传后执行行为必须来自真实 Web Server/PHP Handler；不能将数据库作为独立目标主机；管理员账户和 Flag 数据由初始化逻辑创建。

**建议：** P2。原题路径较直接，适合提取文档管理服务场景。

### C118 — Anonymous FTP Backup → IRC Credential Exchange → SSH → Service Control

**参考原题：** Digitalworld.local Torment。

- Anonymous FTP 暴露系统包/配置备份和历史文件。
- 从备份中还原 IRC/ngIRCd 服务配置与频道/身份线索。
- 连接 IRC 服务后，聊天室/频道消息提供用户 SSH Key 和口令材料。
- SSH 进入后发现 Apache 以 Root 身份运行，且普通用户可 sudo 重启服务。
- 利用服务配置和 Web 文件形成高权限执行路径。

**组合价值：** FTP 与 IRC 之间通过备份配置和聊天室信息关联，随后再连接 SSH 与 Apache 服务控制；非典型服务入口，适合高级枚举。

**Docker Gate：** FTP、ngIRCd、SSH、Apache 和 systemd 服务控制必须在同一目标主机边界；如果需要完整 systemd 或 root-run Apache，需评估容器 PID 1/服务管理方式。不得通过 privileged 容器或宿主机挂载实现。

**建议：** P1/P2。服务链独特，但 Root Apache 运行方式需要安全重构。

### C119 — Hidden Blog / Encoded Clue / WordPress Plugin Execution / SUID

**参考原题：** VulnHub Dobby。

- 隐藏目录和日志文件提供账户/路径线索。
- WordPress 博客文章包含 Brainfuck 编码内容，解码后关联登录凭据。
- 启用 Hello Dolly 插件并编辑插件文件，获得 Web 执行。
- www-data 环境存在 SUID find/base32，分别提供提权与文件读取能力。
- 后续用户切换后获得额外 Flag。

**组合价值：** 隐藏内容、编码线索、CMS 管理功能与 Linux SUID 工具结合；适合 Easy 多 Flag 题，但不应把 Brainfuck 解码本身做成唯一门槛。

**Docker Gate：** 固定 WordPress/PHP 版本和插件编辑能力；SUID 文件权限必须由镜像构建/初始化正确设置；容器内 SUID 不能影响宿主机；多个 Flag 与用户目录权限需要真实对应。

**建议：** P2。适合初级多 Challenge，但需要避免单纯复制过于直接的 GTFOBins 路径。

## 53. 第十九轮组合关系分析：哪些原题可以共享一个单机设计模式

本节不是把原题机械合并，而是识别可复用的真实关系结构。相同模式可以借鉴，但每个新 Lab 仍需有独立业务背景和合理的组件关系。

### C120 — 外部文件/共享服务 → Web 应用发现

**参考原题：** FriendZone（C97）、Symfonos 1（C107）、Joy（C111）、Torment（C118）。

- SMB/NFS/FTP 共享中的文档、备份、配置或邮件提供 Web 应用线索。
- 玩家从服务枚举和文件内容发现 VHost、CMS、管理端或应用路径。
- 后续通过共享目录映射、配置凭据或应用身份关系进入 Web。

**可组合方式：** 一个单机目标同时提供 SMB/FTP 与一个 Web 应用；共享文件明确包含该应用的运维备份、邮件或配置副本，应用账户/目录与共享文件存在真实联系。

**不应做：** 仅仅开放 SMB + HTTP，却没有文件/身份关系；或者把两台原题的入口并列摆放而没有共同业务背景。

### C121 — Web Foothold → Database/Configuration → Loopback-only Service

**参考原题：** Interpreter（C91）、Symfonos 4（C109）、Enigma（C104）、DevArea（C105）、MakeSense（C103）。

- 外部 Web/API foothold 暴露应用配置、数据库凭据或内部服务端口。
- 玩家通过 SSH/本地枚举发现 127.0.0.1 监听的管理/API/自动化服务。
- 内部服务拥有独立的认证/命令处理缺陷，形成下一阶段。

**可组合方式：** 对外 Web、真实数据库、SSH 和 loopback 服务都放在同一目标网络命名空间；内部服务只监听 127.0.0.1，玩家必须通过目标主机上的 Shell/SSH 才能访问。

**不应做：** 把 localhost 服务部署到另一容器却称其为同一主机内部服务；通过题目说明直接告知内部端口。

### C122 — 真实文件处理流水线 → 不同组件漏洞阶段

**参考原题：** VariaType（C90）、Proving-Grounds-CTF-200-01（C93）、Imagery（C100）、ProStore（C87）。

- 用户上传/提交文件或内容。
- 前端应用将其传递给字体、PDF、图片、日志或业务转换工具。
- 不同处理阶段使用不同真实组件，漏洞影响由文件流和权限边界传递。

**可组合方式：** 选择一个统一业务流程（例如文档归档、图片审核或报表生成），让同一输入对象依次经过 2–3 个真实处理组件。每个组件运行用户不同，形成自然权限边界。

**不应做：** 将无关 CVE 拼成组件清单；用模拟脚本代替真实 parser/converter；无理由地把所有处理程序都以 Root 运行。

### C123 — 目录/邮件/数据库身份 → SSH 与用户切换

**参考原题：** Symfonos 5（C110）、Symfonos 1（C107）、Enigma（C104）、Photographer（C86）。

- Web/共享文件/邮件暴露一个服务身份或应用账户。
- LDAP、数据库或邮件系统提供进一步用户/凭据关系。
- 通过 SSH 建立稳定用户会话，再按 sudo、计划任务或本机服务权限深入。

**可组合方式：** 只选择一个身份源（LDAP、数据库或邮件）作为主要凭据权威，其他应用真正复用该身份或由初始化脚本同步账户，避免凭据散乱。

**不应做：** 同一靶机放置多组互不相关的明文密码；要求学员对多个无关服务暴力破解。

### C124 — 管理员浏览器/后台任务 → 内部数据或执行边界

**参考原题：** Alert（C95）、Headless（C96）、MakeSense（C103）、Imagery（C100）。

- 用户提交报告、Markdown、图片或联系内容。
- 后台管理员/审核 Bot 以更高权限打开内容。
- XSS 影响管理员会话，进一步触发应用内部文件读取、管理功能或后台任务。

**可组合方式：** 让后台审核功能成为真实业务流程的一部分；管理员浏览器的会话、权限和内部访问范围应与普通用户不同。

**不应做：** 仅为了触发 XSS 而加入无业务意义的浏览器 Bot；把管理员 Cookie 直接作为唯一 Flag。

### 53.1 组合模式的推荐优先级

| 模式 | 研究价值 | 代表原题 | 推荐用途 |
|---|---|---|---|
| C121 Loopback 内部服务 | 极高 | Interpreter、Symfonos 4、Enigma、DevArea | 中高级综合题 |
| C120 共享服务发现 Web | 极高 | FriendZone、Symfonos 1、Joy、Torment | 入门到高级 |
| C122 文件处理流水线 | 高 | VariaType、PDF CTF、Imagery、ProStore | 中高级 Web |
| C123 身份与凭据链 | 高 | Symfonos 5、Enigma、Photographer | 中级 Linux/服务 |
| C124 管理员浏览器边界 | 高 | Alert、Headless、MakeSense、Imagery | 初级到高级 Web |

本轮模式分析只提供设计参考，不把 C120–C124 视为已批准的具体靶机。
---

## 54. 第二十轮组合研究：TLS 密钥恢复、代理访问边界与后台任务（Round 20）

### C125 — Employee Portal / Keystore / TLS PCAP / Tomcat Manager

**参考原题：** VulnHub Breach:1。

- 外部 Web 页面与员工门户通过源码注释、邮件和个人资料提供分散线索。
- 邮件/页面给出 Java KeyStore 文件和口令线索；玩家需要识别 JKS/私钥用途。
- 网站提供 TLS 流量 PCAP，使用提取的私钥解密后可看到此前加密的 Tomcat Manager 请求。
- 从解密流量恢复 Manager 认证信息，进入隐藏管理端点并部署 Java WAR。
- Shell 后从用户资料/权限配置发现可 sudo 执行的 tee 与 Root 定时清理脚本，形成 Root 阶段。

**组合价值：** 这是非常好的“信息不是直接给答案，而是多个工件互相解释”的题目：邮箱、KeyStore、PCAP、TLS、Tomcat Manager、Java WAR 和 Cron。可以拆分为证书/密钥识别、TLS 流量分析、管理端点发现、Java 部署、后台任务权限五个 Challenge。

**Docker Gate：**
- 固定 Java/Tomcat 版本、TLS 配置和 KeyStore 格式；PCAP 必须与镜像中的证书/私钥严格匹配。
- PCAP 必须包含真实 TLS 会话和 Tomcat Manager 请求，不能伪造为明文文本文件。
- Tomcat Manager 认证与 WAR 部署必须真实运行；不使用仅回显的假管理端点。
- tee sudoers 与 Root 定时任务必须由真实 cron/systemd timer 执行；文件权限按原题关系设置。
- 所有服务、PCAP、KeyStore、用户和定时任务属于同一目标主机。

**建议：** P1。适合 Beginner–Intermediate 的综合信息收集与协议分析题，独特性很高。

### C126 — SQLi / Squid Proxy / Filtered SSH / Restricted Shell

**参考原题：** VulnHub SkyTower。

- 登录页面 SQL Injection 取得用户凭据。
- 目标 SSH 端口对外被过滤，但同机 Squid Proxy 可转发到 SSH 服务。
- 玩家需要通过代理访问 SSH，并发现登录 Shell 的 `.bashrc` 限制。
- 读取 Web 应用数据库配置，发现其他用户凭据并切换身份。
- sudo 只允许 cat/ls，最终通过受限文件读取完成目标。

**组合价值：** 把 Web SQLi 与网络访问路径、代理转发和 Shell 限制联系起来；可考察代理链、端口过滤、用户身份和 sudo 命令参数。

**Docker Gate：**
- Squid 与 SSH 必须在同一目标主机/网络命名空间中；不能将代理部署成独立目标。
- 外部防火墙过滤规则与代理访问规则需可重复，容器网络中若不能稳定模拟，应在单机内部用真实 ACL/服务绑定方式重构。
- SSH 登录限制必须由真实 shell 配置/启动文件实现。
- sudo cat/ls 规则应严格限制参数/路径，不允许意外获得完整 Root Shell。

**建议：** P2。适合网络基础与 Web 结合的中级题，但最终目标路径的教学价值需要重新设计。

### C127 — WordPress File Manager / Database / Backup Cron

**参考原题：** VulnHub HarryPotter: Aragog。

- WordPress 位于非根路径，目录枚举发现站点。
- File Manager 插件的受影响版本提供文件管理/执行能力。
- 应用配置与隐藏文件提供 MySQL 凭据；数据库中存在其他用户的认证材料。
- 通过用户切换发现 Root 运行的备份脚本，脚本处理 Web 上传目录中的文件。

**组合价值：** CMS 管理插件、数据库、系统账户和 Root 备份流程具有业务联系；可拆分 WordPress 发现、插件攻击面、数据库数据、用户切换、备份任务。

**Docker Gate：**
- 固定 WordPress/PHP/插件版本；插件必须真实安装并启用。
- 数据库和用户账户通过镜像初始化；避免把静态破解密码作为唯一推进方式。
- 备份任务必须真实运行，且只处理目标容器内的指定目录。
- Root 脚本的输入目录/文件权限必须精确控制。

**建议：** P2。适合 Easy–Intermediate 的多 Flag CMS/Linux 题，优先级低于 Breach:1。

## 55. 第二十轮新增组合模式

### C128 — Encrypted Traffic Artifact → Hidden Management Interface

**参考原题：** Breach:1；可与其他真实原题中的隐藏管理服务设计进行比较，但不可机械合并。

- 玩家先发现一个加密流量文件、证书或 KeyStore，而不是直接获得管理端点。
- 通过证书格式、私钥、TLS 会话恢复出此前不可见的 HTTP 请求和服务路径。
- 从流量中识别管理平台、认证过程和版本，再进入真实管理面。

**可组合方式：** 同一目标主机提供员工门户、TLS 证书/KeyStore、PCAP 和真实管理面；PCAP 中的服务请求必须对应实际运行的管理服务。

**不应做：** 仅把密码写进 PCAP；提供与实际服务无关的虚构流量；把 PCAP 解密步骤做成纯密码谜题。

**适用方向：** 协议分析、TLS、证书管理、Web 管理面发现。

## 56. 第二十轮组合优先级

| 组合 | 主题 | 难度 | 优先级 |
|---|---|---|---|
| C125 Breach:1 | KeyStore / TLS PCAP / Tomcat Manager / Cron | Beginner–Intermediate | P1 |
| C126 SkyTower | SQLi / Squid / Filtered SSH / Restricted Shell | Intermediate | P2 |
| C127 Aragog | WordPress / MySQL / Backup Cron | Easy–Intermediate | P2 |
| C128 Encrypted Traffic Discovery | TLS artifact → hidden management interface | Intermediate | Pattern |

本轮组合仍以完整 VulnHub 原题为依据，未启动靶机制作。
---

## 57. 第二十一轮组合研究：SQLite 管理界面与 SSH 日志投毒（Round 21）

### C129 — phpLiteAdmin / SQLite → LFI → WordPress Config → SSH

**参考原题：** VulnHub Zico2。

- 多端口枚举发现 phpLiteAdmin 管理界面和多个 Web 应用目录。
- phpLiteAdmin 的管理凭据允许访问 SQLite 数据库；数据库中存在用户信息和业务数据。
- `view.php` 的 `page` 参数存在 LFI；结合 phpLiteAdmin 对数据库内容的写入能力，可创建包含 PHP 内容的 SQLite 数据库/记录，再通过 LFI 触发。
- 初始 Web Shell 后，从 WordPress 配置文件发现系统用户凭据。
- 最后通过 sudo tar/zip 的权限配置完成 Root。

**组合价值：** 数据库管理面不是独立摆设，它和 LFI 共享同一目标文件系统；WordPress 配置提供后续 SSH 身份。适合拆分为服务枚举、SQLite 管理、LFI、凭据发现、SSH、sudo 程序六个 Challenge。

**Docker Gate：**
- 固定 phpLiteAdmin 真实版本、PHP 版本与 SQLite 文件路径；确认数据库内容写入后能否由 PHP LFI 解释/执行，不能只按 Writeup 描述假定。
- SQLite 数据库必须是实际文件；管理面写入和 LFI 读取需要共享同一容器文件系统。
- WordPress 配置与 SSH 用户账户必须由初始化流程保持一致。
- sudo tar/zip 规则严格限制在目标容器；不使用宿主机 bind mount。

**建议：** P2。默认管理凭据降低入口难度，但数据库/LFI/WordPress 的组合有研究价值。

### C130 — LFI → SSH auth.log Poisoning → Hidden Credentials → User Pivot

**参考原题：** VulnHub Bellatrix。

- 首页源码评论提示一个隐藏 PHP 页面；该页面存在 LFI。
- 通过 LFI 读取 SSH `auth.log`，随后用 SSH 登录尝试将用户名写入日志。
- 利用日志内容与 PHP include 的交互触发命令执行。
- Web 目录中 Base64 命名的隐藏目录包含账户信息与字典文件；从中发现后续用户凭据。
- 用户切换后通过 sudo Vim 获得更高权限。

**组合价值：** LFI 的影响从读取文件扩展到日志投毒；隐藏目录再提供身份材料，形成 Web → SSH 日志 → 系统用户 → sudo 的单机链。

**Docker Gate：**
- Apache/PHP 与 OpenSSH 必须共享同一目标文件系统和真实 auth.log；SSH 登录日志的实际格式由 sshd 版本决定。
- PHP 进程必须有读取 auth.log 的权限；若为此将 Web 进程设为 Root，则设计不合格。
- 日志投毒必须由真实 SSH 认证日志与 PHP include 共同触发。
- 用户凭据和 sudoers 必须真实初始化；字典文件不能把暴力破解变成唯一门槛。

**建议：** P2。技术模式与 Symfonos 4 相近，但可用于不同的学习场景和 Challenge 组合。

## 58. 第二十一轮组合对比

| 组合 | 核心技术 | 难度方向 | 优先级 |
|---|---|---|---|
| C129 Zico2 | phpLiteAdmin / SQLite / LFI / WordPress / SSH / tar | Intermediate | P2 |
| C130 Bellatrix | LFI / SSH auth.log / PHP include / 用户切换 / sudo Vim | Medium | P2 |

本轮设计来源为完整 VulnHub 原题，不是通用漏洞应用。正式制作前必须复核数据库文件与 LFI 的真实交互、日志权限、SSH 行为和 sudoers 配置。
---

## 59. 第二十二轮组合研究：Web Terminal、FTP/PCAP 与多 Flag 入门链（Round 22）

### C131 — Hidden HTTPS File Viewer / Basic Auth / Web Terminal / SUID

**参考原题：** VulnHub Matrix v2.0。

- 目标开放多个 HTTPS 端口，其中一个 Nginx 站点的 robots.txt 暴露 `file_view.php`。
- 文件查看接口存在 LFI，可读取 Nginx Basic Auth 配置/密码哈希。
- 登录另一个 HTTPS 管理站后发现隐藏图片和 Steghide 内容。
- 通过 12320 的 ShellInABox 获得真实 Web Terminal 会话。
- 最终利用 SUID `morpheus` 程序的 awk-like 表达式处理行为获得 Root。

**组合价值：** 多 HTTPS 端口不是简单重复；LFI 提供认证材料，认证后站点提供图像线索，ShellInABox 是实际终端服务。适合分为 LFI、Basic Auth、隐写线索、Web Terminal、SUID 二进制五个 Challenge。

**Docker Gate：**
- Nginx 多 TLS vhost/端口和 ShellInABox 必须在同一目标网络命名空间。
- `file_view.php` 需要真实 LFI；认证配置文件必须是实际 Nginx/htpasswd 配置。
- Steghide 文件必须真实包含隐藏内容，密码线索需从站点业务/文件中发现。
- SUID morpheus 必须审查源码/二进制行为，确认不依赖宿主机路径；ShellInABox 以低权限用户提供真实终端。
- 原题含哈希破解，正式重构时可将哈希材料放入真实线索链，避免纯字典暴力破解成为主要门槛。

**建议：** P1/P2。特色在于多个 Web 服务与 Web Terminal，而不是漏洞复杂度。

### C132 — FTP PCAP → Hidden Web Resource → SSH → Root Cron

**参考原题：** VulnHub Tr0ll。

- FTP anonymous 提供 PCAP 文件。
- 分析 PCAP 发现隐藏目录/路径线索；Web 服务的 robots.txt 和静态资源进一步验证线索。
- 从捕获流量、文件和页面内容中关联 SSH 用户凭据。
- SSH 后发现 Root 定时执行的 Python 清理脚本对低权限用户可写。

**组合价值：** FTP 不是单独拿 Flag，而是提供网络情报工件；PCAP 与 Web 隐藏路径、SSH 和 Cron 形成连续线索。适合 Easy 级多 Flag 训练。

**Docker Gate：**
- FTP、HTTP、SSH 和 Cron 在同一目标主机；PCAP 内容必须与目标服务/历史操作对应。
- Cron 真实运行且执行间隔可控；脚本权限和用户归属必须明确。
- 避免无意义的误导目录和纯谜题噪声，保留能够通过技术证据验证的 troll 线索。

**建议：** P1。可作为入门服务枚举、PCAP 分析和 Linux 定时任务组合题。

### C133 — Multi-Service / Multi-Flag Beginner Boot2Root

**参考原题：** VulnHub Rickdiculously Easy。

- FTP anonymous 提供第一枚 Flag。
- HTTP 静态站点与 robots/目录信息提供后续线索。
- Cockpit 9090 提供独立 Web 管理面和 Flag。
- SSH 使用非标准端口；自定义 `safe` 二进制和文件线索帮助识别用户凭据。
- 多用户身份与 sudo 权限完成 Root 阶段。

**组合价值：** 重点不是高难度漏洞，而是多服务、多端口、多 Flag 的学习节奏。可以让每个 Flag 对应独立 Challenge，玩家能在 Root 之前获得阶段性反馈。

**Docker Gate：**
- FTP、HTTP、Cockpit、SSH 必须同机运行；Cockpit/systemd 依赖需评估容器兼容性。
- `safe` 二进制必须真实编译/运行并有可审查源码。
- 原题后半段包含 SSH 暴力破解；重构时优先改为由前序服务线索发现凭据，不把大字典破解作为必经门槛。
- 多 Flag 由 CI 构建阶段生成并同步 Challenge 答案；镜像运行时保持固定答案。

**建议：** P2。适合参考其多 Flag 和服务分布，不建议原样复制。

### C134 — Multi-Port Web / Restricted Shell / SSH User Pivot

**参考原题：** VulnHub Matrix v3.0。

- HTTP 静态站点包含多层 Matrix 路径和编码线索。
- 7331 端口是 HTTP Basic Auth 服务，认证后可访问数据文件/凭据。
- SSH 使用非标准端口 6464，登录后进入 restricted bash。
- Shell 中可用程序允许逃逸并恢复正常环境。
- `sudo -u trinity /bin/cp` 允许将 SSH 公钥写入下一用户 authorized_keys；Trinity 的 sudo 规则指向用户可创建的缺失 `oracle` 路径。

**组合价值：** 多端口发现、HTTP Basic Auth、受限 Shell、SSH Key 身份切换和 sudo 路径配置，是一条完整 Linux 身份边界训练链。

**Docker Gate：**
- HTTP 与 SSH 非标准端口同机；Basic Auth 与数据文件需真实关联。
- restricted bash 使用真实用户 shell 配置；不要用仅限制命令输出的假 Shell。
- SSH Key 写入与 sudo cp 必须遵循真实用户目录权限。
- 缺失 `oracle` 文件路径的父目录写权限必须精确；CI 验证 sudoers 与目录权限，而不是执行攻击链。
- 原题部分线索涉及哈希破解，正式重构时评估是否改为从 Web 文件中自然获得完整凭据。

**建议：** P2。适合中级 Linux 权限边界与用户切换题。

## 60. 第二十二轮候选比较

| 组合 | 主要价值 | 难度方向 | 建议 |
|---|---|---|---|
| C132 Tr0ll | FTP/PCAP/Web/SSH/Cron | Beginner | P1 |
| C131 Matrix v2.0 | 多 HTTPS/LFI/Basic Auth/ShellInABox/SUID | Intermediate | P1/P2 |
| C133 Rickdiculously Easy | 多服务/多 Flag/Cockpit/SSH | Beginner | P2 |
| C134 Matrix v3.0 | Basic Auth/Restricted Shell/SSH Key/Sudo Pivot | Intermediate | P2 |

以上是完整原题的组合设计储备，不代表已批准制作。
---

## 61. 第二十三轮组合研究：HTB 2025–2026 现代服务与内部应用链（Round 23）

### C135 — Squid Proxy → Internal PaperCut → Print Scripting → Root Script

**参考原题：** HTB Bamboo（Medium）。

- 外部只看到 SSH 与 Squid HTTP Proxy；通过代理枚举发现内部 PaperCut NG。
- PaperCut 认证绕过（CVE-2023-27350）取得管理访问。
- 管理功能启用 Print Scripting，触发服务端执行。
- Root 进程运行 papercut 用户家目录中的脚本，形成后续提权。

**组合价值：** 入口不是 Web 首页，而是代理服务；玩家必须理解 HTTP Proxy、内部服务发现和打印管理业务。适合分成 Proxy 枚举、PaperCut 发现、认证绕过、Print Scripting、后台脚本权限多个 Challenge。

**Docker Gate：** Squid 与 PaperCut 必须在同一目标主机/网络命名空间；PaperCut 版本与 Java 依赖需固定；确认 PaperCut 可在单容器资源预算内运行；Print Scripting 必须使用真实功能，不用假接口；Root 脚本的目录权限严格限定。

**建议：** P1。适合中级 service-first 综合题。

### C136 — Flask XML Converter / XSLT / Arbitrary Write / Cron

**参考原题：** HTB Conversor（Easy）。

- Flask 应用把用户提交的 Nmap XML 转换为 HTML。
- 源码暴露 `os.path.join` 路径拼接问题，可通过上传/文件名控制实现任意文件写入；另有 XSLT `exslt:document` 文件写入路径。
- 将 Python 脚本写入 Cron 执行目录取得 Web 用户 Shell。
- SQLite 数据库中的用户哈希用于后续 SSH 身份切换。
- Root 阶段利用 needrestart CVE-2024-48990 或 Perl 配置路径。

**组合价值：** 统一文件转换业务承载 XML、XSLT、路径拼接、后台 Cron 与系统更新工具。一个业务入口可拆多个 Challenge，而不需要多个目标实例。

**Docker Gate：** 固定 Flask、lxml/libxslt、Python 和 needrestart 版本；上传文件必须经过真实 XML/XSLT 解析；Cron 真实执行且运行用户明确；CI 验证文件路径、Cron 与 Flag 初始化。

**建议：** P1。适合 Easy 的真实文件处理链。

### C137 — Dating Website / CrushFTP / Erlang SSH

**参考原题：** HTB Soulmate（Easy）。

- 对外 PHP Dating Website 与独立 CrushFTP 服务并存。
- CrushFTP 两个认证绕过漏洞用于获取管理访问。
- 通过文件上传/处理获得 PHP Web Shell。
- Erlang SSH 服务中存在硬编码凭据；登录后可使用 Erlang 控制台完成 Root 阶段。

**组合价值：** 同一目标主机上多个真实服务、不同协议和不同身份边界；Web 站点并不是唯一攻击面。

**Docker Gate：** PHP/Apache、CrushFTP、Erlang/SSH 必须同机运行；锁定 CVE 对应版本和 Java/Erlang 依赖；验证 CrushFTP 文件写入与 PHP Webroot 的真实关系；Erlang SSH 只绑定目标主机地址。

**建议：** P1。适合 Easy–Intermediate 多服务题。

### C138 — Roundcube Mail / Authenticated Deserialization / Mail Credential Pivot

**参考原题：** HTB Outbound（Easy）。

- 题目以已获得的 Roundcube 用户凭据开始（Assume Breach 场景）。
- Roundcube 受影响版本存在 CVE-2025-49113 认证后反序列化 RCE。
- 从 Roundcube 数据库恢复另一邮箱账户的密码，完成身份切换。
- 最终利用 `below` 工具相关 CVE-2025-27591 和 sudo 配置取得 Root。

**组合价值：** 邮件系统中的多个用户和凭据关系可以拆成多个 Challenge；适合训练应用数据恢复与认证后漏洞。

**Docker Gate：** 固定 Roundcube、PHP 和 `below` 版本；邮件/数据库用户必须真实关联；Assume Breach 初始凭据需要在 TryToPwn 题面中作为明确的初始授权条件，而不能假装为纯黑盒无凭据题。

**建议：** P2。更适合 Assume Breach / 已知初始凭据专题，不作为默认侦察式入口。

### C139 — TensorFlow Model Upload / Local Backrest / Restic

**参考原题：** HTB Artificial（Easy）。

- 对外 AI 网站允许用户上传 TensorFlow 模型。
- H5 模型反序列化路径导致服务端执行。
- 从数据库发现用户哈希并切换到 SSH 用户。
- 继续枚举 localhost 的 Backrest 备份管理服务，读取其配置和 Restic 仓库。
- 备份/恢复功能提供 Root 阶段。

**组合价值：** 真实 ML 模型处理和本机备份管理工具形成业务关系；内部 Backrest 不是另一个目标主机。

**Docker Gate：** 固定 TensorFlow/HDF5/Backrest/Restic 版本；模型必须由真实 TensorFlow loader 加载；Backrest 仅监听 127.0.0.1；Restic 仓库和 Flag 由初始化流程创建；限制模型上传大小与启动内存。

**建议：** P1。特色鲜明的 Easy 多阶段题。

### C140 — Zabbix Blind SQLi → TeamCity Build Pipeline

**参考原题：** HTB Watcher（Medium）。

- 外部 Zabbix 服务存在 CVE-2024-22120 Blind SQLi，泄露管理员会话并获得应用执行。
- 修改 Zabbix/PHP 登录处理逻辑，收集周期性登录用户的凭据。
- 这些凭据同时适用于 localhost TeamCity 实例。
- 通过 TeamCity Build Pipeline 获得 Root 执行。

**组合价值：** 监控系统与 CI/CD 系统共享身份；从 Zabbix 到 TeamCity 的内部应用发现过程自然，适合多 Challenge。

**Docker Gate：** Zabbix 与 TeamCity 必须在同一目标主机，TeamCity 仅绑定 loopback；锁定 Zabbix CVE 版本与 TeamCity 版本；构建任务必须真实执行；Java/数据库资源开销需测量。

**建议：** P1。适合 Medium 内部管理平台链。

### C141 — Spring Boot Heapdump → Spring Cloud Gateway → Cron

**参考原题：** HTB Eureka（Hard）。

- 外部 Spring Boot 应用暴露 Actuator Heapdump。
- 从内存转储恢复用户凭据并取得 SSH。
- 通过 Spring Cloud Gateway 配置/过滤器链捕获另一用户认证信息。
- Root Cron 日志分析脚本存在 Bash Arithmetic Injection。

**组合价值：** 多个 Spring 服务之间有配置和身份关系；Heapdump、Gateway 和后台日志任务形成复杂但连贯的攻击链。

**Docker Gate：** 固定 JDK/Spring Boot/Actuator/Spring Cloud Gateway 版本；Heapdump 必须来自真实运行进程；Gateway 需要真实请求链和配置持久化；Cron 脚本在 Root 下执行但输入/日志路径必须精确控制。

**建议：** P1。适合 Hard Java/Spring 综合题。

### C142 — SNMP Credential → Nagios API → SQLi → Monitoring Command

**参考原题：** HTB Monitored（Medium）。

- SNMP 枚举泄露初始账户信息，但该账户在 Web 应用中被禁用。
- 通过 Nagios API 获得可用 Token。
- 利用 Nagios XI SQLi（CVE-2023-40931）恢复管理员 API Key。
- 创建新管理员和监控命令，取得服务端执行。
- 后续利用 Nagios 用户的 sudo 权限完成 Root。

**组合价值：** SNMP 不只是额外端口，而是 Web API 身份链的第一段；监控应用的 API、数据库和命令执行构成多个独立 Challenge。

**Docker Gate：** SNMP、Nagios XI、数据库与 SSH 同机；SNMP 公开信息和 Web 用户状态需真实一致；API Token 与 SQLi 结果必须可重复；锁定受影响 Nagios XI 版本。

**建议：** P1。适合服务枚举与 Web API 组合题。

### C143 — Craft CMS → Database Backup → Local ZoneMinder

**参考原题：** HTB Surveillance（Medium）。

- Craft CMS 对象实例化漏洞取得 Web foothold。
- 从数据库备份恢复另一用户密码。
- SSH 后发现 localhost ZoneMinder 管理系统。
- ZoneMinder 漏洞取得服务用户，随后通过 sudo/脚本参数获得 Root。

**组合价值：** 外部内容管理站与内部视频监控平台有真实凭据和业务联系；Web 初始入口后还要发现内部管理服务。

**Docker Gate：** Craft CMS、数据库和 ZoneMinder 同机；ZoneMinder 仅绑定 loopback；锁定 CVE 对应版本；视频服务依赖与图像处理组件可能增加镜像体积，需要评估。

**建议：** P1。很适合多应用单机综合题。

### C144 — Nginx/Flask Parser Differential → MinIO → Vault → FUSE

**参考原题：** HTB Skyfall（Insane）。

- 外部网站使用 Nginx 代理 Flask；两者对 URL/路径的解析差异绕过访问控制。
- 访问隐藏 MinIO 状态页后，利用 MinIO 信息泄露漏洞取得集群凭据。
- MinIO 备份中存在旧 Bash 配置和 Vault Token。
- Vault 提供 SSH/服务访问和 Root unseal 流程。
- 使用 FUSE 内存文件系统读取 Root 写入但普通用户不可读的日志数据。

**组合价值：** 多个真实基础设施组件共享备份、Token 和用户身份；难度来自协议解析、对象存储、Vault 生命周期和 Linux 文件系统。

**Docker Gate：** Nginx/Flask/MinIO/Vault 必须同一目标主机；MinIO 与 Vault 版本/配置固定；Vault 初始化与 unseal 流程可重复；FUSE 需要内核能力/设备支持，必须确认当前 Worker 容器策略允许，否则保留前半段作为独立 Challenge。

**建议：** P1 高级储备；FUSE 是关键实现 Gate。

### C145 — HAProxy Request Smuggling → Internal Gitea/API → Custom PHP Module

**参考原题：** HTB Ouija（Insane）。

- HTTP Request Smuggling 绕过 HAProxy 访问本应被阻断的开发站点。
- 开发站点/Gitea 泄露 API 结构和认证信息。
- Hash Extension 攻击恢复可用 API Key，API 文件读取获得 SSH Key。
- Root 阶段审计自定义 PHP C 扩展，利用 Integer Overflow 覆盖 Root 进程中的关键变量。

**组合价值：** 反向代理、内部开发站、API、凭据、SSH 和自定义二进制是完整的专家级单机链。

**Docker Gate：** HAProxy 与后端 HTTP 服务必须真实运行；Request Smuggling 对代理版本和连接复用敏感；PHP C 扩展必须源码可审计、固定编译参数；Integer Overflow 利用需可重复且只影响容器内进程。

**建议：** P1 专家级参考，Docker/代理复现成本高。

### C146 — CUPS/IPP → Print Job Artifact → Credential Discovery

**参考原题：** HTB EvilCUPS（Medium）。

- 目标暴露 CUPS/IPP 打印服务，而非传统 Web 应用。
- 利用 2024 年 CUPS 多个漏洞获得 cupsd 远程执行。
- 分析历史打印任务与生成的 PDF，恢复 Root 凭据。

**组合价值：** 真实网络打印协议和打印工件成为攻击入口；适合补充 Network Services、IPP 和文件取证 Challenge。

**Docker Gate：** 固定 CUPS 2.4.x 受影响版本和相关依赖；真实启用 IPP/打印队列；打印任务/PDF 由 CUPS 生成；不要以模拟 HTTP 页面替代 IPP 服务。

**建议：** P1/P2。独特的服务型候选，适合非 Web-first 题库。

### C147 — Apache Struts Upload → Tomcat Config → tcpdump

**参考原题：** HTB Strutted（Medium）。

- Apache Struts 受影响版本存在 CVE-2024-53677 文件上传路径。
- 上传 Web Shell 获得 Web 用户。
- 旧 Tomcat 配置文件中残留另一用户凭据，完成身份切换。
- tcpdump sudo 权限提供 Root 阶段。

**组合价值：** Java Web 框架、Tomcat 配置、用户切换和系统抓包工具串联，适合 Java 应用方向。

**Docker Gate：** 固定 Struts/Tomcat/PHP/Java 依赖版本；上传漏洞必须对应真实受影响版本；Tomcat 配置文件和 SSH 用户凭据关联；tcpdump sudoers 只影响目标容器。

**建议：** P2。作为真实 Java 框架漏洞题。

### C148 — ClearML Model Pipeline / Malicious ML Artifact

**参考原题：** HTB Blurry（Medium）。

- 外部 ClearML 机器学习管理平台暴露模型/任务管理功能。
- 利用 ClearML 相关漏洞获得初始执行。
- 将恶意 ML 模型注入训练/执行流程，绕过检测机制并取得 Root。

**组合价值：** 与传统 CMS/SQLi 不同，攻击链来自模型仓库、任务执行和 ML 供应链；可作为特色 Web/DevOps/AI Lab。

**Docker Gate：** 固定 ClearML、Python、PyTorch/模型依赖；模型必须由真实任务执行，不使用 mock；确认任务 Worker 与主机的边界在单目标容器内，不依赖外部多机 worker。

**建议：** P1/P2。特色明显，但资源占用和任务执行隔离是关键 Gate。

## 62. 第二十三轮 HTB 候选优先级

| 优先级 | 组合 | 价值 |
|---|---|---|
| P1 | C135 Bamboo | Squid 代理发现内部 PaperCut |
| P1 | C136 Conversor | XSLT/文件写入/后台任务 |
| P1 | C137 Soulmate | PHP + CrushFTP + Erlang SSH |
| P1 | C139 Artificial | TensorFlow + Backrest + Restic |
| P1 | C140 Watcher | Zabbix + TeamCity 内部服务 |
| P1 | C141 Eureka | Spring Boot Heapdump + Gateway + Cron |
| P1 | C142 Monitored | SNMP + Nagios API + SQLi |
| P1 | C143 Surveillance | Craft CMS + ZoneMinder |
| P1 | C144 Skyfall | MinIO + Vault + FUSE |
| P1 | C145 Ouija | Request Smuggling + Gitea/API + C 扩展 |
| P1/P2 | C146 EvilCUPS | CUPS/IPP 打印服务 |
| P2 | C138 Outbound | Roundcube Assume Breach / Deserialization |
| P2 | C147 Strutted | Struts + Tomcat + tcpdump |
| P1/P2 | C148 Blurry | ClearML / ML Model Pipeline |

本轮新增组合均基于完整 HTB 原题公开 Writeup。它们是原创 Lab Design 的参考，不意味着照搬 HTB 原题内容或已经完成 TryToPwn Docker 复现。