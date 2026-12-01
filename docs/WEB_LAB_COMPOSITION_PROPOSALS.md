# 单机综合靶机组合研究（第一轮）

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
