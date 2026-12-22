# Network Services / Footprinting Lab 设计基线

> 状态：方案阶段；尚未实现 Dockerfile、服务配置、Flag Manifest、Challenge 或 CI。
> 暂定 Lab slug：`footprinting`
> 目标分支：`feat/enterprise-footprinting`

## 1. 目标与边界

制作一台面向网络服务侦察、协议交互、信息枚举和服务配置审计的综合 Linux Docker 靶机。参考 HTB Footprinting / Attacking Common Services 的教学覆盖面、Metasploitable 的单主机多服务思路，以及 OffSec Proving Grounds 的独立机器练习方式。

这不是一条预先规定的 Web → User → Root 攻击链，也不是把多个漏洞强行串成一个 Boot2Root。第一阶段先完成多个可独立练习的服务目标；是否设计终极综合考察留待后续，不在当前实现范围内预设。

### 用户已确认的约束

1. 靶机内不安装 Nmap、Hydra、John、Hashcat、smbclient、dig 等攻击/枚举工具。工具由 AttackBox 提供。
2. 靶机内不放用户名或密码字典，不在运行时下载字典。
3. 创建服务账户时，用户名从 SecLists 常用用户名列表中挑选真实常见名称，不随机生成，也不需要把整份字典复制进镜像。
4. 如需弱密码考察，可从 RockYou 前部挑选少量、可重复的常见密码作为特定账户密码；不把完整 RockYou 或其子集作为靶机内的爆破字典。具体凭据只在服务配置/初始化中使用，不额外安装攻击工具。
5. 每个纳入教学范围的服务都必须有自己的可验证 Flag/目标，证明学员确实完成了该服务对应的操作。Flag 不限定为 User / Root。
6. Flag 的承载形式按服务和考点决定，可以是服务可访问的文件内容、文件名、DNS 记录、SNMP 信息、邮件内容、LDAP 属性、数据库记录、共享文件或其他真实业务对象。不得为 Flag 创建通用隐藏接口或测试捷径。
7. 每个服务目标都应从全新实例独立开始，不依赖其他服务的利用结果、凭据、数据库修改或 Challenge 完成状态。
8. 服务之间允许存在自然、可选的业务背景关联，但不设置强制依赖，不要求玩家先完成 DNS 才能做 SMB，也不要求先拿到邮件凭据才能做 FTP。
9. 不强制获得 Shell，不强制 User / Root 两枚 Flag。若某个服务的合理教学终点只是读取特定数据、识别配置或访问受限资源，到达该目标即可。
10. 当前只做 Linux amd64 Docker。Windows 专有服务、AD 和需要真实 Windows 主机的练习不纳入本 Lab。

## 2. 教学结构与 Challenge 拆分

- 一个 Lab 镜像承载多项服务练习。
- 每项服务目标独立设置 Flag；后续可按单服务或合理的小型服务组拆成多道 Challenge。
- 每道 Challenge 从新实例开始，能够单独完成自己的服务目标。
- 同一个 Lab 的多个 Challenge 可以共享镜像，但不能共享玩家前一题留下的状态。
- 每项服务的 Flag 都要有独立的外部玩家路径 E2E，逐个验证其获取方式和精确值；不能只检查容器内文件存在。
- 当前阶段不设计最终综合攻击链，不预设最后必须 SSH 或 Root。

### Flag 设计规则

每个服务先明确：
- 玩家通过哪个协议/服务交互；
- 需要使用哪类客户端或枚举工具；
- 玩家观察到什么真实信息；
- 需要跨越什么访问边界或完成什么操作；
- 最终取得的 Flag 放在哪个真实服务对象中；
- 从全新实例出发的验证路径；
- 对应的健康检查和 E2E 断言。

Flag 应证明服务目标已完成，而不是证明玩家只发现了端口。纯版本识别、服务 banner 或一般枚举过程可用 Question 检查；用户明确要求的每服务 Flag 必须另有服务内可取得的目标。若某个协议本身只是另一个服务的必要支撑组件（例如 NFS 使用的 rpcbind），应在范围表中标明其支撑关系，不能把一个没有独立学习目标的守护进程伪装成额外的独立练习。

Flag 值格式、文件名能否直接作为 `kind: flag` 答案，以及 Quiz/Manifest 的精确约束，在正式实现前对照 AttackBox 当前解析器和 Flag 校验代码确认；不要擅自假设平台一定接受任意字符串。

