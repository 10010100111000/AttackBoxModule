# Network Services / Footprinting Lab 设计基线

> 状态：21 项基础服务协议 E2E 已通过（CI #51101176669）；FTP、SMB、LDAP、DNS、SNMP、MariaDB、PostgreSQL、SMTP、IMAP、POP3、Redis、Memcached、rsync、TFTP 十四项多阶段扩展均已通过完整 E2E（TFTP CI #51273468283）；WebDAV 双集合与只读方法边界已通过完整 E2E（CI #51284488411）；SSH 多阶段扩展已通过完整 E2E（CI #51287223453）。Telnet 多阶段扩展正在验收；RADIUS 多阶段扩展已进入实现。当前未合并 main、未发布镜像。
> 暂定 Lab slug：`footprinting`
> 目标分支：`feat/enterprise-footprinting`

## 1. 目标与边界

制作一台面向网络服务侦察、协议交互、信息枚举和服务配置审计的综合 Linux Docker 靶机。参考 HTB Footprinting / Attacking Common Services 的教学覆盖面、Metasploitable 的单主机多服务思路，以及 OffSec Proving Grounds 的独立机器练习方式。

这不是一条预先规定的 Web → User → Root 攻击链，也不是把多个漏洞强行串成一个 Boot2Root。第一阶段先完成多个可独立练习的服务目标；是否设计终极综合考察留待后续，不在当前实现范围内预设。

### 用户已确认的约束

