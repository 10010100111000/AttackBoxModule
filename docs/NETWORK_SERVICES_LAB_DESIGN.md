# Network Services / Footprinting Lab 设计基线

> 方向已校正：本 Lab 按 HTB Academy Footprinting 设计配套靶机，复刻常见企业服务枚举与错误配置练习。核心是先明确知识点和可观察目标，再用真实服务、真实协议和可验证的错误配置实现靶机。课程范围以官方 21 个 Section 为设计依据；不扩展成无关服务大全，也不把枚举缩减为 OSINT/端口扫描。本文件是靶机制作的上游设计与验收约束，不是未来面向学员的独立学习模块。当前继续在目标分支完成实现，不合并 main、不发布镜像。
> 暂定 Lab slug：`footprinting`
> 目标分支：`feat/enterprise-footprinting`

## 1. 目标与边界

本 Lab 复刻 HTB Academy **Footprinting** 的核心学习过程：对企业常见服务进行系统枚举，理解服务用途、协议行为、可访问资源和配置边界，并发现错误配置造成的信息披露与访问面暴露。

Footprinting 不只是端口扫描，也不是把所有服务都做成 RCE/提权靶机。学员应能从服务识别继续深入：确认版本与能力、使用原生客户端交互、枚举账户/共享/目录/邮件/数据库/管理信息，检查匿名访问、Guest、过宽权限、错误的访问控制、开放区域传送、公开 Community、错误的中继策略等配置问题，并判断这些信息对后续评估的价值。

### 每个服务练习的基本结构

1. **识别服务**：从端口、Banner、协议握手和版本信息确认服务类型与实现。
2. **理解交互**：使用该服务常见客户端或协议命令，读取能力、状态码、对象和响应字段。
3. **枚举资源**：查找可访问的共享、Export、DNS 记录、邮箱、OID、Schema、实例或管理信息。
4. **检查错误配置**：验证该服务是否存在匿名/Guest 访问、默认或弱配置、权限过宽、敏感信息暴露、错误的网络访问策略等问题。
5. **提取并解释信息**：取得实际暴露的文件、记录、邮件、配置或元数据，说明它揭示了什么，以及下一步应调查什么。

不是每个服务都必须具备以上所有类型的错误配置。练习只选择该协议真实、典型且符合 HTB 对应章节的配置问题；没有必要的爆破、抓包、权限拒绝或多阶段认证不加入。

### 当前平台约束

- 目标运行环境以 Linux amd64 Docker 为主。
- 必须使用真实协议组件和真实可观察行为，不用静态响应或无关服务伪装保留范围内的协议。
- 当前 Linux 容器不实现 Windows Remote Management；该类服务按用户决定排除。IPMI 使用 OpenIPMI `ipmi_sim` 提供协议级 BMC 行为，但不模拟真实主板、固件或传感器。
- Domain Information、Cloud Resources、Staff 通过基础设施信息收集练习完成；服务章节则必须有真实可交互的服务端和学员操作路径。
- Flag 验证实际取得的资源或信息；纯知识点、工具参数和协议响应使用 Question，不机械要求每个服务设置多枚 Flag。

## 2. HTB Footprinting 的课程结构

HTB 官方 Footprinting 标注为 Medium，共 21 个 Section。21 指课程章节数量，不是 21 个网络服务。

| 顺序 | HTB 官方 Section | 本项目对应内容 |
|---:|---|---|
| 1 | Enumeration Principles | 主动/被动信息收集、可见与不可见信息、枚举原则 |
| 2 | Enumeration Methodology | 基础设施、主机与操作系统层面的枚举方法 |
| 3 | Domain Information | 域名、证书、DNS、外部资产和公开服务信息 |
| 4 | Cloud Resources | 云资产、对象存储和公开云资源发现 |
| 5 | Staff | 员工与组织公开信息收集 |
| 6 | FTP | FTP/TFTP 服务识别、匿名访问、目录/文件与传输方式枚举 |
| 7 | SMB | SMB 主机与共享枚举、匿名/Guest/认证访问 |
| 8 | NFS | Export 枚举、挂载、文件与 UID/GID 权限 |
| 9 | DNS | 记录查询、区域信息、递归与区域传送 |
| 10 | SMTP | SMTP 命令交互、服务与收件人信息枚举 |
| 11 | IMAP / POP3 | 邮箱认证、邮箱/邮件枚举与读取 |
| 12 | SNMP | Community、OID、设备与系统信息枚举 |
| 13 | MySQL | 数据库识别、认证、Schema 与数据枚举 |
| 14 | MSSQL | 官方课程参考项；本项目明确排除，不制作靶机 |
| 15 | Oracle TNS | 官方课程参考项；本项目明确排除，不制作靶机 |
| 16 | IPMI | 带外管理接口识别与信息收集 |
| 17 | Linux Remote Management Protocols | SSH、rsync、R-services（rlogin/rsh/rexec 等）等 Linux 远程管理子主题 |
| 18 | Windows Remote Management Protocols | Windows 远程管理服务枚举，使用真实 Windows 行为 |
| 19 | Footprinting Lab - Easy | 综合运用前述基础设施与服务枚举方法 |
| 20 | Footprinting Lab - Medium | 综合分析多项服务发现的信息 |
| 21 | Footprinting Lab - Hard | 综合枚举与信息关联能力评估 |

课程顺序是制作顺序和验收依据。先完成基础枚举方法，再逐个覆盖服务章节，最后制作 Easy/Medium/Hard 三个综合实践。不得把“每个服务一个 Flag”当成课程结构。

## 3. 教学结构与 Challenge 拆分

- Enumeration Principles / Methodology 讲清楚如何根据已知信息不断提出下一步枚举问题。
- Domain Information、Cloud Resources、Staff 讲清楚企业基础设施、域名、云资源和组织信息如何帮助定位服务与关联资产。
- FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL、IPMI 与 Linux Remote Management 是本项目实际制作范围。MSSQL、Oracle TNS 和 Windows Remote Management 虽出现在 HTB 官方课程目录中，但按用户明确决定从本项目排除；不创建对应 Challenge、独立镜像或模拟服务。IPMI 以协议级 BMC 模拟器实现。
- 每个服务章节围绕该协议的枚举面与典型错误配置设计，不是单纯要求玩家运行 Nmap 后提交 Banner，也不是强行做成漏洞利用链。
- 错误配置要能从服务外部观察和验证。例如匿名 FTP 目录、Guest SMB 共享、过宽 NFS Export、DNS AXFR、SMTP 用户验证/中继策略、公开 SNMP Community、暴露的数据库 Schema/权限、管理服务泄露的信息。
- 题面只给必要背景和目标，不直接泄露枚举路径或答案；学员应通过服务交互发现配置问题。
- E2E 只验证真实玩家路径：服务可连接、枚举结果符合预期、错误配置确实存在、目标信息能够取得。测试不额外引入玩家看不到的复杂步骤。
- Easy、Medium、Hard 三个综合实践应把多个服务中发现的信息关联起来，体现 Footprinting 的方法，而不是把独立 Flag 简单汇总。

### Flag 设计规则

Flag 放在真实可枚举的资源中，例如匿名共享文件、可读 Export、DNS 记录、邮件、SNMP OID 或数据库记录。服务 Banner、固定协议状态码和普通知识点用 Question 检查，不为每个小步骤制造 Flag。

## 4. 官方课程范围与实现边界