## 3. 公开课程与靶机参考

| 来源 | 借鉴内容 | 使用边界 |
|---|---|---|
| [HTB Academy - Footprinting](https://academy.hackthebox.com/course/preview/footprinting) | FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、数据库、Oracle TNS、IPMI、远程管理协议等覆盖范围；手工枚举与分节练习 | 作为服务覆盖清单，不照搬其 Windows/硬件专属环境 |
| [HTB Academy - Attacking Common Services](https://academy.hackthebox.com/course/preview/attacking-common-services) | SMB、FTP、邮件、数据库的客户端交互和工具选择；认证、权限、网络条件等判断 | 工具在 AttackBox，不安装进靶机 |
| [Rapid7 - Metasploitable 2 Setup Guide](https://www.rapid7.com/globalassets/external/docs/download/Metasploit_Metasploitable_Set_Up_Guide.pdf) | 单台 Linux 主机整合 Telnet、SMTP、DNS、HTTP、NetBIOS/SMB、MySQL、PostgreSQL、distcc 等服务 | 借鉴覆盖面，不照搬陈旧版本或不安全漏洞堆叠 |
| [OffSec - Getting Started with PG Play and Practice](https://help.offsec.com/hc/en-us/articles/360048318472-Getting-Started-with-PG-Play-and-Practice) | 独立机器启动、玩家自行枚举、按目标提交 Flag 的练习形式 | 作为练习体验参考，不将 PG 的 Windows 机器纳入本 Lab |
| [OffSec - Rules of the Game](https://help.offsec.com/hc/en-us/articles/360048114312-Rules-of-the-Game) | 独立实例、Flag 提交、资源使用和练习节奏 | 不照搬其运行平台实现 |

参考原则：官方课程用来确认应覆盖哪些协议和工具；真实靶机/公开 Writeup 用来确认服务的实际交互和典型错误配置；上游官方文档/源码用来锁定组件、版本和行为。不能仅凭某篇 Writeup 推断服务功能，也不能用自制假服务冒充真实协议。

## 4. 服务候选清单

以下是候选池，不代表不经验证就全部安装。正式范围要逐项核实真实教学价值、Linux 可实现性、容器权限、资源开销、维护成本和独立 Flag 路径。目标是尽可能丰富，但不为了端口数量引入没有有效考点的服务。

### 4.1 第一优先级：常见基础服务

| 服务 | Linux 实现候选 | 主要练习方向 | Flag 目标方向 |
|---|---|---|---|
| FTP | vsftpd | 匿名/认证访问、目录与文件权限、文件传输 | 通过 FTP 可取得的独立文件或文件内容 |
| SSH | OpenSSH | SSH 认证、密钥、认证方式与访问控制 | 通过 SSH/SFTP 的独立资源或授权结果；不强制获得 Shell |
| Telnet | telnetd / 兼容实现 | 明文协议、服务交互、认证配置 | Telnet 会话可读取的独立业务内容 |
| DNS | BIND9 | 记录查询、区域传送、反向解析、子域/主机名枚举 | DNS 响应中的专用记录值或其他 DNS 目标 |
| SMTP | Postfix | Banner、命令交互、收件人验证边界、邮件投递行为 | SMTP 可观察/投递后取得的独立邮件目标 |
| IMAP / POP3 | Dovecot | 邮箱认证、文件夹/邮件枚举、邮件读取 | 邮件正文、附件或邮箱中的专用目标 |
| SMB | Samba standalone | 工作组/服务信息、共享枚举、匿名/认证访问、读写权限 | 独立共享中的文件/内容 |
| NFS | nfs-kernel-server | Export 枚举、挂载、UID/GID 与文件权限 | NFS Export 中独立可取得的文件/内容 |
| rsync | rsync daemon | 模块枚举、列表、只读/写入配置、文件同步 | 指定模块内的独立文件/内容 |
| TFTP | tftpd-hpa 或轻量实现 | 无认证文件传输、配置文件发现、读写边界 | TFTP 可读取的专用配置/文件 |
| SNMP | Net-SNMP | Community、OID、系统/接口/进程信息枚举 | 专用 OID 值或可验证的管理信息 |
| LDAP | OpenLDAP | Root DSE、Naming Context、匿名/认证查询、属性读取 | 目录中的专用条目或属性值 |

### 4.2 第二优先级：数据库与缓存

| 服务 | Linux 实现候选 | 主要练习方向 | Flag 目标方向 |
|---|---|---|---|
| MySQL / MariaDB | MariaDB | 连接、认证、Schema/Table/Column 枚举、权限边界 | 专用记录或业务字段 |
| PostgreSQL | PostgreSQL | 连接、认证、数据库/Schema/Role 枚举、权限边界 | 专用记录或业务字段 |
| Redis | Redis | 认证配置、键空间/数据类型、危险配置边界 | 专用 Key/Value 或业务缓存数据 |

数据库服务需要控制初始化规模和内存；优先采用轻量配置，不为了数量同时引入大型数据库管理平台。

### 4.3 第三优先级：文件、远程管理和遗留服务

| 服务 | Linux 实现候选 | 主要练习方向 | 取舍说明 |
|---|---|---|---|
| WebDAV | Apache mod_dav | Web 文件服务、认证、目录/写入权限 | 作为文件服务协议练习；不将 Web 漏洞作为主线 |
| VNC | TigerVNC / x11vnc | 远程图形访问、认证与暴露面 | 需评估桌面依赖和内存开销 |
| R-services | rsh / rlogin / rexec | 信任关系、明文认证、传统远程执行协议 | 仅在真实 Linux 组件与独立目标可验证时纳入 |
| distccd | distcc daemon | 远程编译服务、访问控制和危险配置 | Metasploitable 风格的扩展项；必须验证真实服务行为 |
| RMI Registry | OpenJDK RMI | Java 远程对象服务发现与交互 | 需评估 JVM 体积和内存，不默认纳入 |
| IRC | InspIRCd 或轻量 IRC daemon | 服务识别、Banner、协议交互、信息披露 | 只有存在明确教学目标和独立 Flag 才纳入 |
| AJP | Tomcat AJP Connector | 应用服务器连接器识别与配置边界 | 作为应用服务器协议扩展，需评估组件开销 |
| HTTP/HTTPS | Apache / Nginx | 仅承担 WebDAV、服务信息或必要的协议承载 | 不把本 Lab 变成 Web 漏洞综合靶机 |

### 4.4 暂不纳入

- Windows RDP、WinRM、Active Directory/Kerberos 域环境：依赖 Windows 专有行为或真实域环境；Linux Samba/xrdp 不得冒充 Windows。
- IPMI：依赖真实带外管理控制器，不能用普通 Linux TCP 服务伪造。
- Oracle TNS：真实 Oracle 环境体积与资源成本较高，先保留为研究候选。
- MSSQL：虽存在 Linux 部署方式，但资源、许可/分发和运行复杂度需单独评估，不为覆盖清单强行塞入第一版。
- Docker API、容器逃逸和宿主机内核攻击：不属于本 Lab 目标。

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
- 不随机生成无意义用户名，不把完整 SecLists 或用户名字典放进靶机。
- 用户名与服务角色/业务用途匹配；不要为了覆盖名单而创建大量无用账户。

参考源：[SecLists - Usernames/top-usernames-shortlist.txt](https://github.com/danielmiessler/SecLists/blob/master/Usernames/top-usernames-shortlist.txt)。

### 密码

- 若某个服务明确考察弱口令或凭据审计，可从 RockYou 前部选择少量常见密码，保证实验可重复。
- 不把 RockYou 全量文件或截取子集作为靶机内的字典，也不在容器启动时下载字典。
- 不对所有服务统一设置同一弱密码；每个凭据场景要有明确学习目标。
- E2E 使用有限尝试、短超时和低并发，避免资源消耗及不稳定性。

参考源：[SecLists](https://github.com/danielmiessler/SecLists)；RockYou 具体来源、版本和截取方式在实现前锁定并记录。

## 7. 工具与 AttackBox 边界

攻击工具只在 AttackBox 一侧提供。正式实现前核对 AttackBox 已有工具，形成“服务 → 推荐工具 → 必要参数/输出 → 学员应观察的证据”矩阵；缺少工具时单独提出 AttackBox 工具需求，不把工具塞进靶机镜像。

候选工具类别包括：
- 通用发现：Nmap、Netcat、curl、OpenSSL 客户端。
- DNS：dig、dnsrecon、fierce。
- FTP/文件：ftp、lftp、smbclient、smbmap、showmount、rpcinfo、rsync、tftp。
- SMTP/邮件：swaks、smtp-user-enum、IMAP/POP3 客户端。
- SNMP：snmpwalk、snmpget、onesixtyone。
- LDAP：ldapsearch。
- 数据库：mysql/mariadb client、psql、redis-cli。
- 凭据审计：Hydra；离线 Hash 场景才使用 John/Hashcat。

工具是学员完成目标的手段，不是靶机内的依赖。每道 Challenge 要考察工具选择、参数理解或结果判断中的实际能力，不要求机械执行所有工具。

## 8. Docker 与资源约束

- 一个 Lab 默认一个 Linux amd64 Docker 镜像、一个容器实例；不假定 Worker 支持多容器编排。
- 服务必须使用真实协议实现和真实组件，不用只返回预设字符串的假服务冒充。
- 所有服务需在同一容器内可靠启动、退出和重启；每项服务有独立健康检查或可验证探测。
- 资源预算优先于服务数量：先测基础镜像、服务常驻内存、启动时间、镜像体积和并发实例成本，再确定最终集合。
- 优先 Debian slim / Alpine 中行为兼容且维护成本合理的真实组件；不要为了轻量而改变关键协议行为。
- NFS、RPC 等可能依赖宿主内核/容器权限的服务必须先做 Docker 可行性验证；无法在当前 Worker 安全运行时明确标记不纳入，不能使用特权容器、宿主目录挂载或 Docker socket 兜底。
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

### Phase 0 - 研究和范围冻结（当前阶段）

- 对照 HTB Footprinting、Attacking Common Services、Metasploitable 2、OffSec PG 和 VulnHub 的公开服务练习。
- 补充每种服务的官方文档、真实 Linux 组件、典型枚举工具和可观察行为。
- 核对 AttackBox 工具现状。
- 调查仓库现有服务实现和可复用配置。
- 对候选服务评估资源、容器可行性、独立 Flag 设计和 E2E 路径。
- 输出最终纳入/不纳入清单，不开始大规模 Docker 实现。

### Phase 1 - 服务原型与独立目标

- 先完成少量代表性服务原型，验证同容器多服务启动、资源和健康检查。
- 每个服务定义独立 Flag 和独立 E2E 路径。
- 逐步扩充服务，避免一次性引入大量无法稳定运行的组件。

### Phase 2 - 完整实现

- 固定基础镜像和上游组件版本。
- 完成配置、业务数据、权限边界、Flag Manifest、启动脚本和服务健康检查。
- 不安装攻击工具和字典。
- 为每个服务编写从全新实例出发的外部 E2E。

### Phase 3 - Challenge 与发布验收

- 按服务或合理服务组拆分独立 Challenge。
- 每个服务 Flag 与 Manifest、初始化数据和 `quiz.answer` 精确一致。
- 完成镜像构建、全服务 Healthcheck、资源测试、重置测试和每个 Flag 的玩家路径 E2E。
- 更新 `catalog/lab-images.json` 及必要课程目录；执行仓库校验。
- 不设计或要求终极综合攻击链，除非后续单独确认。

## 11. 当前明确不做

- 不做 Windows/AD 实验。
- 不安装攻击工具或字典到靶机。
- 不要求所有服务共享一套账户或密码。
- 不把所有服务串成固定攻击链。
- 不要求每道服务题都拿到 SSH、User 或 Root。
- 不把单纯开放端口当作完成服务教学。
- 不为了 Flag 数量创建没有真实服务行为支撑的隐藏接口。
- 不在当前阶段设计终极综合题。

## 12. 当前待研究事项

1. 各候选服务在单容器中的真实运行和资源成本。
2. NFS/RPC 的 Worker/Docker 权限可行性。
3. 邮件服务是否同时纳入 SMTP、IMAP、POP3，以及如何为每个独立目标设置 Flag。
4. R-services、distccd、RMI、IRC、AJP、VNC 等遗留/扩展服务是否具有足够教学价值。
5. AttackBox 当前已安装工具与缺口。
6. `kind: flag` 对非传统 Flag 值（例如文件名、特定记录值）的实际校验能力。
7. 服务目标拆成多少道 Challenge 最自然；每道题如何从全新实例独立完成。