1. 服务端使用真实协议组件和可验证的业务数据；每个纳入范围的服务都要有独立学习目标与 Flag。
2. 创建服务账户时，用户名从 SecLists 常用用户名列表中挑选真实常见名称，不随机生成，也不需要把整份字典复制进镜像。
3. 如需弱密码考察，可从 RockYou 前部挑选少量、可重复的常见密码，按具体服务和账户设置，保证测试可复现。
4. Flag 的承载形式按服务和考点决定，可以是服务可访问的文件内容、文件名、DNS 记录、SNMP 信息、邮件内容、LDAP 属性、数据库记录、共享文件或其他真实业务对象。不得为 Flag 创建通用隐藏接口或测试捷径。
5. 每个服务目标都应从全新实例独立开始，不依赖其他服务的利用结果、凭据、数据库修改或 Challenge 完成状态。
6. 服务之间允许存在自然、可选的业务背景关联，但不设置强制依赖，不要求玩家先完成 DNS 才能做 SMB，也不要求先拿到邮件凭据才能做 FTP。
7. 不强制获得 Shell，不强制 User / Root 两枚 Flag。若某个服务的合理教学终点只是读取特定数据、识别配置或访问受限资源，到达该目标即可。
8. 当前只做 Linux amd64 Docker。Windows 专有服务、AD 和需要真实 Windows 主机的练习不纳入本 Lab。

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
| [HTB Academy - Attacking Common Services](https://academy.hackthebox.com/course/preview/attacking-common-services) | SMB、FTP、邮件、数据库的客户端交互和工具选择；认证、权限、网络条件等判断 | 借鉴实际操作、结果分析和后续判断，不照搬课程步骤 |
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
- 不随机生成无意义用户名；用户名只用于设计与初始化实际需要的服务账户。
- 用户名与服务角色/业务用途匹配；不要为了覆盖名单而创建大量无用账户。

参考源：[SecLists - Usernames/top-usernames-shortlist.txt](https://github.com/danielmiessler/SecLists/blob/master/Usernames/top-usernames-shortlist.txt)。

### 密码

- 若某个服务明确考察弱口令或凭据审计，可从 RockYou 前部选择少量常见密码，保证实验可重复。
- 不把 RockYou 全量文件或截取子集作为靶机内的字典，也不在容器启动时下载字典。
- 不对所有服务统一设置同一弱密码；每个凭据场景要有明确学习目标。
- E2E 使用有限尝试、短超时和低并发，避免资源消耗及不稳定性。

参考源：[SecLists](https://github.com/danielmiessler/SecLists)；RockYou 具体来源、版本和截取方式在实现前锁定并记录。

## 7. 学员工具能力与操作目标

本 Lab 要考察的是学员能否根据服务特征选择合适工具、正确组织查询或认证请求、读懂输出并决定下一步操作。工具名称不是学习目标本身，也不要求每道题机械使用所有候选工具。

工具考察按以下层次设计：

1. **发现与识别**：使用 Nmap 等工具识别 TCP/UDP 端口、服务类型和版本；理解 UDP 的扫描不确定性、端口状态与服务版本信息。
2. **协议枚举**：使用对应客户端查询服务信息、目录、记录、共享、用户、OID、Schema 或缓存键；理解查询范围与返回字段。
3. **认证与访问边界**：识别匿名访问、弱口令、共享密钥、明文认证、主机信任和角色权限之间的区别；只在确有教学目标的服务上做有限凭据审计。
4. **手工交互与故障判断**：必要时使用 Netcat、curl、OpenSSL 客户端或协议专用客户端发送请求，理解状态码、响应码、协议阶段和错误信息。
5. **结果解释与下一步**：从输出中确定可访问对象、权限范围、配置问题或后续查询方向，而不是只提交工具打印出来的字符串。

候选工具与典型用途：

- 通用发现：Nmap、Netcat、curl。
- DNS：dig、dnsrecon、fierce。
- FTP/文件：ftp、lftp、smbclient、smbmap、rsync、tftp。
- SMB：smbclient、smbmap、enum4linux-ng。
- SMTP/邮件：swaks、smtp-user-enum、curl 的 IMAP/POP3 支持、Netcat；需要加密连接时使用 OpenSSL 客户端。
- SNMP：snmpwalk、snmpget、onesixtyone。
- LDAP：ldapsearch。
- 数据库与缓存：mysql/mariadb client、psql、redis-cli；Memcached 可使用 Netcat 文本协议交互。
- WebDAV：curl、cadaver。
- 认证审计：Hydra 仅用于确实存在在线口令认证且适合有限尝试的服务；RADIUS 使用 radclient/radtest 检查 Access-Request 与响应属性。
- Hash 分析：只有当某项服务真实提供可获取的密码 Hash 时，才考虑 John/Hashcat；当前服务清单不应为了展示工具而强行制造 Hash 目标。

每道 Challenge 应在设计映射中写明：推荐工具、使用目的、关键参数或协议操作、需要观察的输出、玩家据此作出的判断。工具可以有替代客户端，但不能把工具名列表当成考点。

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
- 为每项服务确定学员需要完成的发现、枚举、认证/访问、协议交互和结果判断；记录适用工具、关键参数、预期输出与下一步决策。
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
- 为每个服务编写从全新实例出发的外部 E2E。

### Phase 3 - Challenge 与发布验收

- 按服务或合理服务组拆分独立 Challenge。
- 每个服务 Flag 与 Manifest、初始化数据和 `quiz.answer` 精确一致。
- 完成镜像构建、全服务 Healthcheck、资源测试、重置测试和每个 Flag 的玩家路径 E2E。
- 更新 `catalog/lab-images.json` 及必要课程目录；执行仓库校验。
- 不设计或要求终极综合攻击链，除非后续单独确认。

## 11. 当前明确不做

- 不做 Windows/AD 实验。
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
5. 各项服务的工具考察点是否覆盖基础操作、输出解释、权限判断和下一步决策，并有明确的玩家可观察证据。
6. `kind: flag` 对非传统 Flag 值（例如文件名、特定记录值）的实际校验能力。
7. 服务目标拆成多少道 Challenge 最自然；每道题如何从全新实例独立完成。



## 13. 服务级 Flag 设计草案

以下不是最终实现承诺，而是每个候选服务必须通过的设计门槛。正式纳入的每个对外服务都必须有一枚独立 Flag，并且 Flag 必须通过该服务自身的协议交互取得。Flag 值遵循 TryToPwn 项目惯例使用 `TTP{...}`；平台解析器本身将 `answer` 作为普通字符串处理，并不强制 Flag 正则。若考察文件名，完整 `TTP{...}` 应位于文件名中，玩家通过对应服务枚举并取得该文件名。

| 服务 / 协议 | 玩家应完成的服务操作 | 独立 Flag 的候选承载方式 | 不允许的替代方式 |
|---|---|---|---|
| FTP | 登录/匿名访问、目录枚举、下载或写入权限判断 | FTP 目录中的专用文件内容或含 Flag 的文件名 | 仅凭 220 Banner 就判完成 |
| SSH | 识别认证方式，使用该服务自身的账户/密钥完成认证，再访问授权资源 | 专用账户 Home 中的文件；也可考察受限 SFTP 目录 | 依赖先从 FTP/SMB/邮件拿到凭据 |
| Telnet | 协议交互、识别明文认证和访问边界 | Telnet 独立账户会话可读取的文件或业务内容 | 只检查端口开放 |
| DNS | 查询记录、枚举区域；若目标是 AXFR，则实际完成区域传送 | 专用 TXT 记录或区域文件中通过 DNS 响应取得的 Flag | 只问“能否 AXFR”而没有 Flag |
| SMTP | SMTP 命令交互、收件人/别名枚举或邮件投递行为 | 通过 VRFY/EXPN 等真实 SMTP 行为返回的专用标记，或 SMTP 自身可验证的投递结果 | 让玩家改用 IMAP/POP3 才能取得 SMTP Flag |
| IMAP | 登录、邮箱/文件夹枚举、选择邮箱并 FETCH 邮件 | 独立邮箱中的专用邮件正文或附件 | 复用 POP3 Flag 作为唯一目标 |
| POP3 | 登录、STAT/LIST/RETR 等邮件协议交互 | 独立邮箱中的另一封专用邮件正文或附件 | 只用 IMAP 读取同一封邮件来冒充 POP3 完成 |
| SMB | 枚举共享、判断匿名/认证与读写权限、访问文件 | 专用共享中的文件内容或文件名 | 用 HTTP 镜像共享内容替代 SMB |
| NFS | 枚举 Export、挂载、验证 UID/GID 与权限 | Export 中可通过 NFS 取得的独立文件或文件名 | 仅在容器内部检查挂载目录 |
| rsync | 枚举模块、列出文件、按权限读取/写入 | rsync 模块中的专用文件内容或文件名 | 直接从镜像文件系统读取 |
| TFTP | 通过 TFTP 读取目标配置/文件，理解无认证传输边界 | TFTP 可读取的独立配置文件内容或文件名 | 通过 FTP/HTTP 提供相同文件作为替代 |
| SNMP | 使用 SNMP 查询系统/接口/自定义 OID 信息 | 标准 MIB 对象的专用值或明确注册的教学 OID 值 | 只返回通用 sysDescr、没有目标 Flag |
| LDAP | Root DSE/目录结构枚举，按匿名或指定权限执行 Search | 独立目录条目的专用属性值 | 通过 Web 页面复制 LDAP 数据 |
| MySQL / MariaDB | 连接数据库、枚举 Schema/Table/Column、按权限查询 | 专用数据库记录/字段 | 从容器内部 socket 或文件直接取值 |
| PostgreSQL | 连接数据库、枚举 Database/Schema/Role、按权限查询 | 专用记录/字段 | 通过 MySQL 或文件系统读取 |
| Redis | 连接、识别认证/保护模式、枚举 Key 与数据类型 | 专用 Key/Value | 只检查 PING/PONG |
| WebDAV | PROPFIND、目录枚举、GET/PUT 等真实 WebDAV 操作 | WebDAV 资源中的独立文件内容或文件名 | 普通 HTTP 静态页面直接展示 Flag |
| distccd | 识别远程编译服务及其不安全配置，完成受控的服务端操作 | 服务进程权限范围内可取得的专用文件 | 测试脚本直接执行容器内命令 |
| R-services（选定具体协议） | 对 rlogin/rsh/rexec 中实际纳入的协议进行交互与信任关系验证 | 该协议会话可取得的专用文件 | 只扫描 512/513/514 端口 |
| RMI Registry | 枚举注册对象、查询实际绑定的远程对象 | 注册表对象名或远程对象返回的专用值 | 只开放 1099 端口但没有可交互对象 |
| IRC | 连接服务、枚举频道、读取 MOTD/Topic/服务信息 | 专用频道 Topic、MOTD 或服务原生消息中的 Flag | 只用 Banner 判定完成 |
| VNC | 完成 RFB 认证并查看桌面/会话资源 | 桌面中可通过 VNC 访问的专用文件或会话内容 | 在镜像中放一个无关截图供测试读取 |
| AJP | 使用 AJP 客户端与真实 Tomcat AJP Connector 交互，验证目标配置/版本行为 | 经 AJP 协议取得的受保护资源或文件内容 | 通过普通 HTTP 端口读取同一 Flag |

### Flag 的通用验收要求

- 每个服务的 Flag 唯一，避免两个服务用同一值导致无法确认具体完成了哪项练习。
- 每个 Flag 都有清晰的“服务 → 操作 → 证据 → Flag”映射。
- 每个 Flag 都能从全新实例独立取得；不依赖其他服务的 Flag、账户、会话或状态。
- Flag 可以放在文件内容、文件名、DNS TXT、SNMP OID、SMTP 响应、邮件正文、LDAP 属性、数据库字段、Redis Value、IRC Topic 等服务原生可访问对象中。
- 如果某个服务找不到自然、真实且可独立验证的 Flag 位置，就不要纳入最终服务清单；不能为了满足数量而在 Banner、静态响应或测试接口里硬塞 Flag。
- 若服务的核心教学目标是凭据审计，Flag 应位于认证后可取得的目标资源；若目标是匿名枚举/信息披露，Flag 可位于协议原生枚举结果中。
- Question 可检查版本、配置、协议响应和枚举结果；但 Question 不能代替用户要求的该服务独立 Flag。

## 14. 服务覆盖优先级与资源风险

目标是尽可能覆盖公开课程中的常见服务，而不是承诺所有候选都塞进同一镜像。最终以真实服务、独立 Flag、资源成本和 Worker 可运行性为准。

### A 组：优先制作原型

FTP、SSH、Telnet、DNS、SMTP、IMAP、POP3、SMB/Samba、rsync、TFTP、SNMP、LDAP、MariaDB/MySQL、PostgreSQL、Redis、WebDAV。

这些服务均有成熟 Linux 实现，且能够设计各自独立的协议交互和 Flag 目标。仍需实际验证镜像体积、常驻内存、启动稳定性与健康检查。

### B 组：先做可行性验证，再决定是否纳入

- **NFS**：不使用依赖宿主机内核 NFS Server 模块的 `nfs-kernel-server`，因为当前目标容器没有额外 Capabilities。优先验证真实用户态实现 `NFS-Ganesha`（Debian Bookworm 有 `nfs-ganesha` 与 VFS FSAL 包）；如果固定端口和外部 E2E 可行，则作为正式 NFS 服务纳入。它是完整 NFS 服务端，不是假协议。
- **distccd**：Metasploitable 2 的代表性服务；需要固定真实版本、限制服务运行身份，并确认外部操作只影响靶机容器。
- **R-services**：先确定究竟选 rlogin、rsh 还是 rexec；每个真正开放的协议都必须有自己的 Flag，避免为了开 512/513/514 而无目标地同时运行三个服务。
- **RMI**：需要 JVM 和真实 Registry/Remote Object，资源开销及维护复杂度高于轻量守护进程。
- **VNC**：需要 X Server/虚拟显示和桌面会话，可能明显增加内存；必须证明桌面交互本身值得这份成本。
- **IRC**：轻量但需要设计可交互的频道/Topic/MOTD 目标，不能只有一个 Banner。
- **AJP**：需要真实 Tomcat 及 Connector 配置；若最终只是为了复现 Ghostcat，需要核实版本、默认配置和可观察行为，不应把普通 HTTP 漏洞混入服务专项。

### C 组：当前不纳入

Windows RDP、WinRM、Active Directory/Kerberos、IPMI、Oracle TNS、MSSQL。原因分别是 Windows 专有环境/真实域或硬件依赖、数据库体积/资源成本、分发维护复杂度。若以后条件改变，可以单独研究，不在本 Lab 中用模拟器冒充。

### 不计为独立教学服务的内部支撑进程

例如数据库本地 socket、服务监督进程、NFS 的内部辅助进程等，如果没有单独对外开放并且不作为学员独立交互目标，不另计为服务。任何额外对学员开放的端口/协议，必须有明确的独立学习目标和 Flag；否则关闭该端口，而不是把内部依赖包装成额外服务。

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

## 16. 工具使用能力的考察标准

HTB Footprinting 侧重协议枚举与手工交互；Attacking Common Services 进一步覆盖敏感信息发现、用户枚举、凭据验证、服务配置错误和利用。学习目标不只是记住工具名称，而是理解服务用途、选对客户端、解释返回结果，并据此选择下一步操作。

每项服务至少检查以下适用环节，不适用的环节应说明原因，不为凑数强行添加：

- **识别**：能否从端口、协议特征、Banner 或版本探测识别服务；能否区分相似服务和 TCP/UDP。
- **枚举**：能否使用专用工具获取服务对象、目录、记录、共享、用户、属性、数据库对象或缓存信息。
- **认证**：能否判断匿名、无认证、弱口令、共享密钥、明文认证或信任关系；凭据审计是否有边界且可重复。
- **权限**：能否区分可见、可读、可写、可执行以及不同账户/角色的权限。
- **协议交互**：能否完成必要的登录、查询、选择、读取、传输或命令交互，并理解成功/失败响应。
- **结果分析**：能否从工具输出中提取有用字段，判断下一步应查询什么、尝试什么或停止什么。

工具考察深度分层：

| 层级 | 学员应表现出的能力 | 适合的检查方式 |
|---|---|---|
| 基础识别 | 选择合理的 TCP/UDP 扫描方式，识别服务与版本 | Nmap 输出判断、Question |
| 基础枚举 | 使用服务专用客户端列出对象并理解返回内容 | 实际协议操作、Question |
| 认证访问 | 区分认证材料，完成有限登录并确认身份 | 登录结果、认证响应、Question |
| 权限判断 | 验证匿名/访客/认证账户的读写边界 | 成功与拒绝响应对比 |
| 深入交互 | 使用协议命令完成查询、筛选、下载或远程操作 | 真实业务对象与 Flag |
| 综合判断 | 结合多个枚举结果确定有效路径，避免无效尝试 | 情境化 Question 或独立综合练习 |

Question 应检查可观察、唯一的事实或技术概念，例如服务版本、认证方式、命名上下文、共享权限、数据库角色或协议响应码；Flag 用于证明完成了真实服务目标。不要只用 Flag 代替所有工具能力检查，也不要为了覆盖工具名称堆砌没有实际意义的 Quiz。

同一服务可采用不同客户端完成相同协议操作；考核重点是学员是否理解参数、请求范围和返回结果，而不是背诵唯一命令。

## 17. 参考证据补充

- HTB Footprinting 官方课程将 Enumeration Principles、Infrastructure Enumeration、FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL/MSSQL、Oracle TNS、IPMI，以及 Linux/Windows 远程管理协议列为独立章节，并提供 Easy/Medium/Hard 三档 Footprinting 实践。该结构支持“服务目标可独立拆分”的设计。来源：[HTB Footprinting](https://academy.hackthebox.com/course/preview/footprinting)。
- HTB Attacking Common Services 将常见服务的目标概括为敏感信息发现、用户枚举、凭据验证、远程代码执行和权限提升，并列出 SMB、FTP、邮件、数据库等交互工具。来源：[HTB Attacking Common Services](https://academy.hackthebox.com/course/preview/attacking-common-services)。
- Rapid7 Metasploitable 2 官方设置指南列出 Telnet、SMTP、DNS、HTTP、NetBIOS、SMB、MySQL、distcc、PostgreSQL 等服务，可作为单主机多服务覆盖的历史参考。来源：[Rapid7 Metasploitable 2 Setup Guide](https://www.rapid7.com/globalassets/external/docs/download/Metasploit_Metasploitable_Set_Up_Guide.pdf)。
- NFS 容器可行性不能凭 Dockerfile 推断。常见 NFS Server 容器实现明确要求宿主机内核 NFS 模块，并要求容器具有 `CAP_SYS_ADMIN` 或 privileged；这与本项目不使用特权容器/宿主机权限兜底的约束冲突，必须先核实 Worker 真实策略。参考：[docker-nfs-server requirements](https://github.com/ehough/docker-nfs-server#requirements)。

## 18. 当前阶段完成判定

当前分支仍处于 Phase 0。完成 Phase 0 前至少需要：
- [ ] A 组每项服务都有真实组件、工具、协议操作、Flag 位置和独立 E2E 设计。
- [ ] B 组逐项给出纳入/暂缓结论与证据。
- [ ] 确认 AttackBox 现有工具清单，不凭经验声称工具已安装。
- [ ] 确认 Flag 格式和平台 Quiz 对文件名/协议响应/数据库字段等目标的支持边界。
- [ ] 对所有拟开放端口做清单，保证没有“只开端口、不设 Flag”的服务。
- [ ] 给出资源预算与启动/健康检查方案。
- [ ] 不在完成上述研究前开始一次性堆叠全部服务。


## 19. 已核实的平台运行与判题约束

本节基于当前 `10010100111000/attackbox` 的公开仓库实现核对，不把未查看的运行时配置当作事实。

### 目标容器运行方式

当前 Worker 的 `worker/node/targets/engine.go` 在创建靶机容器时使用单容器 `ContainerCreate`，HostConfig 明确设置目标网络、Memory、NanoCPUs、PidsLimit；未设置 `Privileged`、`CapAdd`、`Binds` 或设备映射。因此：
- 默认一个 Lab 对应一个 Docker 容器，不能假设 Docker Compose 多容器编排可用。
- 不应设计依赖额外 Linux Capabilities、特权容器、宿主机目录或设备映射的服务。
- NFS 内核服务端在常见容器实现中需要 `CAP_SYS_ADMIN` 与宿主机 NFS 内核模块；在当前目标容器配置下应从第一版正式清单中移除，而不是仅标记“稍后优化”。除非平台运行策略以后明确改变，否则不实现 NFS Server。
- UDP 服务可以作为候选，但必须通过真实外部 E2E 验证 UDP 连通性和协议响应，不能只做容器内 localhost 检查。

参考实现：[Worker target Docker engine](https://github.com/10010100111000/attackbox/blob/main/worker/node/targets/engine.go)。

### 资源配额

当前 TargetConfig 默认每个目标为 512 MB 内存、1 CPU、256 PIDs；管理配置允许 64–8192 MB、0.25–8 CPU、32–4096 PIDs。设计应以默认 512 MB 为优先预算，不要默认要求学员/管理员为这台教学靶机配置数 GB 内存。多服务原型必须实测常驻内存、启动峰值、启动时间和并发实例影响。

参考实现：[Target resource configuration](https://github.com/10010100111000/attackbox/blob/main/web/shared/target-config.ts)。

### Flag / Quiz 判题

当前平台解析器：
- `quiz.answer` 必须是非空字符串，最大 2000 字符；没有只允许某种 Flag 正则的检查。
- `kind` 支持 `question` 和 `flag`，主要影响阶段类型/展示；不改变答案的字符串匹配逻辑。
- `match` 支持 `exact`、`trim`、`ignore-case`；默认 `trim`。
- 服务器按规范化后的用户输入与预设答案进行字符串相等比较。
- 一个 Challenge 最多 30 个 Quiz 阶段。

因此，文件名、DNS TXT、SNMP OID、SMTP 响应、邮件正文、LDAP 属性、数据库字段、Redis Value 等都可以作为答案承载位置：只要玩家能通过目标服务取得完整、稳定的值，并把它作为该服务的独立 Flag 答案提交即可。项目仍建议使用 `TTP{...}` 作为统一 Flag 值，避免不同题目格式混乱。不要把单纯文件名（不含 Flag）或随机变化的输出误当成可稳定提交的 Flag。

参考实现：[Challenge parser](https://github.com/10010100111000/attackbox/blob/main/web/server/content/parser-core.ts)、[Quiz answer verification](https://github.com/10010100111000/attackbox/blob/main/web/server/utils/quiz.ts)、[Content authoring guide](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md)。

### Challenge 拆分与分类

- 同一个 Lab 镜像可以绑定多道 Challenge；每道 Challenge 有自己的起点、Quiz 和 Flag。
- 推荐按独立服务目标拆分 Challenge，而不是把 15–20 个服务全部塞进同一个 30 阶段 Challenge。
- 每道服务 Challenge 从全新容器状态独立开始；不要求其他服务 Challenge 已完成，也不读取其他题留下的账户/数据修改。
- 这些题的主要目标是 Linux 网络服务枚举和访问，主分类采用现有 `Linux Fundamentals`；Tag 使用实际服务/协议名称（例如 FTP、SMB、DNS、SMTP、SNMP、LDAP、MySQL、PostgreSQL、Redis），不另造“Network Services”主分类。
- 只有当某项练习的主要目标确实变为 Linux 本地权限提升时，才使用 `Linux Privilege Escalation`。

参考：[AttackBox challenge taxonomy](https://github.com/10010100111000/attackbox/blob/main/docs/challenge-taxonomy.md)。

## 20. 根据平台约束修订后的当前服务范围

### 第一版优先实现候选

FTP、SSH、Telnet、DNS、SMTP、IMAP、POP3、SMB/Samba、rsync、TFTP、SNMP、LDAP、MariaDB/MySQL、PostgreSQL、Redis、WebDAV。

这 16 个候选仍须逐个证明独立 Flag 路径和资源成本；“优先实现”不等于已经完成组件版本锁定或实现验证。

### 有条件保留

- **distccd**：优先于 RMI/VNC 做原型评估，Metasploitable 2 有直接参考；需确认服务端权限、真实协议交互与隔离。
- **R-services**：从 rlogin / rsh / rexec 中最多先选一个最有教学价值的协议原型；不同时打开一组没有独立目标的端口。
- **IRC**：如果可以用轻量真实 IRC daemon，并设计可独立通过 IRC 客户端读取的 Flag，保留为扩展项。
- **RMI**：只有在 JVM 内存开销满足默认目标预算、且 Registry/Object 有真实交互目标时才纳入。
- **VNC**：只有桌面访问本身具有教学意义，且 Xvfb/窗口管理器/VNC 的资源实测可接受时才纳入。
- **AJP**：需要真实 Tomcat Connector，且要有独立 AJP 协议 Flag；不能依赖普通 HTTP 访问替代。
- **NFS（内核服务端）**：当前目标容器权限不支持常见内核 NFS Server 运行方式，第一版不使用 `nfs-kernel-server`。但新增研究 `NFS-Ganesha` 用户态服务端候选；它是真实 NFS 协议实现，不要求把内核 NFS Server 塞进容器。需要验证 VFS FSAL、固定端口、NFSv3/v4 访问、资源开销和外部客户端 E2E，验证通过后可纳入。

### 继续排除

Windows RDP、WinRM、AD/Kerberos、IPMI、Oracle TNS、MSSQL。它们不属于当前 Linux 单容器的优先实现范围；其中 Oracle/MSSQL 即使存在 Linux 部署方式，也需要独立评估资源与维护成本。



## 21. 补充服务候选：数据库与 AAA

为了覆盖 HTB Starting Point / Attacking Common Services 中常见的数据库和基础设施练习，再补充以下候选，不把范围限制在传统 Footprinting 目录：

| 服务 | Linux 实现候选 | 主要练习方向 | 独立 Flag 目标 | 初步判断 |
|---|---|---|---|---|
| MongoDB | MongoDB Community Server | 未授权/认证连接、Database/Collection 枚举、文档查询 | 独立 Collection 中的专用文档字段 | 教学价值高；内存成本需测，列入 B 组 |
| Memcached | memcached | 协议识别、统计信息、Key/Value 读取、访问控制 | 专用 Key 的 Value | 轻量，列入 A 组原型评估 |
| RADIUS | FreeRADIUS | Access-Request/Accept/Reject、用户认证、属性解析、共享密钥配置 | 独立认证响应中的 Reply-Message 属性 | 已纳入第一版并通过协议 E2E；AttackBox 侧使用 radclient |

对应 AttackBox 工具候选：
- MongoDB：`mongosh`。
- Memcached：`nc` / `telnet` 等原生文本协议客户端；必要时使用专用客户端。
- RADIUS：`radclient`。

这些服务同样遵守：服务端只运行真实服务，不放客户端工具或字典；每个服务单独有 Flag，不依赖其他服务的账户或结果。

### 修订后的候选范围

- **A 组原型池**：FTP、SSH、Telnet、DNS、SMTP、IMAP、POP3、SMB/Samba、rsync、TFTP、SNMP、LDAP、MariaDB/MySQL、PostgreSQL、Redis、Memcached、WebDAV、RSH、Finger、RADIUS。
- **B 组验证池**：MongoDB、distccd、rlogin / rexec、IRC、RMI、VNC、AJP。
- **当前排除**：NFS Server（运行权限不满足）、Windows RDP、WinRM、AD/Kerberos、IPMI、Oracle TNS、MSSQL。

上述 A 组仍是原型优先级，不表示 20 个服务可以在默认 512 MB 下无条件同时运行。若资源测试不达标，应先优化服务配置或将高开销组件移入 B 组；不能牺牲每个服务独立 Flag 和真实协议行为来降低成本。


## 22. 字典来源锁定（研究基线）

已核对 SecLists 仓库当前参考提交：`3075205c4515516f99ce22eddb2271a2ff4dd609`。

- 用户名源：[Usernames/top-usernames-shortlist.txt](https://github.com/danielmiessler/SecLists/blob/3075205c4515516f99ce22eddb2271a2ff4dd609/Usernames/top-usernames-shortlist.txt)。
- 该文件在此提交中共 18 个用户名，不是 30–50 个；实现时从这 18 个常见名称中按服务角色选择少量账户，不随机造名，不为凑数量创建账户。
- 密码源：[Passwords/Leaked-Databases/rockyou-10.txt](https://github.com/danielmiessler/SecLists/blob/3075205c4515516f99ce22eddb2271a2ff4dd609/Passwords/Leaked-Databases/rockyou-10.txt)，该文件以 RockYou 高频前缀为基础。若需要在线凭据审计，AttackBox 侧只使用开头很小的子集（初始建议最多 20 个候选），并限制速率/尝试次数。
- 不把上述用户名文件、RockYou 原始文件或任何截取字典复制进靶机镜像，也不在容器启动时下载。用户名只用于设计/初始化确定性账户；密码只分配给明确需要凭据考察的服务账户。
- 不对每个服务统一使用同一密码；各服务目标独立，不能依赖其他服务泄露的凭据。
- 如果 AttackBox 侧没有可用的 RockYou 字典或常用工具，先核实其工具/字典环境并提出单独的 AttackBox 资源需求；不能把字典塞进目标容器来绕过。


## 23. 端口规划草案

端口仅作为后续实现和 E2E 的规划基线，最终按真实组件默认端口和必要性确认。不要为了展示覆盖面额外打开没有独立 Flag 的端口。

| 服务 | 默认候选端口 | 传输 | 独立 Flag |
|---|---:|---|---|
| FTP | 21 | TCP | 必须 |
| SSH / SFTP | 22 | TCP | 必须 |
| Telnet | 23 | TCP | 必须 |
| SMTP | 25 | TCP | 必须 |
| DNS | 53 | TCP + UDP | 必须 |
| HTTP / WebDAV | 80 | TCP | 必须 |
| POP3 | 110 | TCP | 必须 |
| IMAP | 143 | TCP | 必须 |
| SMB | 139、445 | TCP | 必须 |
| TFTP | 69 | UDP | 必须 |
| SNMP | 161 | UDP | 必须 |
| LDAP | 389 | TCP | 必须 |
| rsync | 873 | TCP | 必须 |
| MariaDB / MySQL | 3306 | TCP | 必须 |
| distccd | 3632 | TCP | 必须（若纳入） |
| PostgreSQL | 5432 | TCP | 必须 |
| IRC | 6667 | TCP | 必须（若纳入） |
| AJP | 8009 | TCP | 必须（若纳入） |
| Redis | 6379 | TCP | 必须 |
| RMI Registry | 1099 | TCP | 必须（若纳入） |
| Memcached | 11211 | TCP | 必须 |
| MongoDB | 27017 | TCP | 必须（若纳入） |
| RADIUS Authentication / Accounting | 1812、1813 | UDP | 必须（若纳入） |
| VNC | 5900 | TCP | 必须（若纳入） |
| rlogin / rsh / rexec | 513 / 514 / 512 | TCP | 每个实际开放的协议分别必须 |

说明：
- DNS 的 TCP/UDP 是同一 DNS 服务的两种传输，不重复设置两枚 Flag；E2E 应分别确认必要的 UDP 查询与 TCP AXFR 行为。
- SMB 的 139/445 是同一 SMB 教学目标的不同承载端口，不重复设置 Flag；必须确认实际提供的 SMB 方言与匿名/认证行为。
- RADIUS 的 1812/1813 分别是认证和计费协议端口。如果只实现认证练习，就不要开放 1813；如果两者都开放，则两者都必须有独立 Flag。
- R-services 不应默认三个端口全开；每个协议都要有独立目标，未设计 Flag 的端口必须关闭。
- 端口清单应与 Dockerfile EXPOSE、真实监听 socket、Healthcheck、E2E 扫描结果保持一致。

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

- Challenge 的正文描述真实任务，不必在正文中列出完整命令或把工具步骤写成教程。
- 通过 Question 检查关键工具操作的观察结果、协议知识、权限边界和判断依据；通过 Flag 检查真实目标是否完成。
- 每项服务至少有一个核心协议操作，不能只要求扫描端口或读取 Banner；基础服务应覆盖其常见枚举与访问方式。
- 对有认证环节的服务，区分用户名/密码、共享密钥、主机信任、协议认证机制和服务端授权，不把它们混为一谈。
- 对只读或匿名服务，也要检查玩家是否理解查询范围、对象枚举、文件/记录读取以及写入权限是否被拒绝。
- 不适合某项服务的工具或技术不必强行加入。例如，没有 Hash 暴露路径的服务不要求 John/Hashcat；没有真实 TLS 配置的服务不要求 TLS 枚举。
- 同一工具可以在多道题中复用，但每次必须对应不同的服务行为或判断目标，不能只重复相同的“扫描端口—提交 Flag”流程。

## 26. NFS 用户态服务端重新评估

先前将 NFS 整体排除过于绝对。当前容器不具备运行内核 NFS Server 所需的额外权限，但 NFS 协议并不只有内核服务端一种实现；不过不能因此假设所有用户态 FSAL 都能在当前容器权限下运行。

Debian Bookworm 提供 **NFS-Ganesha**，官方包说明其为运行在用户空间的 NFS Server，并提供 VFS 等后端模块。VFS FSAL 虽然是用户态服务端，但仍依赖 `name_to_handle_at` / `open_by_handle_at`，需要 root 和 `CAP_DAC_READ_SEARCH`；当前 Worker 不授予该能力，因此不能用 VFS FSAL 导出普通目录。

- 组件候选：`nfs-ganesha` + `nfs-ganesha-vfs`。
- VFS FSAL 当前不满足权限约束，不能纳入当前容器。
- Debian Bookworm 确实提供 `nfs-ganesha-mem` 包，但上游维护者明确指出 FSAL_MEM 并非完整 FSAL，数据存储能力和部分文件操作并不完整；不能把它当成可导出普通目录的 NFS 文件系统。
- 因此当前不把 FSAL_MEM 纳入正式靶机：它无法可靠承担普通文件目录、权限和持久性教学；不为了端口数量牺牲教学真实性。
- 不使用需要额外 Capabilities、宿主机 NFS 模块或 privileged 的内核 NFS Server。

来源：[Debian Bookworm - NFS-Ganesha](https://packages.debian.org/bookworm/net/nfs-ganesha)、[Debian Bookworm - nfs-ganesha-mem](https://packages.debian.org/bookworm/libs/nfs-ganesha-mem)、[上游关于 FSAL_MEM 并非完整 FSAL 的说明](https://github.com/nfs-ganesha/nfs-ganesha/issues/281)。


## 27. 当前已实现服务基线（2026-12-22）

第一轮服务端实现已扩展为 21 个独立服务目标。每项均有单独 Challenge、独立 Flag Manifest 项和外部协议 E2E 检查；没有把服务利用路径串成强制依赖。

| 服务 | 对外协议 | 独立 Flag 承载方式 | 独立 E2E 结果 |
|---|---|---|---|
| FTP | FTP/TCP | 匿名公共归档 + NTLM 破解后认证读取私有归档 | 多阶段 E2E 通过 |
| SSH | SSH/TCP | Banner、主机密钥指纹、认证方式、认证失败、密码登录与只读 Home 文件 | 多阶段 E2E 已通过（CI #51287223453） |
| DNS | DNS/TCP+UDP | AXFR 区域中的 TXT 记录 | 通过 |
| SMB | SMB/TCP | Guest 公共共享 + NTLM 离线破解后认证读取受限财务共享 | 多阶段 E2E 通过（CI #51107652020） |
| rsync | rsync/TCP | public releases 模块、SHA-256 凭据审计、finance 认证归档双 Flag | 多阶段 E2E 通过（CI #51270622171） |
| TFTP | TFTP/UDP | octet RRQ 配置字段、missing-file ERROR 1、WRQ 拒绝 | 多阶段 E2E 通过（CI #51273468283） |
| SNMP | SNMP/UDP | 标准 system 组 + NET-SNMP extend 双 Flag、只读 SET 边界 | 多阶段 E2E 通过（CI #51113199908） |
| Redis | RESP/TCP | ACL 双用户、SHA-256 离线审计与双命名空间 Flag | 多阶段 E2E 通过（CI #51267473647） |
| Memcached | Memcached/TCP | version/stats/items 与两个已知 Key 的双 Flag | 多阶段 E2E 通过（CI #51267473647） |
| WebDAV | HTTP/WebDAV | 公开维护文档 + 认证归档文件内容 | 多阶段 E2E 已通过（CI #51284488411） |
| SMTP | SMTP/TCP | RCPT TO 触发的自定义收件人策略响应 | 多阶段 E2E 通过（CI #51129593066） |
| IMAP | IMAP/TCP | guest INBOX + Archive 文件夹中的两枚独立邮件 Flag | 多阶段 E2E 通过（CI #51129593066） |
| POP3 | POP3/TCP | admin 邮箱两封独立邮件中的双 Flag | 多阶段 E2E 通过（CI #51129593066） |
| LDAP | LDAP/TCP | Root DSE、Search Scope、匿名 SSHA 暴露、认证读取受保护 description | 多阶段 E2E 通过（CI #51110071949） |
| MariaDB | MySQL protocol/TCP | 应用配置表、MySQL native hash、独立财务库双 Flag | 多阶段 E2E 通过（CI #51121296178） |
| PostgreSQL | PostgreSQL protocol/TCP | MD5 凭据审计、finance Schema 双角色授权与双 Flag | 多阶段 E2E 通过（CI #51123777069） |
| Telnet | Telnet/TCP | IAC 协商、Hydra 凭据审计、明文认证抓包、失败响应、只读维护文件 | 多阶段实现中，E2E 待验收 |
| RSH | RSH/TCP | support 账户 Home 文件内容 | 通过 |
| Finger | Finger/TCP | operator 用户资料响应 | 通过 |
| RADIUS | RADIUS/UDP | shared secret 与用户口令区分、Access-Accept/Reject、Reply-Message、Filter-Id、Session-Timeout | 多阶段实现中，E2E 待验收 |
| IRC | IRC/TCP | MOTD 公告内容 | 通过 |

基础服务版本的最新完整协议 E2E：21 项全部通过，运行对应提交为 `5638a97255e77de2edfe851a3d05a70ffaffeae4`。FTP 已扩展为双 Flag 多阶段路径，当前正在重新验收，不能沿用旧 E2E 结果作为扩展路径通过证据。前一轮默认资源限制（512 MB / 1 CPU / 256 PIDs）测得约 293 MiB 内存、0.16% CPU、130 PIDs。

### 当前独立 Challenge

- `footprinting-ftp`
- `footprinting-ssh`
- `footprinting-dns`
- `footprinting-smb`
- `footprinting-rsync`
- `footprinting-tftp`
- `footprinting-snmp`
- `footprinting-redis`
- `footprinting-memcached`
- `footprinting-webdav`
- `footprinting-smtp`
- `footprinting-imap`
- `footprinting-pop3`
- `footprinting-ldap`
- `footprinting-mysql`
- `footprinting-postgres`
- `footprinting-telnet`
- `footprinting-rsh`
- `footprinting-finger`
- `footprinting-radius`
- `footprinting-irc`

每道 Challenge 都使用 `lab: footprinting` 关联同一镜像，但各自从新实例独立开始，答案只对应本服务目标。当前没有 User/Root 强制阶段，也没有终极综合链。


## 28. RSH 扩展服务（已完成协议验收）

在 B 组 R-services 候选中，先选择 **RSH**，不同时开放 rlogin / rexec：

- 使用 Debian Bookworm 的真实 `rsh-redone-server`，由现有 inetd 监听 TCP 514。
- 独立账户 `support` 的 `~/.rhosts` 使用宽松信任规则，目标是验证来源主机/远端用户名信任配置带来的无口令远程命令执行。
- Flag 位于该账户 Home 中的独立维护记录；不依赖 Telnet、SSH 或邮件服务账户。
- 新增 Challenge：`footprinting-rsh`；E2E 攻击端使用独立的 `rsh-redone-client`。

**状态：已完成独立协议 E2E，并计入上面的 21 项已验证基线。** 测试确认客户端通过 TCP 514 建立 RSH 会话，在目标端以 `support` 身份执行命令并读取独立 Flag；保留了 RSH 对保留源端口及 `.rhosts` 文件所有权/权限的实际检查。


## 29. Finger 用户信息服务（已完成协议验收）

- `/etc/efingerd/list` 提供公开用户目录，列出 `operator`、`guest`、`support`；查询 `operator` 时由 `luser` 返回该账户的公开资料和独立 Flag。
- AttackBox / E2E 攻击端使用标准 `finger` 客户端完成列表枚举与单用户查询。
- 新增 Challenge：`footprinting-finger`；Flag 位于 Finger 用户资料响应中，不依赖 RSH、SSH 或邮件账户。

**状态：已通过独立协议 E2E。** 测试先查询远端用户目录，再查询 `operator` 的详细资料并取得完整 Flag。

来源：[Debian Bookworm efingerd package](https://packages.debian.org/bookworm/efingerd)、[efingerd manual](https://manpages.debian.org/bullseye/efingerd/efingerd.8.en.html)。


## 30. RADIUS 认证服务（已完成协议验收）

- 使用 Debian Bookworm 的真实 FreeRADIUS 3.2 服务端，独立监听 UDP 1812（Authentication）；没有开放 UDP 1813 Accounting，因此不存在未配置 Flag 的第二个 RADIUS 入口。
- 认证数据使用 FreeRADIUS 本地 files 模块：独立 RADIUS 用户 `guest` 使用常见弱口令，客户端共享密钥采用公开默认值 `testing123`。
- 正确认证后，服务器返回真实的 `Access-Accept`，并在 `Reply-Message` 属性中携带独立 Flag。
- AttackBox / E2E 攻击端使用 `radclient` 构造 Access-Request、提交用户凭据并解析响应属性。
- 新增 Challenge：`footprinting-radius`；不依赖 Linux 系统账户、LDAP、邮件服务或其他服务的认证结果。

**状态：已通过独立协议 E2E。** 测试确认 RADIUS 客户端使用共享密钥发送认证请求，服务端返回 Access-Accept，并从 Reply-Message 读取完整 Flag。

来源：[Debian Bookworm FreeRADIUS](https://packages.debian.org/bookworm/freeradius)、[Debian Bookworm FreeRADIUS client utilities](https://packages.debian.org/bookworm/freeradius-utils)、[radclient manual](https://www.freeradius.org/radiusd/man/radclient.html)。


## 31. IRC 服务（已完成协议验收）

- 使用 Debian Bookworm 的真实 ngIRCd 服务端，监听 TCP 6667。
- MOTD 文件包含独立 Flag；客户端需要完成 `NICK` / `USER` 注册，再查询 `MOTD`。
- AttackBox / E2E 攻击端使用 IRC 客户端或原始 TCP 客户端。
- 新增 Challenge：`footprinting-irc`；Flag 独立于其他服务。
- 目标镜像已加入 Supervisor 管理和 Healthcheck 计数；Dockerfile 已执行 ngIRCd 配置检查。

**状态：已通过独立协议 E2E。** 已确认 ngIRCd 在默认 512 MB / 1 CPU / 256 PIDs 限制下正常启动，客户端可完成注册并读取 MOTD 中的独立 Flag。

## 32. 现有服务的基础考点覆盖审查（2026-12-22）

当前 21 道 Challenge 均有独立 Flag，但题面基本只有一个 Flag Quiz，没有把工具操作、输出解释和权限判断拆成可验证的 Question。因此，**服务可用性与 Flag 路径已经验证，不等于学员的基础工具能力已经考察全面**。

### 通用基础能力

所有服务题都应允许学员从平台提供的目标入口自行侦察，不直接给出待发现的服务端口。通用基础能力包括：

- Nmap TCP 发现与服务/版本识别；对 DNS、TFTP、SNMP、RADIUS 等 UDP 服务，理解 UDP 扫描结果的局限并选择协议客户端复核。
- 区分端口开放、服务识别、协议交互成功和目标资源可访问这几个不同结论。
- 能够根据服务选择专用客户端；必要时使用 Netcat、curl 等工具进行手工协议交互。
- 理解匿名访问、认证成功、授权可读、授权可写不是同一件事；在适用的服务上验证访问被拒绝的边界。
- 能够解释关键输出，而不是只复制 Flag。Question 应覆盖版本、协议响应、对象名称、权限或认证结果等可观察事实。

Nmap 不必在 21 道题中重复考完全相同的命令细节；可复用基础扫描能力，但每题仍应检查该服务自己的识别结果和协议特征。

### 各服务当前覆盖与建议补充

| 服务 | 当前实际考点 | 基础覆盖评价 | 建议补充的考点 |
|---|---|---|---|
| FTP | Nmap 版本识别、匿名目录枚举、下载 NTLM 备份、Hashcat 离线破解、认证读取私有归档 | 多阶段实现中，E2E 待完成 | PWD/CWD、LIST/RETR、匿名与认证访问差异、Hash 类型与工具模式、只读权限边界 |
| SSH | Banner/版本、Ed25519/RSA 主机密钥与 SHA256 指纹、publickey/password 认证方式、错误口令拒绝、密码登录、只读 Home 文件 | 多阶段 E2E 已通过（CI #51287223453） | 识别协议版本与主机密钥；区分服务器公布的认证方式与当前账户可用凭据；验证错误口令拒绝、有限密码审计及登录后文件/目录权限 |
| DNS | UDP/TCP A 查询、NS/SOA/MX/CNAME、递归 REFUSED、AXFR 双 TXT Flag | 多阶段 E2E 已通过 | 记录类型与字段解释、UDP/TCP 差异、权威/递归边界、AXFR 风险与区域内容分析 |
| SMB | 服务器描述、共享枚举、Guest 公共共享、NTLM 备份下载、Hashcat 破解、认证访问受限共享 | 多阶段实现中，E2E 待验收 | Guest 与认证身份区别、共享级授权、NTLM 模式、文件下载、只读写入边界；使用 smbclient/smbmap 交叉确认 |
| rsync | public/finance 模块枚举、发布文件下载、SHA-256 mode 1400、finance_ro 认证、只读写入边界 | 多阶段 E2E 已通过 | 模块列表与注释、部署材料分析、离线口令恢复、认证模块访问、文件下载和只读验证；区分 rsync daemon 与 rsync over SSH |
| TFTP | octet RRQ、配置字段、missing-file ERROR 1、对现有文件 WRQ 的权限拒绝 | 多阶段 E2E 已通过 | 通过已知 network.cfg 文件名独立起步；验证 UDP 读取、TFTP ERROR 响应与只读文件权限；不要求不存在的目录列表 |
| SNMP | public community、sysLocation OID | 过窄 | snmpwalk 与 snmpget、sysDescr/sysName/sysContact、接口表、OID 树、community 与 SNMP 版本的关系 |
| Redis | default 用户认证边界、audit/archive ACL、SCAN、TYPE、INFO、SHA-256 mode 1400、只读命名空间权限 | 多阶段 E2E 已通过 | PING/NOAUTH、INFO、SCAN、TYPE、GET、ACL 用户与 Key pattern、凭据恢复、NOPERM 与只读访问 |
| Memcached | version、stats、stats items、VALUE/END 响应、两个已知 Key 的读取 | 多阶段 E2E 已通过 | 版本、curr_items、Slab item 统计、文本协议边界；不要求不存在的通用全键枚举 |
| WebDAV | OPTIONS/Allow、DAV 类级别、PROPFIND Depth 0/1、href 编码、GET、Basic 认证、PUT 权限边界 | 多阶段 E2E 已通过（CI #51284488411） | 通过公开客户端资料发现受限集合的认证信息；区分 401 身份认证失败与 405 方法策略拒绝；不允许普通 HTTP 目录索引泄露资源 |
| SMTP | EHLO、VRFY、RCPT TO、未授权 Relay 拒绝、收件人策略自定义响应 | 多阶段 E2E 已通过 | SMTP Flag 从 audit@northstar.ttp 的 RCPT TO 拒绝响应取得；Banner 不承载 Flag；同时验证 VRFY 与外部 Relay 边界 |
| IMAP | guest 登录、INBOX/Archive 枚举、邮件头与正文读取 | 多阶段 E2E 已通过 | CAPABILITY、LIST、SELECT、FETCH、文件夹与消息检索；INBOX 和 Archive 各自提供独立 Flag |
| POP3 | admin 登录、STAT/LIST/UIDL、两封邮件 RETR | 多阶段 E2E 已通过 | 邮件数量、消息大小、唯一标识、消息检索；两封独立邮件分别提供 Flag |
| LDAP | Root DSE、Base/One/Subtree Search、过滤器、objectClass、匿名读取 SSHA、Hashcat mode 111、认证读取受保护属性 | 多阶段实现已通过 E2E | Root DSE、namingContexts、Search Scope、属性选择、SSHA 格式、匿名/认证 ACL 差异 |
| MariaDB | VERSION、SHOW DATABASES/TABLES、DESCRIBE、information_schema、MySQL native hash mode 300、双账户权限边界 | 多阶段 E2E 已通过 | Schema/Table/Column 枚举、配置凭据分析、离线破解、独立数据库授权和只读验证 |
| PostgreSQL | Database/Schema/Table/Role 枚举、pg_roles/pg_authid 边界、MD5 mode 12、finance Schema 只读角色 | 多阶段 E2E 已通过 | `\\l`、`\\dn`、`\\dt`、`\\du`、`information_schema`、`pg_catalog`、角色与对象权限；理解数据库/Schema/Table 层级 |
| Telnet | Nmap 服务识别、IAC 协商、Hydra 有限口令审计、Login incorrect、tcpdump 明文凭据捕获、只读文件读取 | 多阶段实现中，E2E 待验收 | 比较 Telnet 与 SSH 的会话保护差异；确认认证失败、真实明文口令载荷和登录后的文件/目录权限 |
| RSH | 基于 .rhosts 信任执行远程命令 | 有特色但缺解释 | 远端/本地用户名映射、来源主机信任、保留源端口、.rhosts 权限与信任范围；区分 RSH 与 SSH，不把 rlogin/rexec 当作已实现功能 |
| Finger | 用户列表与单用户资料查询 | 基础路径有了 | 短格式/详细查询、用户存在与不存在的响应差异、公开资料泄露边界；理解 Finger 查询格式 |
| RADIUS | PAP Access-Request、Access-Accept/Reject、shared secret 与用户凭据区分、Reply-Message、Service-Type、Filter-Id、Session-Timeout | 多阶段实现中，E2E 待验收 | 正确/错误用户凭据、未知账户、错误客户端共享密钥的响应边界；解析响应属性并理解 UDP 认证流程 |
| IRC | NICK/USER 注册、读取 MOTD | 仅为入门 | PING/PONG、LIST、JOIN、WHO/WHOIS、TOPIC；建议加入一个真实公开频道和 Topic，再决定是否将频道枚举纳入 Flag 路径 |

### 优先补充顺序

1. **先补齐基础枚举与权限判断**：FTP、SMB、DNS、LDAP、SNMP、rsync、TFTP、Redis、Memcached、WebDAV。
2. **补齐协议命令与认证流程**：SMTP、IMAP、POP3、SSH、Telnet、RADIUS、RSH、Finger、IRC。
3. **补齐数据库对象与权限模型**：MariaDB、PostgreSQL。
4. **增加跨服务的通用侦察能力**：Nmap TCP/UDP、版本识别、Netcat 手工交互、输出判断；避免把同一份扫描题复制 21 次。

### 需要优先修正的设计问题

- SMTP 当前只把 Banner 作为 Flag 来源，教学深度不足，也不符合本设计文档要求的“通过 SMTP 命令或实际投递行为取得目标”；应优先改造。
- TFTP 不支持目录列表；题面和 Quiz 不能暗示它具有 FTP/SMB 那样的目录枚举能力。
- Memcached 不应要求通用全键枚举；重点放在协议识别、Stats 与已知/发现的 Key 读取。
- RADIUS 必须明确区分共享密钥与用户凭据，增加 Access-Reject 的负向验证。
- 当前各题只有 Flag Quiz，尚未显式验证工具输出理解。建议每题增加少量高价值 Question，而不是堆砌题数；每个 Question 必须能从玩家实际协议交互中观察到答案。
- FTP 已加入真实 NTLM 备份与离线破解路径；后续服务只有在真实业务材料中自然出现 Hash 时，才增加 John/Hashcat 考察。Hydra 也应只用于适合的认证服务，不把所有服务都改成爆破题。

以上是基于当前 Challenge 题面、服务配置、Flag Manifest 和已通过的协议 E2E 做出的覆盖审查；建议补充项尚未代表已经实现或验收。

## 33. 多阶段 Quiz 与多 Flag 扩展方案

本 Lab 不把“一项服务等于一个 Flag”当成上限。Challenge 应围绕一项服务的真实操作过程设计多个可观察里程碑：

- 每道 Challenge 可包含约 4–8 个高价值 Question，以及 1–3 个独立 Flag；平台阶段上限仍以 30 个 Quiz 为准。
- Question 检查服务识别、协议操作、工具输出、认证机制、权限判断和结果解释；Flag 证明完成了真实资源访问或操作。
- 多个 Flag 必须代表不同的业务对象、权限边界或协议操作，不能把同一个值复制到多个文件/字段凑数。
- 不要求每道题都必须有多个 Flag。若协议天然只支持一个有意义的目标（例如 TFTP 无目录列表、Memcached 无可靠通用键枚举），保留一个 Flag，增加有价值的 Question 即可。
- 通用 Nmap 发现可以在多题中复用，但不要 21 道题都重复考相同扫描命令；每道题还要考察该服务特有的协议行为。

### 21 项服务的扩展目标

| 服务 | 目标 Flag 数 | 建议增加的 Question / 操作 |
|---|---:|---|
| FTP | 2 | 服务版本、匿名登录、目录与文件下载、NTLM 格式识别、Hashcat 模式 1000 / John Jumbo NT 格式、离线破解、认证登录与只读边界 |
| SSH | 1 | Banner/版本、主机密钥指纹、认证方式、公钥与密码认证差异、认证失败响应、登录后文件权限 |
| DNS | 2 | A/NS/SOA/TXT 查询、权威应答、递归行为、TCP/UDP 差异、AXFR 允许或拒绝、区域记录分析 |
| SMB | 2 | 服务器描述、共享枚举、Guest 与匿名区别、文件下载、认证共享、读写权限边界 |
| rsync | 2 | 模块枚举、模块描述、文件列表与下载、daemon 模式与 SSH 模式区别、只读/写入权限 |
| TFTP | 1 | UDP 识别、RRQ、传输模式、文件名发现、WRQ 写入边界；明确没有标准目录列表 |
| SNMP | 2 | Community、版本、OID 树、walk/get、sysDescr/sysName/sysLocation、接口表和管理信息 |
| Redis | 2 | NOAUTH、INFO、SCAN、TYPE、SHA-256 mode 1400、ACL key pattern、NOPERM、只读 GET 与双 Flag |
| Memcached | 2 | version、stats、stats items、curr_items、VALUE/END、两个已知 Key 的读取；不要求不存在的通用全键枚举 |
| WebDAV | 2 | OPTIONS/Allow、DAV 响应头、PROPFIND Depth、href 编码、GET 下载、PUT 写入边界 |
| SMTP | 1 | 220/ESMTP、EHLO PIPELINING、VRFY 252/550、audit@northstar.ttp 自定义 RCPT TO 响应、未授权 Relay 拒绝 |
| IMAP | 2 | CAPABILITY、LIST、SELECT、SEARCH、FETCH、UID、文件夹与消息检索 |
| POP3 | 2 | CAPA、STAT、LIST、UIDL、RETR、TOP，以及与 IMAP 的操作差异 |
| LDAP | 2 | Root DSE、namingContexts、Base/One/Subtree、过滤器、属性选择、objectClass、匿名访问边界 |
| MariaDB | 2 | 版本、Schema/Table/Column、SHOW、DESCRIBE、information_schema、账户与表权限 |
| PostgreSQL | 2 | 数据库/Schema/Table/Role 层级、\\l/\\dn/\\dt/\\du、information_schema、pg_catalog、对象权限 |
| Telnet | 1 | Banner、明文认证、交互式会话、认证失败、抓包识别明文与 SSH 对照 |
| RSH | 1 | 本地/远端用户名、来源主机信任、保留源端口、.rhosts 权限与远程命令身份 |
| Finger | 1 | 用户列表、单用户查询、短格式/详细资料、存在与不存在的响应差异 |
| RADIUS | 2 | Access-Request、Access-Accept/Reject、共享密钥与用户密码区别、Reply-Message 和其他属性 |
| IRC | 2 | NICK/USER、注册数值响应、PING/PONG、LIST/JOIN、WHO/WHOIS、TOPIC 与 MOTD |

### FTP 多阶段练习（第一项落地）

FTP 不再停留在匿名目录里找到一个文件名。该扩展已通过完整 E2E：匿名归档、NTLM 下载、Hashcat 模式 1000 破解、认证访问私有归档及只读权限均已验证。

1. 使用 Nmap 识别 FTP 服务及版本。
2. 验证匿名登录，枚举公共目录并取得第一枚 Flag。
3. 下载遗留账户 Hash 文件，识别其哈希类型。
4. 使用 Hashcat 的 NTLM 模式 1000，或具备 NTLM 格式支持的 John Jumbo 做离线密码审计；根据哈希类型选择正确格式或模式。Debian Bookworm 默认 `john` 包不包含 Jumbo 的 NTLM 格式支持。
5. 使用恢复出的账户凭据登录 FTP，验证匿名访问与认证访问的资源差异。
6. 读取受限归档中的第二枚 Flag，并确认该账户只有读取权限。

FTP 新增 Question 应分别检查服务版本、匿名登录方式、Hash 类型、Hashcat 模式、恢复出的账户凭据；两个 Flag 分别对应公共归档与认证后的私有归档。E2E 必须从全新实例出发，完成服务识别、匿名下载、离线破解、认证登录和两枚 Flag 的外部读取。

### SMB 多阶段练习（第二项落地，已通过 E2E）

SMB 已实现公共与受限两个独立共享：Guest 可读取 public 中的 NTLM 备份，Hashcat 模式 1000 恢复 filesvc 凭据后可读取 finance 中的第二枚 Flag；两个共享均拒绝写入。CI #51107652020 已从全新容器验证共享枚举、匿名下载、离线破解、Guest 拒绝、认证读取和只读权限边界。

SMB Challenge 包含 6 个 Question 和 2 枚独立 Flag，覆盖服务器识别、哈希类型、Hashcat 模式、恢复口令、账户识别、访客访问边界和真实归档读取。

### LDAP 多阶段练习（第三项落地，已通过 E2E）

LDAP 当前扩展为目录枚举、匿名凭据审计与认证访问三段：

1. 从 Root DSE 获取 namingContexts 与 supportedLDAPVersion。
2. 使用 Base、One、Subtree Search Scope 检查目录层级、People OU 和 inetOrgPerson 条目。
3. 匿名读取 archive 条目的 SSHA userPassword，识别格式并使用 Hashcat mode 111 离线恢复口令。
4. 验证匿名身份不能读取 archive 的受保护 description；使用恢复出的 Bind DN 认证后读取第二枚 Flag。
5. 保留 Guest 条目中原有的公开 description Flag，作为匿名目录查询的独立目标。

LDAP 通过 ACL 单独控制 userPassword 与 archive description：userPassword 被错误地开放匿名读取，description 则仅授权 archive 身份读取。SSHA 值由 slappasswd 在初始化时生成，不将静态哈希或明文口令硬编码进 LDIF。Hashcat mode 111 对应 LDAP SSHA-1 Base64 格式（参见 [Hashcat 示例哈希列表](https://hashcat.net/wiki/doku.php?id=example_hashes)）。

LDAP Challenge 包含 9 个 Question 和 2 枚独立 Flag，覆盖 Root DSE、namingContexts、Base/One/Subtree Search Scope、objectClass、SSHA、Hashcat 模式、恢复口令、Bind DN 和匿名/认证 ACL 差异。CI #51110071949 已从全新容器验证完整路径。

### DNS 多阶段练习（第四项落地，已通过 E2E）

DNS 从单一 AXFR Flag 扩展为完整的权威记录审计：

1. 通过 UDP 与 TCP 查询 A 记录，确认两种传输方式都能取得结果。
2. 枚举 NS 与 SOA，识别权威名称服务器和区域管理联系人。
3. 检查 MX 与 CNAME，理解邮件路由优先级和别名目标。
4. 对外部域名发起递归查询，确认服务端明确返回 REFUSED。
5. 使用 TCP AXFR 获取完整区域数据，读取两个独立 TXT Flag。

区域内新增 mail MX、portal CNAME 与 _migration TXT 记录；递归保持关闭，AXFR 仍开放作为本题的核心错误配置。两个 Flag 分别代表原有迁移记录与新增的迁移审计记录。

DNS Challenge 包含 6 个 Question 和 2 枚独立 Flag，覆盖 NS、SOA、MX、CNAME、递归策略和 AXFR 传输协议。CI #51111630094 已从全新容器验证全部查询和两个 TXT Flag。

### SNMP 多阶段练习（第五项落地，已通过 E2E）

SNMP 从单一 sysLocation 查询扩展为系统信息与扩展代理审计：

1. 使用 SNMPv2c 与 public Community，通过 snmpget 查询 sysDescr、sysName、sysContact。
2. 使用 snmpwalk 检查 MIB-II system 组和数字 OID，取得第一枚 Flag。
3. 枚举 NET-SNMP-EXTEND-MIB 输出表，读取由真实 extend 命令返回的第二枚 Flag。
4. 使用 snmpset 尝试修改 sysLocation，验证 public Community 只能读取、不能写入。

第二枚 Flag 存放于扩展命令读取的独立运维审计文件中；它不是通过额外 HTTP 接口或测试捷径返回。SNMP Challenge 包含 6 个 Question 和 2 枚独立 Flag，覆盖版本、Community、sysDescr、sysContact、OID、SET 权限与扩展 OID。CI #51113199908 已从全新容器验证所有查询、两个 Flag 和 SET 拒绝。

### MariaDB 多阶段练习（第六项落地，已通过 E2E）

MariaDB 从单一表记录查询扩展为应用配置审计与跨数据库权限验证：

1. 使用 SELECT VERSION()、SHOW DATABASES、SHOW TABLES 和 DESCRIBE 识别版本与对象结构。
2. 通过 information_schema.columns 确认 app_config 的字段。
3. 从 app_config 读取 finance_ro 的 MySQL 4.1+ 原生密码 Hash，使用 Hashcat mode 300 离线恢复口令。
4. 验证原始 mysql 账户无法读取 finance 数据库。
5. 使用恢复出的 finance_ro 账户读取第二枚 Flag，并验证该账户只有 SELECT 权限。

footprinting 数据库中的 app_config 仅保存服务账户名和密码 Hash；finance 数据库由独立 finance_ro 账户只读访问。两个 Flag 分别位于公共审计表和独立财务归档表。

MariaDB Challenge 包含 9 个 Question 和 2 枚独立 Flag，覆盖版本识别、Schema/Table/Column 枚举、Hash 格式与模式、离线破解、账户识别和数据库授权边界。CI #51121296178 已从全新容器验证 Hashcat 恢复、双账户访问差异和只读权限。Flag 位置分别为 footprinting.audit_marker.marker 与 finance.audit_archive.marker。

### PostgreSQL 多阶段练习（第七项落地，已通过 E2E）

PostgreSQL 从单一记录查询扩展为数据库目录枚举、MD5 凭据审计和 Schema 级授权验证：

1. 识别 PostgreSQL 15，枚举 footprinting 数据库、finance Schema、audit_archive 表和 finance_ro 角色。
2. 对比 pg_roles 与受保护的 pg_authid，验证普通 admin 账户不能直接读取角色密码摘要。
3. 从 public.app_config 读取 finance_ro 的 PostgreSQL MD5 摘要，结合用户名 finance_ro 使用 Hashcat mode 12 离线恢复口令。
4. 验证原始 admin 账户不能读取 finance.audit_archive；使用恢复出的 finance_ro 账户读取第二枚 Flag。
5. 通过真实 SELECT 与 INSERT 尝试确认 finance_ro 只有 SELECT 权限。

finance Schema 由 postgres 拥有，撤销 PUBLIC 的默认访问；finance_ro 仅获授该 Schema 的 USAGE 和归档表的 SELECT。public.audit_marker.marker 保存公开审计 Flag，finance.audit_archive.marker 保存认证后 Flag。密码摘要由 PostgreSQL MD5 规则按 password + username 生成，并以应用配置形式暴露；pg_authid 本身仍保持受保护状态。

PostgreSQL Challenge 包含 10 个 Question 和 2 枚独立 Flag，覆盖版本、Database、Schema、Table、Role、pg_roles/pg_authid、MD5、Hashcat mode 12 与对象权限。CI #51123777069 已从全新容器验证目录枚举、认证边界、离线破解和只读角色访问。Flag 位置分别为 public.audit_marker.marker 与 finance.audit_archive.marker。

### 邮件协议多阶段练习（第八至第十项落地，均已通过 E2E）

SMTP、IMAP、POP3 保持为三道独立 Challenge，各自只通过本协议取得目标：

- **SMTP**：检查 220/ESMTP 欢迎响应、EHLO PIPELINING、VRFY 对有效/未知邮箱的不同响应，并验证外部中继拒绝。SMTP Flag 不再放在 Banner；访问 `audit@northstar.ttp` 时，Postfix 收件人策略返回包含 Flag 的自定义拒绝响应。
- **IMAP**：使用 guest 凭据登录，读取 INBOX 第一枚 Flag；通过 CAPABILITY 与 LIST 发现 Archive 文件夹，再读取其中第二封审计邮件和第二枚 Flag。
- **POP3**：使用 admin 凭据登录，使用 STAT/LIST/UIDL 枚举两封邮件，再分别通过 RETR 读取两枚独立 Flag。

SMTP Challenge 包含 7 个 Question 和 1 枚 Flag；IMAP 与 POP3 各包含 5 个 Question 和 2 枚独立 Flag。CI #51129593066 从全新容器验证 SMTP 收件人策略、未授权 Relay 拒绝、IMAP 文件夹/消息读取和 POP3 双邮件检索。目标容器约 293.7 MiB / 512 MiB、131 PIDs。

### Redis 多阶段练习（第十一项落地，已通过 E2E）

Redis 从无认证 GET 单个 Key 扩展为 ACL 双账户与凭据审计：

1. 验证 default 用户已关闭，未认证 PING 返回 NOAUTH。
2. 使用 audit 用户检查 INFO、SCAN、TYPE，并读取 public 命名空间中的公开 Flag 与 SHA-256 密码摘要。
3. 使用 Hashcat mode 1400 恢复 archive 用户口令。
4. 验证 audit 用户读取 archive 命名空间时返回 NOPERM。
5. 使用 archive 用户读取第二枚 Flag，并验证该用户不能执行 SET。

Redis ACL 明确限制 audit 只能访问 public:*，archive 只能访问 archive:*；两个用户都只有读取相关命令权限。bootstrap 账户仅用于启动时初始化数据，不向玩家开放。CI #51267473647 已从全新容器验证默认用户关闭、ACL 命名空间隔离、SHA-256 mode 1400 离线恢复、第二枚 Flag 读取和写入拒绝。Redis Challenge 包含 8 个 Question 和 2 枚独立 Flag。

### Memcached 多阶段练习（第十二项落地，已通过 E2E）

Memcached 从单一 GET Key 扩展为统计信息与多个已知缓存项检查：

1. 通过 version 识别 Memcached 服务版本。
2. 使用 stats 检查 curr_items，并通过 stats items 查看 Slab class 的项统计。
3. 使用文本协议 get audit_flag 与 migration_note 读取两枚独立 Flag。
4. 验证成功读取的 VALUE 数据块和 END 结束标记。

Memcached 仍保持无认证开放状态；题目不假设存在可靠的通用全键枚举能力。Challenge 提供应用已知的两个 Key 名称，考察统计信息、文本协议和数据读取。CI #51267473647 已验证 version、stats、curr_items、Slab items 统计、VALUE/END 响应和两个独立缓存值。Memcached Challenge 包含 5 个 Question 和 2 枚独立 Flag。

### rsync 多阶段练习（第十三项落地，已通过 E2E）

rsync 从匿名模块列表与单一文件名 Flag 扩展为公开发布模块与认证归档模块：

1. 枚举 daemon 根路径公开的 `releases` 与 `finance` 模块。
2. 从公开 `releases` 模块列出并下载发布索引、部署说明和 SHA-256 凭据摘要。
3. 使用 Hashcat mode 1400 离线恢复 `finance_ro` 同步账户口令。
4. 验证未认证客户端不能访问 `finance` 模块；使用恢复凭据读取独立财务归档。
5. 对认证后的归档模块执行上传尝试，确认服务端仍强制只读策略。

`finance` 模块使用 rsync daemon 原生 `auth users` 与受保护的 secrets file；公开模块仅提供审计所需的部署材料。两枚 Flag 分别位于 `releases/release-index.txt` 与 `finance/quarterly-archive.txt`。Challenge 包含 7 个 Question 和 2 枚独立 Flag。CI #51270622171 已从全新容器验证模块枚举、文件下载、SHA-256 mode 1400 离线恢复、认证读取和写入拒绝。目标容器约 293.7 MiB / 512 MiB、131 PIDs。

### TFTP 多阶段练习（第十四项落地，已通过 E2E）

TFTP 从单一配置文件读取扩展为真实 RRQ/WRQ 与错误响应验证：

1. 使用 octet 模式通过 RRQ 下载题面提供的 `network.cfg`，读取 VLAN、DNS、NTP 和备份策略字段。
2. 请求不存在的配置文件，验证 tftpd-hpa 返回 TFTP ERROR code 1（File not found）。
3. 对现有 `network.cfg` 发起 WRQ，验证服务端因文件不可写而拒绝覆盖。
4. 重新下载配置，确认被拒绝的 WRQ 没有改变原始内容。

TFTP 没有标准目录列表命令，因此 Challenge 通过变更记录提供必要的文件名，不要求学员虚构目录枚举。靶机将配置文件设为 root 所有、0644，tftp 服务账户只能读取。tftpd-hpa 对文件系统写入权限拒绝返回 ERROR code 0 和 `Permission denied`；Challenge 按实际响应判题，不把它误写成 code 2。Challenge 包含 6 个 Question 和 1 枚 Flag。CI #51273468283 已从全新容器验证 octet RRQ、配置字段、missing-file ERROR 1、WRQ 拒绝与原文件完整性。

### WebDAV 多阶段练习（第十五项实现，E2E 已通过）

WebDAV 保留 Apache `mod_dav` / `mod_dav_fs` 的真实文件系统 Provider，并使用 `mod_allowmethods` 明确限制写方法；不以普通 HTTP 目录页模拟资源枚举。公开集合提供维护文档与旧客户端配置；客户端资料暴露 `backup` 账户的 WebDAV 凭据，`/private/` 集合通过 HTTP Basic Authentication 保护，并提供独立季度归档 Flag。

验收路径覆盖 OPTIONS 的 DAV/Allow 响应头、PROPFIND Depth 0 与 Depth 1、带空格 href 的 URL 编码、公开文件 GET、未认证访问返回 401、认证后私有集合枚举与 GET，以及对公开/私有集合执行 PUT 和覆盖操作时由 Apache `mod_allowmethods` 的只读方法策略返回 405；底层文档仍保持 root 所有且不可写。Web 根目录关闭 Indexes，避免普通 HTTP 目录索引绕过 PROPFIND 学习目标；Apache 的 DavLockDB 单独由 www-data 写入，不因此开放文档目录写权限。Flag Manifest 升至 1.3.0，新增 `webdav_private`，原有 Flag 值保持不变。

### SSH 多阶段练习（第十六项实现，E2E 已通过）

SSH 继续使用 Debian Bookworm OpenSSH，不替换为模拟服务。服务器显式启用 `PasswordAuthentication` 与 `PubkeyAuthentication`，禁止 root 直接登录，仅允许 `test` 维护账户。攻击端通过 Nmap 与 SSH Banner 识别服务版本，通过 `ssh-keyscan` 获取 Ed25519/RSA 主机密钥并用 `ssh-keygen -lf` 检查 SHA256 指纹；使用错误密码验证服务器公布的 `publickey,password` 认证方式和拒绝响应，再用有限范围的常见口令完成维护账户登录。

维护记录保留在 `/home/test/connection-notes.txt`，文件由 `root:test` 所有、权限 `0440`；Home 目录由 `root:test` 所有、权限 `0750`。账户可读取文件和进入 Home，但不能修改文件或在 Home 中创建/替换文件。E2E 从外部验证 Banner、主机密钥、认证失败/成功及远程文件权限；Challenge 增加 6 个协议/权限 Question 和原有 1 枚 SSH Flag，不增加跨服务凭据依赖。

### Telnet 多阶段练习（第十七项实现，E2E 待验收）

Telnet 继续使用 Debian Bookworm 的 inetutils `telnetd`，由 `openbsd-inetd` 监听 TCP 23，不用自制 TCP 服务模拟登录流程。目标账户 `pi` 使用有限常见字典可审计的口令；E2E 先通过 Nmap 识别服务，再读取连接初始阶段的 IAC 选项协商，使用 Expect 按真实 login/Password 提示逐个验证小型候选字典，避免 Hydra Telnet 模块与 inetutils telnetd 的 IAC/终端协商不兼容，并验证错误密码时 Linux 登录程序返回 `Login incorrect`。

成功登录后，E2E 通过 `tcpdump` 在隔离攻击容器的网络接口抓取 TCP 23 会话，直接检查载荷中是否出现账户名与口令，证明 Telnet 认证信息未加密传输。维护记录保留在 `/home/pi/telnet-note.txt`；Home 目录和文件分别由 `root:pi` 所有、权限 `0750` 与 `0440`。账户能够进入 Home 并读取 Flag，但不能修改记录或在 Home 中创建文件。Challenge 增加 6 个协议/认证/权限 Question，保留原有 Telnet Flag；Flag 已存在于 Manifest `1.4.0`，本次不变更 Flag 值。

### RADIUS 多阶段练习（第十八项实现，E2E 待验收）

RADIUS 继续使用 Debian Bookworm FreeRADIUS 3.2，独立监听 UDP 1812 Authentication；不开放 UDP 1813 Accounting。演练资料明确给出测试 NAS 客户端共享密钥 `testing123`，将它与 `guest` 用户的口令 `password` 分开考察。攻击端使用 radclient 对有限字典提交 PAP Access-Request，确认正确用户口令返回 Access-Accept，错误口令与未知用户返回 Access-Reject；错误客户端共享密钥不得得到可验证的响应。

成功响应保留原有 Reply-Message Flag，并新增 Service-Type、Filter-Id 与 Session-Timeout 属性。E2E 检查完整响应属性，Challenge 增加 7 个协议/认证/属性 Question 和原有 1 枚 Flag，不新增跨服务依赖；Flag 值不变。

### 实施顺序

FTP、SMB、LDAP、DNS、SNMP、MariaDB、PostgreSQL、SMTP/IMAP/POP3、Redis、Memcached、rsync、TFTP、WebDAV 与 SSH 多阶段样板均已通过完整 E2E。Telnet 多阶段扩展正在验收；RADIUS 多阶段扩展已实现并待验收，之后继续 RSH、Finger、IRC 的协议深度补充。每一批先完成真实配置与玩家路径，再更新 Manifest、Challenge 和 E2E；不只增加题面问题而不增加相应的服务行为。