唯一课程范围来源：[HTB Academy - Footprinting](https://academy.hackthebox.com/course/preview/footprinting)。

HTB 官方说明本模块通过手工技术对企业常见服务进行枚举、Footprinting 和交互，目标是发现并理解信息披露。21 个 Section 包括基础枚举方法、基础设施信息、常见服务、远程管理和三个综合实践。

| HTB 章节 | 主要枚举目标 | 适合制作的错误配置练习 |
|---|---|---|
| Enumeration Principles / Methodology | 主动/被动信息收集、服务发现、信息关联 | 从有限线索推断下一步调查对象；区分已知信息与待验证假设 |
| Domain Information | 域名、子域、证书、DNS、公开资产 | 证书或 DNS 暴露额外主机名、旧服务入口、内部命名线索 |
| Cloud Resources | 云对象存储、公开资源与资产归属 | Bucket/对象权限过宽、公开备份或目录索引 |
| Staff | 员工与组织公开信息 | 公开资料泄露岗位、邮箱格式、技术栈和服务归属 |
| FTP | Banner、匿名访问、目录/文件、认证边界 | Anonymous 可列目录或读取备份；权限配置导致敏感文件暴露 |
| SMB | 主机信息、共享列表、Guest/匿名访问、文件枚举 | Guest 可列出或读取本不应公开的共享；共享与文件系统 ACL 不匹配 |
| NFS | Export、客户端范围、挂载内容、UID/GID | Export 网段过宽、只读/读写边界错误、文件属主映射暴露数据 |
| DNS | 记录类型、权威信息、递归、AXFR | 未授权区域传送、过宽递归、内部主机记录对外暴露 |
| SMTP | Banner、EHLO 能力、VRFY/EXPN/RCPT 行为、中继策略 | 用户验证信息泄露、收件人响应差异、开放中继或策略配置错误 |
| IMAP / POP3 | CAPABILITY、认证机制、邮箱/文件夹/邮件枚举 | 不安全认证配置、邮箱访问控制不当、测试账户可读取不应公开的邮件 |
| SNMP | Community、版本、OID、系统与扩展信息 | 默认/公开 Community、过宽读取范围、敏感 OID/extend 输出暴露 |
| MySQL | 版本、认证、Schema、账户与授权 | 远程访问范围过宽、弱/默认账户、匿名或低权限账户可见不应暴露的库表 |
| IPMI | 版本、Cipher Suite、管理接口与账户信息 | 弱 Cipher Suite、默认管理配置或可枚举的管理信息 |
| Linux Remote Management | SSH、rsync、R-services 等远程管理入口与信任关系 | SSH 主机密钥与用户密钥区分、跨服务私钥暴露/公钥指纹关联、SSH Local Port Forwarding、rsync 模块权限、R-services 信任配置 |
| Windows Remote Management | RDP、WinRM、WMI 等真实 Windows 管理服务 | 认证与授权配置不当、管理接口暴露、可枚举的主机/域信息 |
| Footprinting Lab - Easy | 少量服务线索的组合枚举 | 从一个服务发现的信息定位另一个服务中的公开资源 |
| Footprinting Lab - Medium | 多服务信息关联 | 共享、DNS、邮件、数据库线索互相印证 |
| Footprinting Lab - Hard | 完整基础设施 Footprinting | 从外部资产、服务配置和管理信息构建目标基础设施图谱 |

表中错误配置是练习设计候选，不表示每个章节都必须实现全部项目。实际练习以 HTB 对应章节所教授的技术为准，优先复刻真实、典型、可从外部验证的信息披露问题。

### 非课程服务的处理

Telnet、Finger、RADIUS、IRC、Redis、Memcached、WebDAV、LDAP、PostgreSQL 等不作为独立 HTB Footprinting 章节，不继续扩展为独立专题。现有实现可作为历史资产保留，不计入课程完成率，也不替代官方服务章节。rsync 与 R-services 只在 Linux Remote Management 章节中按课程需要组织；TFTP 只有在官方 FTP 章节材料明确涉及的情况下才作为相关补充，不单独计数。

### 不得使用的替代方式

- 不用 RADIUS、IRC、Finger 等无关服务替代 HTB 明确列出的服务。
- 不用 PostgreSQL/Redis 代替 MySQL。MSSQL 与 Oracle TNS 不属于本项目制作范围，不需要寻找替代服务。
- 不用普通 Linux TCP/UDP 服务或静态响应冒充 IPMI、RDP 或 WinRM。IPMI 允许使用 OpenIPMI `ipmi_sim` 提供协议级 BMC 模拟，但不得声称模拟真实硬件。
- 不用静态响应冒充真实协议实现。
- 由于容器约束无法实现的章节，明确标记为环境缺口；不能悄悄从课程范围删除，也不能伪造完成状态。

## 5. 服务之间的关系

服务可以共享同一企业背景、域名体系、部门命名或少量业务资料，但必须满足：

- 每项服务有自己的可独立发现和完成的目标。
- DNS 记录可以列出其他服务主机名，但完成 DNS Flag 不要求继续访问这些主机名。
- 邮件可以包含合理的业务内容，但其他服务 Flag 不得依赖先攻破邮箱。
- SMB、NFS、FTP、rsync 可以呈现相似的部门/备份背景，但一个服务的 Flag 不应被另一个服务的访问权限替代。
- 用户名可在多个服务中自然复用，但不得要求先从一个服务取得凭据才能完成另一个服务的独立 Challenge。
- 不设计强制的 Flag 串联、共享状态、跨服务凭据依赖或先后顺序。
- 允许后续单独设计可选的综合考察，但它不能成为单服务 Challenge 的前置条件。

## 6. 用户名、密码和数据设计

### 用户名

- 以 SecLists 的 `Usernames/top-usernames-shortlist.txt` 作为命名参考源。
- 仅挑选少量实际需要的常见用户名，确定性地写入初始化配置。
- 不随机生成无意义用户名；用户名只用于设计与初始化实际需要的服务账户。
- 用户名与服务角色/业务用途匹配；不要为了覆盖名单而创建大量无用账户。

参考源：[SecLists - Usernames/top-usernames-shortlist.txt](https://github.com/danielmiessler/SecLists/blob/master/Usernames/top-usernames-shortlist.txt)。

### 密码

- 若某个服务明确考察弱口令或凭据审计，可从 RockYou 前部选择少量常见密码，保证实验可重复。
- 不把 RockYou 全量文件或截取子集作为靶机内的字典，也不在容器启动时下载字典。
- 不对所有服务统一设置同一弱密码；每个凭据场景要有明确学习目标。
- E2E 使用有限尝试、短超时和低并发，避免资源消耗及不稳定性。

参考源：[SecLists](https://github.com/danielmiessler/SecLists)；RockYou 具体来源、版本和截取方式在实现前锁定并记录。

## 7. HTB 章节对应的工具能力

工具选择跟随课程章节，不建立独立的“工具展示清单”。

- 基础设施枚举：Nmap、Netcat、dig、证书透明度查询、Shodan/公开资产搜索等，区分主动枚举与被动 OSINT。
- FTP：ftp/lftp、Nmap FTP scripts。
- SMB：smbclient、smbmap、enum4linux-ng。
- NFS：showmount、mount、Nmap RPC/NFS scripts。
- DNS：dig、host、dnsrecon 等。
- SMTP：Netcat、swaks、smtp-user-enum（仅在课程目标需要时）。
- IMAP/POP3：openssl s_client、curl 或邮件协议客户端。
- SNMP：onesixtyone、snmpwalk、snmpget、braa。
- MySQL：对应数据库客户端与 Nmap scripts。
- IPMI：Nmap IPMI scripts 与课程实际使用的管理工具。
- Linux Remote Management：使用真实 SSH、rsync、R-services 客户端；Windows Remote Management 按用户要求从当前靶机范围排除。

只检查课程实际教授的操作、参数、返回结果和下一步判断。没有课程依据的 Hydra 爆破、抓包、RADIUS、IRC 或额外服务不加入。

## 8. Docker 与资源约束

- 一个 Lab 默认一个 Linux amd64 Docker 镜像、一个容器实例；不假定 Worker 支持多容器编排。
- 服务必须使用真实协议实现和真实组件，不用只返回预设字符串的假服务冒充。
- 所有服务需在同一容器内可靠启动、退出和重启；每项服务有独立健康检查或可验证探测。
- 资源预算优先于服务数量：先测基础镜像、服务常驻内存、启动时间、镜像体积和并发实例成本，再确定最终集合。
- 优先 Debian slim / Alpine 中行为兼容且维护成本合理的真实组件；不要为了轻量而改变关键协议行为。
- NFS 使用用户态 NFSv3 服务端 UNFS3，靶机不需要内核 NFS Server、额外 Capabilities 或 privileged。E2E 攻击容器仅为执行真实 mount 操作增加 SYS_ADMIN，不改变目标容器权限。
- 数据初始化必须幂等，容器重启不能丢失或轮换 Flag。
- 健康检查覆盖所有承诺提供的服务，不能只检查 SSH 或 HTTP。
- 禁止在镜像构建或运行时依赖公网下载字典、外部 API、在线 CDN 或不可固定版本的资源。

## 9. 仓库现状与复用调查

当前仓库已经有若干服务实现，可作为组件和 Docker 启动方式的内部参考，但新 Lab 不能直接把它们的攻击链拼在一起：

| 现有 Lab | 已观察到的相关服务/组件 | 参考用途 |
|---|---|---|
| `cronos` | BIND9、MariaDB、OpenSSH、Apache | DNS 配置、服务启动和多进程健康检查 |
| `underpass` | Net-SNMP、MariaDB、OpenSSH、Apache | SNMP 配置、OID 检查和数据库初始化 |
| `friendzone` | BIND、Samba、vsftpd、OpenSSH、Apache | 多服务同容器、服务配置与权限边界 |
| `postman` | Redis、OpenSSH、Apache、Webmin | Redis 真实服务配置与启动检查 |
| `era` / `cap` / `funnel` / `pebbles` | FTP / SSH 等不同组合 | FTP 配置、Flag 与 E2E 实现参考 |

相关源码位置：`labs/<slug>/Dockerfile`、`config/`、`scripts/entrypoint.sh`、`scripts/healthcheck.sh`、`tests/`。不读取 README 作为实现依据。

## 10. 分阶段推进

### Phase 0 - HTB 课程映射

- 按官方 21 个 Section 建立章节清单。
- 为每个 Section 记录学习目标、核心概念、工具、可观察输出、练习形式和验收方式。
- 标出当前 Linux-only Docker 环境无法提供的真实平台行为，以及只能通过协议级模拟提供的部分；明确独立环境需求。
- 不新增任何 HTB 目录之外的协议服务。

### Phase 1 - 基础枚举章节

完成 Enumeration Principles、Enumeration Methodology、Domain Information、Cloud Resources、Staff。优先让学员理解如何收集和关联基础设施信息，而不是先堆服务端口。

### Phase 2 - 服务章节

按本项目确定的范围完成 FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL、IPMI。MSSQL、Oracle TNS 不纳入制作计划。每个保留服务只实现对应章节真正需要的协议交互和信息枚举。

### Phase 3 - 远程管理章节

当前阶段只制作 Linux Remote Management，使用真实 SSH、rsync 和 R-services 行为。Windows Remote Management 按用户要求排除，不以 Linux 服务模拟；未来若另行建设，必须使用真实 Windows 环境。

### Phase 4 - 综合实践与最终验收

制作 Footprinting Lab - Easy、Medium、Hard，综合使用前面章节的枚举方法和服务发现结果。最终验收以官方 21 个 Section 为准，不以容器里开放了多少端口为准。

## 11. 当前明确不做

- 不把 Footprinting 做成 RCE/提权专题；重点是服务枚举、信息披露和错误配置验证。
- 不把 21 个 Section 错当成 21 个服务。
- 不为展示工具而强行加入 Hydra、Hashcat、John、tcpdump；只有章节练习确实要求时才使用。
- 不在发现 SSH/RDP/WinRM 后默认进行口令爆破；先枚举服务能力、认证方式、暴露信息和访问边界。
- MSSQL、Oracle TNS、Windows Remote Management 均按用户决定明确排除；不创建模拟服务，也不另立独立镜像。IPMI 只使用 OpenIPMI `ipmi_sim` 这种协议级 BMC 模拟器，不使用静态 UDP 响应，也不声称复现物理硬件。
- 不把单服务 Flag 数量当成课程完成度。
- 不把所有服务串成固定 Web → User → Root 攻击链。

## 12. 当前待研究事项

1. NFS 用户态 UNFS3 的 NFSv3/MOUNT 行为、Export 枚举、挂载和 no_root_squash 路径是否在 CI 中完整通过。
2. MSSQL 与 Oracle TNS 不属于本项目制作范围，不再进行组件评估、独立镜像规划或替代服务开发。
3. IPMI 已使用 OpenIPMI `ipmi_sim` 提供协议级 BMC 行为；剩余边界是物理传感器、固件等硬件专属行为不纳入此容器靶机，且后续不应把协议模拟描述为真实硬件仿真。
4. Windows Remote Management 当前按用户要求排除，不纳入本靶机；若未来单独立项，必须使用真实 Windows 环境。
5. Easy/Medium/Hard 三个综合实践如何覆盖多服务线索而不变成机械 Flag 汇总。

## 13. Flag 与 Question 设计

- Question 检查服务识别、协议命令、枚举参数、响应字段、权限结果和错误配置判断。
- Flag 放在真实暴露资源中，用于验证学员确实通过目标服务取得了数据。
- 典型练习可以只设置一枚 Flag，也可以没有 Flag；不为了凑数量复制标记。
- 一个服务有多个有价值的枚举步骤时，可以设置多个 Question，但每题都必须对应实际可观察结果。
- 不把 Banner、固定状态码、测试接口或容器内部文件检查伪装成资源 Flag。
- 综合 Lab 的答案应体现多条服务线索之间的关联，而不是把每个服务的独立 Flag 简单汇总。

## 14. HTB 课程推进顺序

按官方 21 个 Section 推进，不按“服务数量”推进：

1. Enumeration Principles 与 Enumeration Methodology。
2. Domain Information、Cloud Resources、Staff。
3. FTP（含课程相关 TFTP 内容）、SMB、NFS、DNS。
4. SMTP、IMAP/POP3、SNMP。
5. MySQL、IPMI。
6. Linux Remote Management（含 SSH、rsync、R-services 等课程子主题）、Windows Remote Management。
7. Footprinting Lab - Easy、Medium、Hard。

每个保留章节先核对 HTB 教学目标，再确定真实组件、工具、练习数据和验收条件。Windows Remote Management、MSSQL、Oracle TNS 均按用户决定明确排除，不列为待办，不创建替代服务；IPMI 以协议级 BMC 模拟器提供网络协议行为，明确排除硬件专属行为。


## 15. 用户名与密码来源的精确约定

### 用户名

- 参考 SecLists `Usernames/top-usernames-shortlist.txt`。
- 目前该文件前部可见的常见项包括：`root`、`admin`、`test`、`guest`、`info`、`adm`、`mysql`、`user`、`administrator`、`oracle`、`ftp`、`pi` 等。
- 从中挑选符合服务角色的名字，例如数据库账户使用 `mysql`，访客账户使用 `guest`，普通练习账户使用 `test` 或 `user`；不要创建与服务无关的账户。
- 用户名清单只作为开发时的命名参考，不放入靶机，也不在靶机运行时加载。

### 密码

- RockYou 只作为选取少量教学凭据的来源，不是靶机文件。
- 选取前部少量常见值时，必须记录所用来源版本/文件校验值和具体选中值，确保测试可复现；不把整份 RockYou 或子集放进靶机。
- 不把同一个密码铺给全部服务；需要考察弱口令时，按服务单独定义凭据目标。
- 如果只是普通协议枚举目标，不必强行设置弱口令；不需要凭据的服务就保持无凭据路径。
- 不把真实常用用户名/弱口令配置成任何公网系统可用的凭据；只用于隔离靶机，并确保重置后固定可复现。

## 16. Footprinting 工具使用标准

工具围绕服务的实际枚举面选择，不要求每个服务都经过相同的“扫描—爆破—读 Flag”流程。

- 通用发现：Nmap 识别端口、服务、版本和脚本枚举结果；Netcat 用于手工协议交互。
- FTP：ftp/lftp、Nmap FTP scripts，检查匿名登录、目录列表、文件下载和权限。
- SMB：smbclient、smbmap、enum4linux-ng，检查主机信息、共享列表、Guest/匿名会话和文件权限。
- NFS：showmount、mount、Nmap RPC/NFS scripts，检查 Export 范围、挂载和文件属主。
- DNS：dig、host、dnsrecon，检查记录、权威服务器、递归与区域传送。
- SMTP：Netcat、swaks、smtp-user-enum，检查 EHLO 能力、VRFY/EXPN/RCPT 响应与中继策略。
- IMAP/POP3：openssl s_client 与邮件客户端，检查 CAPABILITY、认证机制、文件夹、邮件头和正文。
- SNMP：onesixtyone、snmpwalk、snmpget、braa，检查 Community、OID 和扩展输出。
- MySQL：对应数据库客户端和课程涉及的枚举工具，检查实例、Schema、用户和授权。
- IPMI：Nmap IPMI scripts 与课程涉及的管理工具，检查版本、Cipher Suite 和管理信息。
- Linux Remote Management：使用真实 SSH、rsync、R-services 客户端；Windows Remote Management 按用户要求排除。

先理解正常协议行为，再检查配置是否让未授权主体获得了额外信息或访问能力。凭据审计只在具体章节目标需要时进行，并限制尝试范围；不要用爆破替代协议枚举。

## 17. 参考证据

- 唯一课程范围：[HTB Academy - Footprinting](https://academy.hackthebox.com/course/preview/footprinting)。官方页面明确列出 21 个 Section：基础枚举与基础设施信息、指定服务、远程管理协议，以及 Easy/Medium/Hard 三个综合实践。
- HTB Enumeration Principles 区分主动枚举与被动 OSINT，并强调理解可见/不可见信息、基础设施和防护措施；不应把发现认证服务直接转化为盲目爆破。
- 服务实现的具体版本、配置和协议行为，以对应组件的官方文档与源码为准。
- 不再将 Attacking Common Services、Metasploitable、OffSec PG 或其他课程作为 Footprinting 的范围来源。它们如有参考价值，只能用于独立项目，不得扩充本模块的课程清单。


## 18. HTB Footprinting 完成判定

只有以下条件全部满足，才可将本 Lab 标记为完成：

- [ ] 官方 21 个 Section 的项目适用范围已明确；MSSQL、Oracle TNS、Windows Remote Management 等明确排除项不计为待完成任务。
- [ ] 五个基础枚举/基础设施章节已完成：Principles、Methodology、Domain Information、Cloud Resources、Staff。
- [ ] 本项目保留的服务章节逐项完成真实组件与协议行为验收；明确排除的服务不计入完成率或待办。
- [ ] Linux Remote Management 按真实协议验证；Windows Remote Management 按当前范围排除，不用 Linux 服务冒充 Windows。
- [ ] Easy、Medium、Hard 三个综合实践能考察信息关联，而不是单纯汇总单服务 Flag。
- [ ] Question 与 Flag 数量由教学目标决定，不设固定数量，不堆砌无关步骤。
- [ ] 所有实现均从学员可见的外部路径验证；历史服务资产不计入 HTB 课程完成率。


## 19. 已核实的平台运行与判题约束

当前 Worker 使用单容器目标运行方式，默认配额为 512 MB / 1 CPU / 256 PIDs；不授予特权容器、额外 Capabilities、宿主机目录或设备映射。所有拟实现服务都必须在该边界下验证。

Quiz 答案由平台按普通字符串比较，支持 question 与 flag 两类阶段。每道 Challenge 最多 30 个 Quiz 阶段。Challenge 结构应服务于 HTB 的课程章节和三个综合 Lab，而不是机械地为每个开放端口创建一道题。

- 基础方法、Domain Information、Cloud Resources、Staff：以课程内容和小型信息收集练习为主。
- 服务章节：根据真实协议操作设置必要的 Question 与 Flag。
- Easy/Medium/Hard：作为跨服务综合实践，分别检查枚举深度与信息关联能力。

同一课程章节可包含多个练习；只有需要独立启动、独立目标和独立完成条件时才拆成单独 Challenge。

## 20. 平台约束下的 HTB 章节处理

当前 Worker 以单个 Linux amd64 Docker 容器为目标，默认资源配额为 512 MB / 1 CPU / 256 PIDs，不授予特权容器、额外 Capabilities 或宿主机设备映射。

- Linux 容器可真实运行的协议，按 HTB 对应章节实现。
- NFS 使用真实 NFSv3/MOUNT 服务端 UNFS3；目标容器不依赖宿主 NFS 内核模块或额外 Capabilities。
- MSSQL、Oracle TNS 按用户决定明确排除，不制作、不模拟、不另建独立镜像。
- IPMI 可使用 OpenIPMI ipmi_sim 提供协议级 BMC 行为；必须通过真实 RMCP/RMCP+ 客户端验证 Cipher Suite、RAKP 和 FRU 读取，不允许静态 UDP 响应。该模拟器不声称复现物理主板、BIOS、传感器或固件。
- Windows Remote Management 需要真实 Windows 行为；当前 Linux-only Lab 不得使用 Samba、xrdp 或自制服务冒充。
- Domain Information、Cloud Resources、Staff 通过课程内容和独立练习完成，不在服务容器中伪造相应端口。

项目制作范围以用户确认的取舍为准。MSSQL、Oracle TNS 和 Windows Remote Management 是明确排除项，不作为平台缺口、待解决项或未来独立镜像计划。


## 21. 非课程服务的处理

旧分支中增加的 PostgreSQL、Redis、Memcached、WebDAV、LDAP、Telnet、Finger、RADIUS、IRC 等实现不属于 HTB Footprinting 官方课程范围，暂停作为本 Lab 的目标。

rsync、TFTP、RSH 不作为独立课程章节：rsync/RSH 按 Linux Remote Management 的子主题复核，TFTP 按 FTP 章节的相关内容复核。它们的现有代码可以复用，但必须服从 HTB 对应章节的教学目标，不得自行扩展为独立协议专题。


## 22. 凭据审计边界

字典与凭据审计不是 Footprinting 的通用默认要求。HTB Enumeration Principles 明确反对在发现 SSH/RDP/WinRM 后立即进行无差别爆破。

只有 HTB 对应章节或具体实践明确要求凭据审计时，才选择少量、可复现的测试凭据，并限制尝试次数和速率。不得为了展示 Hydra、Hashcat 或 John 而给无关服务制造弱密码、Hash 或额外账户。


## 23. HTB 范围内的端口规划

只为 HTB Footprinting 官方章节中实际实现的服务开放端口。当前优先核对：

| 课程章节 | 服务 | 默认端口 |
|---|---|---:|
| FTP | FTP | TCP 21 |
| SMB | SMB | TCP 139 / 445 |
| NFS | NFS / rpcbind | TCP/UDP 2049、111（按真实实现确认） |
| DNS | DNS | TCP/UDP 53 |
| SMTP | SMTP | TCP 25 |
| IMAP / POP3 | IMAP / POP3 | TCP 143 / 110，TLS 端口按课程需要决定 |
| SNMP | SNMP | UDP 161 |
| MySQL | MySQL-compatible | TCP 3306 |
| IPMI | IPMI RMCP | UDP 623 |
| Linux Remote Management | 按课程实际协议确定 | 以组件默认值为准 |
| Windows Remote Management | 按真实 Windows 环境确定 | 以组件默认值为准 |

端口表不等于服务完成清单。只有真实组件、课程操作和外部 E2E 均完成后，才标记章节完成。Telnet、RADIUS、IRC 等非课程服务不加入本表；rsync/RSH/TFTP 只作为对应父章节的子主题记录。


## 24. 资源预算与验收策略

当前平台 TargetConfig 默认 512 MB / 1 CPU / 256 PIDs，单个目标可由管理员配置更高配额（最高 8192 MB、8 CPU、4096 PIDs）。多服务目标应先在默认配额下测量；若不够，给该 Lab 单独设置有证据支持的资源值，不假定所有学员环境都能承受 2–4 GB。

资源验收至少记录：
- 全部服务冷启动时间和达到 healthy 的时间；
- 全部服务运行后的空闲 RSS / 容器内存；
- 每个服务单独访问时的峰值内存；
- 多服务同时接受枚举/连接时的峰值；
- 容器 PID 数量和 CPU；
- 重启后服务与 Flag 状态是否保持；
- 在配置的 TargetConfig 配额下是否发生 OOM、启动超时或服务反复重启。

优先考虑低常驻开销的 daemon、单进程配置和轻量数据库初始化。MongoDB、PostgreSQL、MariaDB、Java RMI、VNC 桌面等资源成本较高的组件应通过实测决定是否进入同一镜像；不能只看镜像压缩体积。

如果所有 A 组服务不能在合理资源内稳定共存，应按教学价值和实际成本调整最终范围；不得删掉某服务的 Flag 或把服务改成静态模拟来伪造“全覆盖”。


## 25. Challenge 工具考察落地要求

- 正文描述真实背景与任务，不把完整命令写成教程。
- Question 检查 HTB 对应章节实际教授的概念、工具参数、返回字段和判断。
- Flag 只用于验证真实资源访问目标，不为每个协议机械增加 Flag。
- 不要求每个服务都做认证失败、写入拒绝、爆破、抓包或多阶段权限验证。
- 同一工具可以跨章节复用，但每次必须对应课程中的实际目标。
- 最终 Easy/Medium/Hard 应考察信息关联与枚举方法，而不是重复服务端口识别。

## 26. NFS 用户态服务端实现

当前目标容器不具备内核 NFS Server 所需的额外权限，因此采用 **UNFS3 0.11.0**。UNFS3 是真实的用户态 NFSv3 与 MOUNT 协议实现，直接通过普通文件系统调用提供目录、文件和权限行为；不依赖宿主机 NFS 内核模块，也不要求给目标容器授予额外 Capabilities。

- 构建阶段从官方 `unfs3-0.11.0` 标签编译，运行阶段只复制 `unfsd` 二进制。
- `rpcbind` 提供标准 RPC 服务发现；UNFS3 使用 TCP 2049 同时提供 NFSv3 与 MOUNT 服务。
- `/srv/nfs/public` 使用只读、root_squash 配置；`/srv/nfs/legacy` 故意配置为 `rw,no_root_squash`，并包含 root:root、0600 的维护记录，供学员验证 root 身份映射错误。
- E2E 从独立攻击容器执行 `showmount -e`、真实 NFSv3 mount 和文件读取。只有攻击容器为 mount 系统调用增加 SYS_ADMIN；目标容器仍保持原有权限边界。
- UNFS3 不支持 NLM 文件锁定，Linux 客户端使用 `nolock`；其实现范围和限制以官方手册为准。

来源：[UNFS3 官方仓库](https://github.com/unfs3/unfs3)、[UNFS3 手册](https://github.com/unfs3/unfs3/blob/master/unfsd.8)。


## 27. 清理前历史实现资产盘点（2026-12-23 快照，不代表当前镜像）

以下记录仅用于追踪旧分支已经写入的代码、Challenge 和 E2E 资产。旧分支把“21 个服务”误当成 HTB 的“21 个 Section”，因此该表不是课程完成清单，也不能用来决定下一步工作。新范围以第 2、4 节为准。

| 服务 | 对外协议 | 独立 Flag 承载方式 | 独立 E2E 结果 |
|---|---|---|---|
| FTP | FTP/TCP | vsftpd Banner、匿名登录、公共目录枚举与文件下载 | 基础枚举 E2E 待验收 |
| SSH | SSH/TCP | 当前已验收 Banner、服务端主机密钥、认证方式、密码登录与只读 Home；尚未验收用户公钥认证、跨服务私钥发现和端口转发 | 旧 E2E 仅覆盖密码路径；新考点待设计与实现 |
| DNS | DNS/TCP+UDP | AXFR 区域中的 TXT 记录 | 通过 |
| SMB | SMB/TCP | Samba 版本、Guest/NULL 会话、共享列表、RPC 域/共享元数据与文件下载 | 基础枚举 E2E 待验收 |
| NFS | NFSv3/TCP | showmount Export 枚举、真实挂载、no_root_squash 暴露 root-owned 文件 | 完整协议 E2E 通过（CI #51440907390；后续失败为 RADIUS） |
| rsync | rsync/TCP | public releases 模块、SHA-256 凭据审计、finance 认证归档双 Flag | 多阶段 E2E 通过（CI #51270622171） |
| TFTP | TFTP/UDP | octet RRQ 配置字段、missing-file ERROR 1、WRQ 拒绝 | 多阶段 E2E 通过（CI #51273468283） |
| SNMP | SNMP/UDP | 标准 system 组 + NET-SNMP extend 双 Flag、只读 SET 边界 | 多阶段 E2E 通过（CI #51113199908） |
| Redis | RESP/TCP | ACL 双用户、SHA-256 离线审计与双命名空间 Flag | 多阶段 E2E 通过（CI #51267473647） |
| Memcached | Memcached/TCP | version/stats/items 与两个已知 Key 的双 Flag | 多阶段 E2E 通过（CI #51267473647） |
| WebDAV | HTTP/WebDAV | 公开维护文档 + 认证归档文件内容 | 多阶段 E2E 已通过（CI #51284488411） |
| SMTP | SMTP/TCP | Banner、EHLO 能力、VRFY 有效/无效用户枚举 | 基础枚举 E2E 待验收 |
| IMAP | IMAP/TCP | guest INBOX + Archive 文件夹中的两枚独立邮件 Flag | 多阶段 E2E 通过（CI #51129593066） |
| POP3 | POP3/TCP | admin 邮箱两封独立邮件中的双 Flag | 多阶段 E2E 通过（CI #51129593066） |
| LDAP | LDAP/TCP | Root DSE、Search Scope、匿名 SSHA 暴露、认证读取受保护 description | 多阶段 E2E 通过（CI #51110071949） |
| MariaDB | MySQL protocol/TCP | 应用配置表、MySQL native hash、独立财务库双 Flag | 多阶段 E2E 通过（CI #51121296178） |
| PostgreSQL | PostgreSQL protocol/TCP | MD5 凭据审计、finance Schema 双角色授权与双 Flag | 多阶段 E2E 通过（CI #51123777069） |
| Telnet | Telnet/TCP | 客户端连接、账户登录、远程命令、Flag 读取 | 基础服务 E2E 待验收 |
| RSH | RSH/TCP | support 账户 Home 文件内容 | 通过 |
| Finger | Finger/TCP | operator 用户资料响应 | 通过 |
| RADIUS | RADIUS/UDP | shared secret 与用户口令区分、Access-Accept/Reject、Reply-Message、Filter-Id、Session-Timeout | 多阶段实现中，E2E 待验收 |
| IRC | IRC/TCP | MOTD 公告内容 | 通过 |

基础服务版本的最新完整协议 E2E：21 项全部通过，运行对应提交为 `5638a97255e77de2edfe851a3d05a70ffaffeae4`。FTP 已扩展为双 Flag 多阶段路径，当前正在重新验收，不能沿用旧 E2E 结果作为扩展路径通过证据。前一轮默认资源限制（512 MB / 1 CPU / 256 PIDs）测得约 293 MiB 内存、0.16% CPU、130 PIDs。

### 当前独立 Challenge（2026-12-24 精简后）

- `footprinting-ftp`
- `footprinting-tftp`
- `footprinting-smb`
- `footprinting-nfs`
- `footprinting-dns`
- `footprinting-smtp`
- `footprinting-imap`
- `footprinting-pop3`
- `footprinting-snmp`
- `footprinting-mysql`
- `footprinting-ssh`
- `footprinting-rsync`
- `footprinting-rsh`
- `footprinting-ipmi`

Finger、IRC、LDAP、Memcached、PostgreSQL、RADIUS、Redis、Telnet、WebDAV 已从当前 Challenge 集合与 Footprinting 镜像清理；相关原始提交仍可从 Git 历史追溯。LDAP、PostgreSQL、缓存服务和 WebDAV 如需继续教学，应分别归入目录服务/AD、数据库、缓存或 Web 应用专项，不在本 Lab 中保留。

每道保留的 Challenge 都使用 `lab: footprinting` 关联同一镜像，并从新实例独立开始。当前没有 User/Root 强制阶段，也没有终极综合链。


## 28. Linux Remote Management 子主题：RSH（归入 HTB Section 17）

RSH 不单独计为 HTB 课程 Section；它是 Linux Remote Management 章节中的传统 R-services 子主题。当前保留现有 RSH 练习作为该章节的一个操作点，不扩展成独立服务专题：

- 使用 Debian Bookworm 的真实 `rsh-redone-server`，由现有 inetd 监听 TCP 514。
- 独立账户 `support` 的 `~/.rhosts` 使用宽松信任规则，目标是验证来源主机/远端用户名信任配置带来的无口令远程命令执行。
- Flag 位于该账户 Home 中的独立维护记录；不依赖 Telnet、SSH 或邮件服务账户。
- 新增 Challenge：`footprinting-rsh`；E2E 攻击端使用独立的 `rsh-redone-client`。

**状态：现有 RSH 协议实现与 E2E 可复用；后续应并入 Linux Remote Management 章节统一组织，不作为独立 HTB Section 计数。** 测试确认客户端通过 TCP 514 建立 RSH 会话，在目标端以 `support` 身份执行命令并读取独立 Flag；保留了 RSH 对保留源端口及 `.rhosts` 文件所有权/权限的实际检查。


## 29. 历史扩展：Finger（非 HTB Footprinting 范围）

- `/etc/efingerd/list` 提供公开用户目录，列出 `operator`、`guest`、`support`；查询 `operator` 时由 `luser` 返回该账户的公开资料和独立 Flag。
- AttackBox / E2E 攻击端使用标准 `finger` 客户端完成列表枚举与单用户查询。
- 新增 Challenge：`footprinting-finger`；Flag 位于 Finger 用户资料响应中，不依赖 RSH、SSH 或邮件账户。

**历史状态：曾通过独立协议 E2E；2026-12-24 已从当前 Footprinting Challenge 与镜像中清理。**

来源：[Debian Bookworm efingerd package](https://packages.debian.org/bookworm/efingerd)、[efingerd manual](https://manpages.debian.org/bullseye/efingerd/efingerd.8.en.html)。


## 30. 历史扩展：RADIUS（非 HTB Footprinting 范围）

- 使用 Debian Bookworm 的真实 FreeRADIUS 3.2 服务端，独立监听 UDP 1812（Authentication）；没有开放 UDP 1813 Accounting，因此不存在未配置 Flag 的第二个 RADIUS 入口。
- 认证数据使用 FreeRADIUS 本地 files 模块：独立 RADIUS 用户 `guest` 使用常见弱口令，客户端共享密钥采用公开默认值 `testing123`。
- 正确认证后，服务器返回真实的 `Access-Accept`，并在 `Reply-Message` 属性中携带独立 Flag。
- AttackBox / E2E 攻击端使用 `radclient` 构造 Access-Request、提交用户凭据并解析响应属性。
- 新增 Challenge：`footprinting-radius`；不依赖 Linux 系统账户、LDAP、邮件服务或其他服务的认证结果。

**历史状态：曾实现独立协议 E2E；2026-12-24 已从当前 Footprinting Challenge 与镜像中清理。**

来源：[Debian Bookworm FreeRADIUS](https://packages.debian.org/bookworm/freeradius)、[Debian Bookworm FreeRADIUS client utilities](https://packages.debian.org/bookworm/freeradius-utils)、[radclient manual](https://www.freeradius.org/radiusd/man/radclient.html)。


## 31. 历史扩展：IRC（非 HTB Footprinting 范围）

- 使用 Debian Bookworm 的真实 ngIRCd 服务端，监听 TCP 6667。
- MOTD 文件包含独立 Flag；客户端需要完成 `NICK` / `USER` 注册，再查询 `MOTD`。
- AttackBox / E2E 攻击端使用 IRC 客户端或原始 TCP 客户端。
- 新增 Challenge：`footprinting-irc`；Flag 独立于其他服务。
- 目标镜像已加入 Supervisor 管理和 Healthcheck 计数；Dockerfile 已执行 ngIRCd 配置检查。

**历史状态：曾通过独立协议 E2E；2026-12-24 已从当前 Footprinting Challenge 与镜像中清理。**

## 32. 旧服务清单审查记录（已归档）

旧版 21 服务审查表与 HTB Footprinting 官方课程范围不一致，已停止作为制作计划。它只保留作历史记录，不再据此增加 Question、Flag、协议服务或 E2E。后续审查必须按第 2 节的 21 个课程 Section 逐项进行。


## 33. Quiz 与 Flag 的简化规则

- 不设置固定 Question 数量，不为了“多阶段”而堆 Quiz。
- 每个课程 Section 只检查该节真正教授的操作、输出和判断。
- 知识点使用 Question；需要证明实际访问资源时才设置 Flag。
- 综合 Lab 通过多个服务线索和枚举结果考察信息关联能力，不把每个服务的独立 Flag 简单拼成题量。
- 不引入与 HTB Footprinting 无关的爆破、抓包、权限专题或额外服务。


## 34. 2026-12-24 服务范围精简记录

本次按 HTB Academy Footprinting、Attacking Common Services 与 OffSec PEN-200 的公开课程范围重新收敛。当前保留 FTP、TFTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL/MariaDB、IPMI、SSH/SFTP、rsync 与 RSH。TFTP 保留为补充文件传输练习；RSH/rsync 归入 Linux Remote Management；不把协议数量等同于课程覆盖率。

从当前镜像与 Challenge 集合移除 Finger、IRC、LDAP、Memcached、PostgreSQL、RADIUS、Redis、Telnet、WebDAV。移除意味着不再安装服务端、不开端口、不保留活动 Challenge，也不纳入 E2E；清理前的实现只保留在 Git 历史中。LDAP、PostgreSQL、Redis/Memcached、WebDAV 可以在未来独立课程中重新评估，但不作为 Footprinting 的服务。

用户已明确排除 Windows Remote Management、MSSQL 和 Oracle TNS，因此不制作这些服务、不创建对应 Challenge 或独立镜像，也不以其他服务模拟。IPMI 已通过 OpenIPMI 协议级模拟器实现并完成协议 E2E，不通过额外端口伪装为已完成。

当前镜像的 E2E 只验证保留服务的学员可见协议路径；旧版本的 21 服务 E2E 记录属于清理前历史证据，不能用来代表精简后镜像的验收结果。


## 35. 课程来源映射与未覆盖项（2026-12-24）

本项目的服务范围以公开课程的明确章节为依据，不以“企业里可能遇到”作为单独纳入理由。

### HTB Academy Footprinting

官方章节列出：FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL、MSSQL、Oracle TNS、IPMI、Linux Remote Management Protocols、Windows Remote Management Protocols；另有 Enumeration Methodology、Domain Information、Cloud Resources、Staff 等侦察内容。

官方目录：https://academy.hackthebox.com/course/preview/footprinting

### HTB Academy Attacking Common Services

课程的文件共享服务部分明确介绍 SMB、NFS、FTP、TFTP、SFTP；另有 Email、Databases、DNS 等服务攻击章节。它补充了 TFTP/SFTP 的教学依据，但不意味着可以把任意文件同步或缓存服务都归入本模块。

官方目录：https://academy.hackthebox.com/course/preview/attacking-common-services

### OffSec PEN-200

公开课程的远程服务枚举重点包括 DNS、SMB、SMTP、SNMP。它可作为基础服务优先级的交叉验证，不代表 PEN-200 覆盖了 HTB Footprinting 的全部服务。

参考：https://help.offsec.com/hc/en-us/articles/37192004980628-Authoritative-References-List-OSCP

### 当前覆盖矩阵

| 课程主题 | 当前实现 | 判定 |
| --- | --- | --- |
| FTP | vsftpd | CI #265 外部协议 E2E 通过 |
| SMB | Samba | CI #265 外部协议 E2E 通过 |
| NFS | UNFS3/NFSv3 | CI #265 外部协议 E2E 通过，含 RPC/Export/挂载读取 |
| DNS | BIND9 | CI #265 外部协议 E2E 通过，含 UDP/TCP 查询与 AXFR |
| SMTP | Postfix | CI #265 外部协议 E2E 通过，含 ESMTP 能力与 VRFY 枚举 |
| IMAP/POP3 | Dovecot | CI #265 外部协议 E2E 通过，含邮件/文件夹读取 |
| SNMP | Net-SNMP | CI #265 外部协议 E2E 通过，含 OID、extend 与只读边界 |
| MySQL | MariaDB（MySQL 协议兼容） | CI #265 外部协议 E2E 通过；引擎为 MariaDB，不宣称是 Oracle MySQL |
| MSSQL | — | 用户明确排除；不制作、不计为待完成项 |
| Oracle TNS | — | 用户明确排除；不制作、不计为待完成项 |
| IPMI | OpenIPMI 2.0.33 `ipmi_sim` + RMCP+ 兼容补丁 | CI #265 外部协议 E2E 通过，含 Suite 0 无认证 FRU、Suite 6 RAKP/Hashcat、Suite 3 认证会话 |
| Linux Remote Management | OpenSSH、RSH、Rlogin、Rexec、rsync | CI #265 外部协议 E2E 通过；R-Services 其他命令不计为已覆盖 |
| Windows Remote Management | 无 | 按用户要求排除 |
| TFTP/SFTP | TFTP；SFTP 由 OpenSSH 子系统提供 | TFTP E2E 通过；SFTP 随 OpenSSH 提供，未单独作为 Challenge 验收 |
| Domain Information / Cloud Resources / Staff | 无对应网络服务容器 | 不属于当前服务镜像，需另行设计对应练习 |

### Linux Remote Management 的后续完整度

当前 RSH Challenge 只验证 RSH 的信任关系与远程命令执行，不代表完整实现了所有 R-Services。后续若按 HTB Linux Remote Management 章节补齐，应先核对原课程涉及的 rcp、rexec、rlogin、rsh、rwho/rusers 等具体命令与服务，再决定哪些适合做独立 Challenge，避免为了开端口而模拟协议。

### 当前不纳入 Footprinting 的项目

Redis、Memcached、PostgreSQL、LDAP、WebDAV、RADIUS、IRC、Finger、Telnet、MQTT 不属于上述课程列出的 Footprinting 核心服务章节。本项目已从当前镜像与 Challenge 集合清理它们；若未来要教，应放到缓存、数据库、目录服务、Web 应用、AAA 或 IoT 专题，并提供对应课程依据。


## 36. 2026-12-24 精简版 13 项服务 E2E 验收记录

**状态：通过。** 精简后的服务镜像已在 GitHub Actions 中完成完整的协议级 E2E；本记录对应分支提交 `596e625cddcfa159777a78db79ff3d1f91e57650`，验收运行：[51463099288](https://github.com/10010100111000/AttackBoxModule/actions/runs/51463099288)。

### NFS RPC 故障根因

先前多轮失败并非目标端 NFS/rpcbind 未启动，也不是 Docker DNS 故障。攻击端镜像使用 `apt-get install --no-install-recommends` 安装 `nfs-common`，Debian 将 `netbase` 列为推荐包，因此攻击端没有安装 `netbase`。该包提供 `/etc/services` 与 `/etc/protocols` 中的服务/协议映射；缺少 RPC 所需的 `sunrpc` 映射时，`rpcinfo` 报 `RPC: Unknown host`，即使目标主机名解析和 TCP/111 连通正常也会失败。

修复：攻击端 Dockerfile 显式安装 `netbase`；E2E 在执行远程 RPC 枚举前验证 `getent services sunrpc` 与 `getent protocols tcp`。随后通过远程 `rpcinfo -p`、`showmount -e`、NFSv3 实际挂载与文件读取验证完整路径。没有通过放宽目标端访问控制或伪造本地 RPC 结果绕过测试。

### 13 项服务实际验收范围

- FTP：服务识别、匿名目录枚举和文件读取。
- SSH：Banner/主机密钥/认证方式识别、账户登录与文件权限。
- DNS：记录查询、权威信息、递归拒绝、AXFR。
- SMB：服务识别、匿名/Guest 共享与 NULL RPC 元数据。
- NFS：RPC/NFSv3 识别、Export 枚举、挂载、root_squash 边界验证。
- rsync：模块枚举、公开文件读取、离线口令审计、认证模块读写边界。
- TFTP：RRQ、错误响应与 WRQ 访问控制。
- SNMP：标准 OID、extend 信息和只读 Community。
- SMTP：Banner、ESMTP 能力与 VRFY 用户枚举。
- IMAP：认证、文件夹与邮件读取。
- POP3：STAT/LIST/UIDL 与邮件读取。
- MariaDB：引擎/Schema/Column 枚举、原生 Hash 审计和账户权限边界。
- RSH：`.rhosts` 信任配置与远程命令执行。

最终日志包含 `FOOTPRINTING_CORE_SERVICE_E2E=PASS`。本次资源快照为约 150.1 MiB / 512 MiB、42 PIDs；这是单次 CI 观察值，不作为所有运行环境的资源保证。

### 2026-12-24 后续复验：SSH 用户密钥与 MariaDB 隧道（CI #267）

本次复验在原 13 项服务 E2E 基线上加入跨服务 SSH 用户密钥链。运行对应代码提交为 `212d86bf4f70ff816f3f44d1413e4b58c229150b`，后续状态文档提交为 `4d022f327b7060cd1147124e1a283c1e3d0c62b0`。

- Docker 目标镜像构建、容器启动和健康检查通过；MariaDB 仅监听目标容器的 `127.0.0.1:3306`。
- SSH 用户密钥从 SMB 公钥和 rsync 候选私钥归档中完成匹配；错误候选被拒绝，密码认证被拒绝。
- 攻击端直接访问 TCP/3306 失败；通过 SSH 本地转发后完成 MariaDB 版本、Schema、Column、Flag 和账户权限查询。
- `PermitOpen` 拒绝转发至未授权的目标端口；隧道退出后，本地转发监听关闭。
- 最终日志包含 `FOOTPRINTING_CORE_SERVICE_E2E=PASS`。资源快照约 151.9 MiB / 512 MiB、0.07% CPU、45 PIDs。

此结果证明当前分支的服务实现和 E2E 通过，不代表镜像已发布。

### 2026-12-24 后续复验：FTP 匿名写入边界（CI #268）

在原有匿名目录枚举与文件读取之外，增加真实 FTP `STOR` 请求。vsftpd 显式关闭匿名上传、建目录和其他写操作；外部 E2E 确认服务端拒绝上传，且重新枚举后公共目录没有新增文件。CI #268 的目标镜像、攻击端镜像、健康检查和完整服务协议 E2E 全部通过。

### 2026-12-24 后续补强：SMB 方言协商与消息签名策略（CI #269）

SMB 配置显式限定最低方言为 `SMB2_02`、最高方言为 `SMB3_11`，并将 `server signing` 设为 `auto`。该策略保留 Guest 只读共享：SMB2/SMB3 协商中消息签名处于 enabled、not required 状态；SMB1 不再接受。外部 E2E 使用 Nmap 的 `smb-protocols` 与 `smb2-security-mode` NSE 脚本读取真实协商结果，并检查全部预期方言与签名状态。CI #269 首次运行在 E2E 方言断言处失败：Samba 实际接受全部五种预期方言，但 Nmap 7.93 将它们显示为 `202/210/300/302/311`，而测试错误地期待 `2.0.2/2.1/3.0/3.0.2/3.1.1`。同一份 Nmap 输出也显示消息签名为 enabled but not required；但 E2E 在前置方言格式断言处提前退出，因此签名状态断言尚未执行。已按实际输出修正测试与 Challenge。

**CI #270 已通过**（[GitHub Actions #270](https://github.com/10010100111000/AttackBoxModule/actions/runs/51601734687)）：五种 SMB2/SMB3 方言均被识别，SMB1 未被接受；Nmap `smb2-security-mode` 实际报告 `Message signing enabled but not required`。Guest 共享、NULL RPC 与完整 13 项服务 E2E 均通过。目标容器资源快照约 151.6 MiB / 512 MiB、0.07% CPU、45 PIDs。

CI #271 已通过（[GitHub Actions #271](https://github.com/10010100111000/AttackBoxModule/actions/runs/51603031854)）：外部攻击端通过 SMTP 提交 `MAIL FROM` 和外部域 `RCPT TO`，Postfix 在收件人阶段返回 `554 5.7.1 Relay access denied`；未认证外部中继被拒绝，完整 13 项服务 E2E 通过。资源快照约 152 MiB / 512 MiB、0.07% CPU、46 PIDs。

参考：[Samba smb.conf 官方文档](https://www.samba.org/samba/docs/current/man-html/smb.conf.5.html)、[Nmap smb-protocols](https://nmap.org/nsedoc/scripts/smb-protocols.html)、[Nmap smb2-security-mode](https://nmap.org/nsedoc/scripts/smb2-security-mode.html)。

### 2026-12-24 后续复验：IMAP STARTTLS 与 POP3 STLS 边界（CI #274）

本轮没有改变邮件内容或账户，直接对现有 Dovecot 服务检查预认证传输能力，并复用现有凭据验证未加密认证路径。

- IMAP：在预认证会话执行 CAPABILITY，确认服务提供 IMAP4rev1 但不提供 STARTTLS；随后通过普通 `imap://` 连接完成 guest LOGIN，读取 INBOX 与 Archive。
- POP3：在预认证会话执行 CAPA，确认服务提供 `USER` 和 `SASL PLAIN LOGIN`，但不提供 STLS；随后通过普通 TCP/110 USER/PASS 完成 admin 认证，执行 STAT/LIST/UIDL 并读取两封邮件。
- 首轮和第二轮失败均为 E2E 对 Dovecot 实际 CAPA 文本/CRLF 处理不准确；修正后 CI #274 的目标镜像、攻击端镜像、健康检查和完整协议 E2E 全部通过。

此轮没有新增 Flag，现有 Flag Manifest 1.9.0 的 IMAP/POP3 映射保持不变。

### 2026-12-24 Challenge / Flag Manifest 一致性复核

- 当前共有 14 个独立 Footprinting Challenge 文件（含独立 IPMI Challenge）。
- Challenge 正文共包含 19 个 Flag 答案；活动清单 `labs/footprinting/flags/releases/1.9.0.json` 包含 19 个唯一 Flag。
- 逐项比较 Challenge、活动 Manifest 与外部 E2E：19 个 Flag 集合完全一致，无缺失、无额外项、无重复项。
- E2E 对全部 19 个 Flag 均有对应的协议读取断言。FTP、SMB、SMTP 的新增写入/签名/中继边界属于访问控制行为验证，不额外制造 Flag；SMTP Challenge 因此没有独立 Flag。
- CI #267–#274 的 SSH、FTP、SMB、SMTP、IMAP、POP3 新增考点没有改变 Flag 内容，活动 Manifest 保持 `1.9.0`。

### 验收与发布边界

该结果只证明当前分支镜像和这 13 项核心服务协议练习通过 E2E，不代表镜像已发布。独立的 IPMI Challenge 仍按其单独的协议验收记录管理。Catalog 中 `footprinting` 仍标记为 `unpublished`；未经后续发布流程，不得把本次 CI 通过描述为线上版本已更新。Flag Manifest `1.7.0` 与 `1.8.0` 保留为历史版本，`1.9.0` 是当前活动清单；CI #267–#274 的新增考点均复用现有 Flag，没有新增 Flag。


## 37. IPMI 带外管理服务实现（2026-12-24）

**状态记录：协议级 E2E 已通过。**

**状态：已接入靶机镜像，CI #265 完成完整协议验收；镜像仍未发布。** 新增 `footprinting-ipmi`，使用 Debian Bookworm 的 OpenIPMI 2.0.33 `ipmi_sim` 提供真实 IPMI LAN / RMCP+ 协议处理，不使用静态 UDP 响应，也不依赖物理 BMC 或 Windows。

### 知识点与预期掌握

- IPMI over LAN 的服务识别、UDP/623 和 IPMI 2.0 版本确认。
- Cipher Suite 三个独立维度：认证算法、完整性算法和保密算法；理解 Suite 0、3、6 的安全差异。
- RMCP+ 无会话 Cipher Suite 枚举与会话协商的区别。
- RAKP2 认证材料的来源、HMAC-MD5 算法及离线口令审计边界。
- BMC FRU 库存数据的读取方式，以及带外管理面暴露的资产信息。

### 靶机实际暴露的攻击面

- UDP/623 提供 IPMI 2.0 服务。
- BMC 公布并接受 Cipher Suite 0、3、6。
- Suite 0（无认证 / 无完整性保护 / 无加密）可建立无认证管理会话，并可在不提供有效口令的情况下读取 FRU Product Asset Tag。
- Suite 6（HMAC-MD5 / 无完整性保护 / 无加密）用于 RAKP2 离线口令审计；固定版本 `zipmi` 获取材料后，Hashcat mode 50 可恢复测试账户口令。
- Suite 3（HMAC-SHA1 / HMAC-SHA1-96 / AES-CBC-128）用于正常认证管理会话和 FRU 读取；错误口令被拒绝。
- FRU Product Asset Tag 保存独立 Flag。

### 配置与实现边界

当前容器使用 Debian Bookworm OpenIPMI 2.0.33 的 `ipmi_sim` 提供协议级 BMC 行为。这不是静态 UDP 响应，但不包含真实主板、BIOS、固件、传感器电气读数或宿主机带外管理控制器。

为兼容 RMCP+ 无会话 Cipher Suite 查询，镜像构建阶段对 OpenIPMI 2.0.33 LAN 服务端应用局部源码补丁：允许无会话 RMCP+ 请求进入原有处理器，并以 RMCP+ Session ID 0 / Sequence 0 返回响应；Cipher Suite、RAKP 和 FRU 数据仍由 OpenIPMI 原有实现生成。

IPMI 模拟器由 `start-all-footprinting.sh` 单独启动；若模拟器或主服务组退出，入口脚本会使容器退出，而不是继续运行一个缺少 IPMI 的半残环境。健康检查同时确认模拟器进程、其余 11 个 Supervisor 服务和 Suite 3 管理会话。

### E2E 验收记录

CI #265（提交 `7f445a76`）通过，最终输出 `FOOTPRINTING_CORE_SERVICE_E2E=PASS`。IPMI 验收包括：

- Nmap 识别 UDP/623 和 IPMI 2.0。
- 未认证 RMCP+ Cipher Suite 枚举确认 Suite 3、6；独立的 Suite 0 探测确认无认证会话可建立，避免将会话可用性与枚举列表混为一谈。
- 已认证 Get Channel Cipher Suites 响应与枚举结果一致。
- `zipmi scan cipher-zero` 确认 Suite 0 可建立无认证管理会话。
- `ipmitool -C 0` 在无有效口令的情况下读取 FRU Asset Tag Flag。
- `zipmi scan rakp` 获取 admin 的 RAKP2 HMAC-MD5 材料。
- Hashcat mode 50 恢复测试口令。
- Suite 3 拒绝错误口令，并允许认证会话读取 FRU Flag。

### 资源快照与剩余事项

CI 目标容器启动并健康后、攻击端 E2E 开始前的资源快照：内存 151.9 MiB / 512 MiB、CPU 0.06%、44 PIDs。该数值是空闲阶段快照，不代表攻击期间峰值。

协议 E2E 与持续健康检查已通过；容器故障注入和显式重启恢复尚未单独验收。Catalog 仍为 `unpublished`，本次 CI 通过不代表镜像已发布。

参考：[OpenIPMI](https://github.com/cminyard/openipmi)、[Debian Bookworm openipmi 文件清单](https://packages.debian.org/bookworm/amd64/openipmi/filelist)、[zipmi](https://github.com/zenfish/zipmi)。


## 38. Linux R-Services 扩展实现（2026-12-24）

原实现只安装 `rsh-redone-server` 并在 inetd 中注册 RSH（TCP/514），因此当时只有 RSH 实际对外。当前分支改用 Debian Bookworm 的真实 `rsh-server`（netkit-rsh）组件，提供 `rexecd`、`rlogind` 和 `rshd`；`inetd.conf` 分别注册 Rexec（TCP/512）、Rlogin（TCP/513）和 RSH（TCP/514）。

### 实际验收范围

- TCP/512、513、514 均可从攻击端连接。
- RSH 使用 `.rhosts` 主机信任规则完成无口令远程命令，并读取 `support` 账户的备份记录。
- Rlogin 使用相同的主机信任配置建立交互式登录；E2E 等待登录 Shell 提示符后才发送命令，避免把测试时序问题误判为服务故障。
- Rexec 由真实 `rexecd` 处理，测试客户端使用 NUL 分隔的协议字段；以短于实现字段限制的错误口令发起认证，确认没有收到 Rexec 成功标记。Debian netkit-rsh 的 PAM 认证失败路径会直接结束会话，因此测试同时接受无成功标记的正常关闭或协议错误响应，不要求服务端一定返回错误字节。

### E2E 复盘与最终状态

- CI #260：目标镜像构建、启动和健康检查通过；Rlogin E2E 过早发送命令，未等待交互式 Shell 提示符。
- CI #261：Rlogin 改用 Expect 后通过；Rexec 测试口令超出服务端字段长度，导致连接提前中止。
- CI #262：缩短口令后，完整 E2E 通过；但 Rexec 的拒绝断言仍然过于宽松。
- CI #264：一次测试代码编辑把 NUL 分隔符多转义了一层，协议请求格式错误，未通过。
- **CI #265：最终通过。** 使用正确的 NUL 分隔符和短口令，验证三个端口、RSH 信任访问、Rlogin 交互式登录及 Rexec 错误口令拒绝；最终日志输出 `FOOTPRINTING_CORE_SERVICE_E2E=PASS`。

本次目标容器启动并健康后的资源快照为 151.7 MiB / 512 MiB、CPU 0.06%、45 PIDs。该值是攻击端 E2E 开始前的单次快照，不代表运行峰值。

**状态：RSH、Rlogin、Rexec 三项协议练习已实现并通过 CI #265；这不代表 rcp、rwho、rusers 等全部 R-Services 子主题已覆盖。** Footprinting 镜像仍为 `unpublished`，本次 CI 不代表镜像已发布或已合并 main。

参考：[Debian rsh-redone-server](https://packages.debian.org/bookworm/rsh-redone-server)、[Debian rsh-server](https://packages.debian.org/bookworm/rsh-server)、[rexecd protocol](https://manpages.debian.org/bookworm/rsh-server/in.rexecd.8.en.html)。


## 39. 明确排除的服务（2026-12-24）

用户已明确决定不制作 MSSQL 和 Oracle TNS。两者虽然出现在 HTB Academy Footprinting 的官方目录中，但不属于本项目最终选定的靶机范围。

- 不制作 MSSQL 或 Oracle TNS Challenge。
- 不创建 `footprinting-mssql`、`footprinting-oracle` 等独立 Lab 镜像。
- 不在当前 Debian 多服务镜像中加入数据库，也不开发静态响应、协议代理或其他替代服务。
- 不再为这两项进行资源、基础镜像、许可或部署方案评估。
- 完成率与待办清单按用户确认的项目范围计算，不把这两项记为未完成或平台缺口。

HTB 官方课程目录仍可作为来源参考；官方目录中存在某章节，不代表本项目必须制作该章节对应的靶机。


## 40. SSH 考点深度复盘与扩展方案（2026-12-24）

### 当前考点与缺口

当前 `footprinting-ssh` 主要覆盖 SSH-2.0 Banner、服务端 Ed25519/RSA Host Key、SHA256 指纹、服务器公布的 `publickey,password` 认证方式、密码登录，以及登录后文件/目录只读权限。E2E 实际使用 `sshpass` 的密码路径；虽然服务器开启了 `PubkeyAuthentication`，但没有实际验证用户公钥认证。

必须区分两类密钥：

- **Host Key（主机密钥）**：服务端证明“我是这台 SSH 服务器”；`ssh-keyscan` 获取的是服务端公钥，不是学员用于登录的用户公钥。
- **User Key（用户密钥）**：客户端使用私钥证明“我是被授权的用户”；服务端在目标账户的 `authorized_keys` 中保存对应公钥。

因此，当前 SSH Challenge 里的 Host Key 枚举不能算作用户密钥认证考点。当前 E2E 也没有使用 `ssh -L`、`ssh -D` 或 `ssh -R`。另外，MariaDB 目前监听 `0.0.0.0:3306` 并对外暴露，学员可以直接连接数据库，SSH 隧道没有实际用途。

### 建议新增的知识目标

1. **Host Key 与 User Key 的区别**：识别服务器身份密钥、用户认证密钥、`authorized_keys` 的作用；理解公钥可以公开，私钥才是认证凭据。
2. **跨服务凭据关联**：从一个公开文件服务取得用户公钥/指纹或部署账户线索，再从另一个公开归档中找到候选私钥；使用 `ssh-keygen -lf` 或 `ssh-keygen -y` 验证密钥配对，拒绝只凭文件名猜测。
3. **真实公钥认证**：使用找到的私钥登录对应账户；验证错误/诱饵私钥被拒绝，并检查私钥权限、密钥注释、账户映射和登录后的实际权限。
4. **SSH Local Port Forwarding**：通过 `ssh -L` 将攻击端本地端口映射到目标端仅监听 `127.0.0.1` 的服务；理解连接由 SSH 服务端在目标侧发起，而不是要求攻击端直接访问内部监听地址。
5. **转发授权边界**：区分 `AllowTcpForwarding` 与 `PermitOpen`；验证允许的目标端口可转发、未授权目标端口被拒绝。当前阶段重点考察 Local Forwarding（`-L`）；`-D` SOCKS 动态转发和 `-R` 反向转发只做概念辨析，不为凑考点增加额外服务。

### 推荐的单容器实现路径

保持当前单容器架构，不引入容器间通信：

- SMB Guest 公共共享放置一份用户公钥和部署线索，说明密钥归属账户，但不直接给出私钥。
- rsync 的公开 `releases` 模块放置一个备份归档，内含多个候选 SSH 私钥（至少一个诱饵）；学员需将私钥派生出的公钥与 SMB 中的公钥/指纹匹配。
- 将匹配的公钥配置到 SSH 账户的 `authorized_keys`，使该账户实际使用公钥认证。为使该考点成为必经路径，应关闭该账户的密码认证，不能保留一个同样容易的弱密码绕过路线。
- 将现有 MariaDB 改为仅监听 `127.0.0.1:3306`，不再把 TCP/3306 暴露给攻击网络；通过 SSH `-L` 映射到攻击端本地高位端口后，再使用 MariaDB 客户端完成数据库枚举。
- SSH 服务端显式配置 `AllowTcpForwarding local` 和 `PermitOpen 127.0.0.1:3306`，使转发能力清晰且受限，而不是依赖 OpenSSH 默认值。

这样形成一条真实的跨服务链：**SMB 公钥线索 → rsync 备份中的候选私钥 → SSH 公钥认证 → SSH 本地端口转发 → Loopback-only MariaDB → 数据库权限与 Flag**。所有服务仍在同一容器中，符合当前资源和网络架构。

### 必须增加的外部 E2E

- 从 SMB 公共共享读取用户公钥；从 rsync 公开模块下载候选私钥归档。
- 验证只有与授权公钥匹配的私钥能登录；错误私钥和密码认证均失败。
- 使用 SSH Host Key 独立建立/验证 `known_hosts`，避免把 Host Key 当作 User Key。
- 确认攻击端无法直接连接目标 TCP/3306。
- 建立 `ssh -L local_port:127.0.0.1:3306` 隧道后，确认可通过本地映射端口完成真实 MariaDB 查询。
- 确认 `PermitOpen` 以外的目标端口不能通过同一 SSH 账户转发。
- 隧道退出后，本地映射失效；目标容器健康检查不因隧道生命周期改变。

### 对其他服务考点深度的初步判断

- **已有较完整行为链**：NFS（Export/挂载/no_root_squash）、DNS（记录/递归/AXFR）、SNMP（OID/extend/SET 边界）、IPMI（Suite/RAKP/FRU）、rsync（模块/凭据/只读边界）、R-Services（信任/交互登录/口令认证）。
- **服务边界补强已完成**：FTP 匿名写入拒绝（CI #268）、SMB 方言协商/签名策略（CI #270）、SMTP 未认证外部中继拒绝（CI #271）、IMAP/POP3 TLS 能力、显式 STARTTLS/STLS 拒绝及明文认证边界（CI #274/#275）均已通过协议级 E2E。
- **考核形式要求**：尽量让学员执行真实枚举、密钥匹配、会话建立、文件读取或访问拒绝；不要把“默认端口是多少”“某个算法叫什么”作为主要完成条件。Quiz 可检查关键概念，Flag 必须来自实际服务行为。

**实现状态（2026-12-24）：**

- 已在 `feat/enterprise-footprinting` 落地 SSH 用户密钥认证与 MariaDB Loopback 隧道链。SMB Guest 共享发布维护账户公钥与账户线索；rsync `releases` 模块发布包含一把匹配私钥和一把诱饵私钥的候选归档。
- SSH 维护账户仅允许 `publickey` 认证；显式设置 `AllowTcpForwarding local` 与 `PermitOpen 127.0.0.1:3306`。服务端 Host Key 仍独立用于服务器身份验证。
- MariaDB 改为仅监听 `127.0.0.1:3306`，数据库账户授权限定到 `127.0.0.1`；Docker 对外端口声明已移除。
- SSH 与 MariaDB Challenge 已同步改为跨服务密钥关联、公钥登录和 SSH 本地转发路径；原有数据库 Flag 不变。
- 代码提交：`68ad0c3`；Docker 归档权限路径修正：`212d86b`。
- CI #266 曾在 Docker 构建阶段因归档扩展名不一致失败；已修正。
- **CI #267 已通过**（[GitHub Actions #267](https://github.com/10010100111000/AttackBoxModule/actions/runs/51563249512)）：目标镜像构建、容器启动与健康检查、独立攻击端镜像构建，以及全部 13 项服务的协议级 E2E 均通过。
- 新增链路实际通过：SMB Guest 公钥线索 → rsync 候选私钥匹配（含诱饵拒绝）→ SSH publickey-only 登录 → Loopback-only MariaDB 本地转发 → 数据库查询与权限边界 → `PermitOpen` 未授权目标拒绝 → 隧道关闭后本地监听清理。
- CI #267 资源快照：约 151.9 MiB / 512 MiB、0.07% CPU、45 PIDs；CI #268 资源快照：约 151.7 MiB / 512 MiB、0.08% CPU、44 PIDs。均为单次运行观测值，不作为资源保证。

**验收状态：SSH/MariaDB、FTP 匿名写入边界、SMB 方言/签名策略、SMTP 外部中继拒绝及 IMAP/POP3 TLS 能力与明文认证边界均已通过协议级 E2E。**

- CI #272：IMAP STARTTLS 检查通过；POP3 CAPA 响应格式断言最初未匹配 Dovecot 实际返回值。
- CI #273：修正为匹配 `+OK` 和 `USER` 后，发现网络响应为 CRLF，严格行匹配未先规范化换行。
- CI #274 已通过（[GitHub Actions #274](https://github.com/10010100111000/AttackBoxModule/actions/runs/51606600142)）：IMAP 预认证 CAPABILITY 不提供 STARTTLS，普通未加密 LOGIN 认证和邮件读取成功；POP3 CAPA 不提供 STLS，普通未加密 USER/PASS、STAT/LIST/UIDL 和两封邮件读取成功。完整 13 项服务协议 E2E 通过。
- CI #275 已通过（[GitHub Actions #275](https://github.com/10010100111000/AttackBoxModule/actions/runs/51616500111)：在 IMAP 中显式发送 STARTTLS，确认服务端返回拒绝后普通 LOGIN 成功；在 POP3 中显式发送 STLS，确认服务端返回 `-ERR` 后 USER/PASS 与 STAT 成功。全部 13 个服务组的完整协议 E2E 通过，日志共记录 71 条 `PASS` 检查，最终标记 `FOOTPRINTING_CORE_SERVICE_E2E=PASS`。
- CI #275 资源快照约 152.2 MiB / 512 MiB、0.06% CPU、45 PIDs；仅代表该次运行观测值。
- CI #274 资源快照约 151.9 MiB / 512 MiB、0.08% CPU、44 PIDs；CI #275 资源快照约 152.2 MiB / 512 MiB、0.06% CPU、45 PIDs。均为单次运行观测值，不作为资源保证。

**实现与协议验收已完成；正式镜像发布仍在进行。** 14 个独立 Challenge 文件、19 个唯一 Flag 与活动 Manifest 一致；13 个服务组完整 E2E 通过。正式发布 CI #4014 的镜像构建成功，但启动健康检查发现 `tftpd-hpa` 在内部网络中因字面绑定地址 `0.0.0.0:69` 解析失败并退出 66，未执行 GHCR 推送，Catalog 保持 `unpublished`。现改为 `--ipv4 --address :69`，由 tftpd-hpa 使用 IPv4 通配地址绑定 UDP/69；等待新的 main 发布流水线完成健康检查与推送。
