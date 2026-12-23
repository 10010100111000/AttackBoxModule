# Network Services / Footprinting Lab 设计基线

> 方向已校正：本 Lab 以 HTB Academy Footprinting 官方 21 个 Section 为唯一课程范围。旧分支的 21 个服务是历史实现资产，不等于 HTB 的 21 个课程 Section 已完成。停止新增 Telnet/RADIUS/RSH/Finger/IRC、Redis、Memcached、rsync、TFTP、WebDAV、LDAP、PostgreSQL 等非课程扩展。当前先重建课程映射，不合并 main、不发布镜像。
> 暂定 Lab slug：`footprinting`
> 目标分支：`feat/enterprise-footprinting`

## 1. 目标与边界

本 Lab 复刻 HTB Academy **Footprinting** 的教学范围与顺序。核心目标是让学员理解企业基础设施的组成，通过主动枚举、被动信息收集和服务交互，发现暴露的资产、服务、身份信息和配置线索。

这不是网络服务大合集，也不是漏洞利用专题。不得为了增加端口、Challenge、Flag 或 Question 引入 HTB Footprinting 没有覆盖的协议。不得把 Attacking Common Services、Metasploitable、其他课程或个人偏好的服务清单混入本模块。

HTB 官方课程强调：枚举的目标是理解目标基础设施并找到可用的信息入口，不是发现 SSH/RDP/WinRM 后立即进行口令爆破。凭据审计只在课程具体练习确实要求时使用，不作为通用默认流程。

### 当前平台约束

- 目标运行环境以 Linux amd64 Docker 为主。
- 必须使用真实协议组件和真实可观察行为；Windows 管理协议、IPMI 硬件行为和 Oracle/MSSQL 不能用普通 Linux 服务伪装。
- Linux 容器无法真实提供的课程章节，明确标记为独立环境需求或待实现，不用 RADIUS、IRC、Finger、RSH 等无关服务填补。
- Domain Information、Cloud Resources、Staff 属于基础设施与 OSINT/信息收集章节，不应为了它们增加网络守护进程。
- 每个练习从明确的目标和证据出发；Flag 只用于验证真实练习目标，不要求每个服务都机械设置一枚 Flag。

## 2. HTB Footprinting 的课程结构

HTB 官方 Footprinting 标注为 Medium，共 21 个 Section。21 指课程章节数量，不是 21 个网络服务。

| 顺序 | HTB 官方 Section | 本项目对应内容 |
|---:|---|---|
| 1 | Enumeration Principles | 主动/被动信息收集、可见与不可见信息、枚举原则 |
| 2 | Enumeration Methodology | 基础设施、主机与操作系统层面的枚举方法 |
| 3 | Domain Information | 域名、证书、DNS、外部资产和公开服务信息 |
| 4 | Cloud Resources | 云资产、对象存储和公开云资源发现 |
| 5 | Staff | 员工与组织公开信息收集 |
| 6 | FTP | FTP 服务识别、匿名/认证访问、目录和文件枚举 |
| 7 | SMB | SMB 主机与共享枚举、匿名/Guest/认证访问 |
| 8 | NFS | Export 枚举、挂载、文件与 UID/GID 权限 |
| 9 | DNS | 记录查询、区域信息、递归与区域传送 |
| 10 | SMTP | SMTP 命令交互、服务与收件人信息枚举 |
| 11 | IMAP / POP3 | 邮箱认证、邮箱/邮件枚举与读取 |
| 12 | SNMP | Community、OID、设备与系统信息枚举 |
| 13 | MySQL | 数据库识别、认证、Schema 与数据枚举 |
| 14 | MSSQL | SQL Server 识别、认证与数据库枚举 |
| 15 | Oracle TNS | Oracle 服务识别、SID/服务枚举与数据库信息收集 |
| 16 | IPMI | 带外管理接口识别与信息收集 |
| 17 | Linux Remote Management Protocols | Linux 远程管理服务枚举，以 SSH 等课程实际涉及的协议为准 |
| 18 | Windows Remote Management Protocols | Windows 远程管理服务枚举，使用真实 Windows 行为 |
| 19 | Footprinting Lab - Easy | 综合运用前述基础设施与服务枚举方法 |
| 20 | Footprinting Lab - Medium | 综合分析多项服务发现的信息 |
| 21 | Footprinting Lab - Hard | 综合枚举与信息关联能力评估 |

课程顺序是制作顺序和验收依据。先完成基础枚举方法，再逐个覆盖服务章节，最后制作 Easy/Medium/Hard 三个综合实践。不得把“每个服务一个 Flag”当成课程结构。

## 3. 教学结构与 Challenge 拆分

- Enumeration Principles、Methodology、Domain Information、Cloud Resources、Staff 应作为课程内容与对应练习，不伪装成网络服务 Challenge。
- FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL、MSSQL、Oracle TNS、IPMI 按 HTB 对应章节组织。
- Linux 与 Windows Remote Management 分开处理；Linux 环境不得冒充 Windows RDP/WinRM。
- 最后的 Easy、Medium、Hard 是综合实践，不是再增加三种网络服务。
- 每个章节只保留能够证明该章节核心技能的操作、Question 和必要 Flag；不规定每题必须有 4–8 个 Question 或多个 Flag。
- 一个服务可以有多个有价值的枚举步骤，但不为了增加难度而强制引入爆破、抓包、权限边界或额外认证路径。
- 每项练习必须说明目标、推荐工具、关键观察结果和完成条件；E2E 只验证真实玩家路径，不引入额外的复杂测试目标。

### Flag 设计规则

每个 Flag 必须对应 HTB 课程章节中的真实信息收集目标，例如服务原生可读取的文件、邮件、数据库记录或协议响应。纯知识点、服务版本、命令输出和判断题使用 Question，不需要为它们额外制造 Flag。


## 4. 官方课程范围与实现边界

唯一课程范围来源：[HTB Academy - Footprinting](https://academy.hackthebox.com/course/preview/footprinting)。

HTB 官方页面列出 21 个 Section：五个基础枚举/基础设施信息章节、十一项服务章节、两个远程管理章节和三个综合 Lab。

| HTB 章节 | 实现方式 | 当前决策 |
|---|---|---|
| Enumeration Principles / Methodology | 课程内容、流程图、示例与练习 | 必须补齐；不是服务端口 |
| Domain Information | 域名、证书、DNS 与公开资产信息收集 | 必须补齐 |
| Cloud Resources | 云对象存储与公开云资源信息收集 | 必须补齐；不增加无关 daemon |
| Staff | 公开员工/组织信息收集 | 必须补齐；不增加无关 daemon |
| FTP | 真实 FTP 服务 | 当前已有实现，需按课程章节复核 |
| SMB | 真实 Samba 服务 | 当前已有实现，需按课程章节复核 |
| NFS | 真实 NFS 协议服务端 | 当前缺失；先验证容器权限与用户态实现，不得用 TFTP/rsync 替代 |
| DNS | 真实 DNS 服务 | 当前已有实现，需按课程章节复核 |
| SMTP | 真实 SMTP 服务 | 当前已有实现，需按课程章节复核 |
| IMAP / POP3 | 真实邮件协议服务 | 当前已有实现，需按课程章节复核 |
| SNMP | 真实 SNMP 服务 | 当前已有实现，需按课程章节复核 |
| MySQL | MySQL 协议兼容数据库 | 当前 MariaDB 可作为兼容实现，需按课程章节复核 |
| MSSQL | 真实 Microsoft SQL Server 协议与行为 | 当前缺失；评估官方 Linux 容器的资源和许可条件 |
| Oracle TNS | 真实 Oracle TNS 服务 | 当前缺失；评估真实 Oracle 环境，不以其他数据库代替 |
| IPMI | 真实 BMC/IPMI 行为 | 当前缺少硬件管理控制器；不得用普通 UDP 服务模拟 |
| Linux Remote Management | 真实 Linux 远程管理协议 | 当前 OpenSSH 可作为候选；按课程实际内容制作 |
| Windows Remote Management | 真实 Windows 远程管理协议 | 需要真实 Windows 环境；当前 Linux-only Lab 不得用 Linux 服务冒充 |
| Easy / Medium / Hard Labs | 多服务综合实践 | 尚未按 HTB 结构制作 |

### 不属于本课程范围的现有服务

以下服务不在 HTB Footprinting 官方 21 个 Section 中，不再作为本 Lab 的新增目标或多阶段扩展：Telnet（独立专题）、RSH、Finger、RADIUS、IRC、Redis、Memcached、rsync、TFTP、WebDAV、LDAP、PostgreSQL、VNC、distccd、RMI、AJP。

这些服务的现有实现可以作为历史代码保留，后续如有价值应迁移到独立 Lab 或其他课程，不得继续挤占 Footprinting 的制作与验收顺序。Telnet 也不再扩展成口令审计、IAC、抓包或权限专题。

### 不得使用的替代方式

- 不用 RADIUS、IRC、Finger、RSH 等非课程协议替代 HTB 明确列出的服务。
- 不用 PostgreSQL/Redis 代替 MySQL/MSSQL/Oracle TNS。
- 不用普通 Linux TCP 服务冒充 IPMI、RDP 或 WinRM。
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
| Telnet | 建立远程终端连接并执行基本命令 | Telnet 会话可读取的独立维护记录 | 只检查端口开放 |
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

## 14. HTB 课程推进顺序

按官方 21 个 Section 推进，不按“服务数量”推进：

1. Enumeration Principles 与 Enumeration Methodology。
2. Domain Information、Cloud Resources、Staff。
3. FTP、SMB、NFS、DNS。
4. SMTP、IMAP/POP3、SNMP。
5. MySQL、MSSQL、Oracle TNS、IPMI。
6. Linux Remote Management、Windows Remote Management。
7. Footprinting Lab - Easy、Medium、Hard。

每个章节先核对 HTB 教学目标，再确定真实组件、工具、练习数据和验收条件。Linux-only 环境无法提供的 Windows/IPMI/Oracle/MSSQL 行为必须单独记录环境缺口，不得用其他服务补位。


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

工具和命令围绕 HTB 对应章节选择，不要求每个服务都经过相同的“扫描—爆破—读 Flag”流程。

- 基础设施枚举：根据域名、证书、DNS、云资源和公开员工信息选择被动/主动信息收集来源。
- 通用服务识别：Nmap、Netcat 等工具用于识别端口、协议和 Banner；区分发现服务与真正枚举服务。
- FTP / SMB / NFS：使用协议专用客户端枚举目录、共享、Export 和文件。
- DNS：使用 dig 等工具检查记录、权威信息和区域传送行为。
- SMTP / IMAP / POP3：使用 SMTP 命令交互、邮件客户端和 OpenSSL 客户端读取协议能力与邮件内容。
- SNMP：使用 onesixtyone、snmpwalk、snmpget 等工具检查 Community 与 OID。
- MySQL / MSSQL / Oracle TNS：使用对应数据库客户端和课程涉及的枚举工具。
- IPMI：使用 Nmap IPMI 脚本及课程涉及的工具；必须连接真实 IPMI 服务。
- Linux / Windows Remote Management：分别使用对应操作系统的真实客户端和协议工具。

HTB Enumeration Principles 明确提醒：发现 SSH、RDP、WinRM 等认证服务后，不应立即对常见用户名和密码进行无差别爆破。先理解服务、基础设施、防护措施和已有信息；只有具体章节明确要求时才进行受控凭据审计。

Question 检查工具选择、参数含义、输出字段和下一步判断。Flag 只用于实际完成的资源访问目标。没有必要的抓包、爆破、权限拒绝或多阶段认证，不得为了增加测试数量而加入。


## 17. 参考证据

- 唯一课程范围：[HTB Academy - Footprinting](https://academy.hackthebox.com/course/preview/footprinting)。官方页面明确列出 21 个 Section：基础枚举与基础设施信息、指定服务、远程管理协议，以及 Easy/Medium/Hard 三个综合实践。
- HTB Enumeration Principles 区分主动枚举与被动 OSINT，并强调理解可见/不可见信息、基础设施和防护措施；不应把发现认证服务直接转化为盲目爆破。
- 服务实现的具体版本、配置和协议行为，以对应组件的官方文档与源码为准。
- 不再将 Attacking Common Services、Metasploitable、OffSec PG 或其他课程作为 Footprinting 的范围来源。它们如有参考价值，只能用于独立项目，不得扩充本模块的课程清单。


## 18. HTB Footprinting 完成判定

只有以下条件全部满足，才可将本 Lab 标记为完成：

- [ ] 官方 21 个 Section 均有明确的课程内容、练习或已记录的平台环境限制。
- [ ] 五个基础枚举/基础设施章节已完成：Principles、Methodology、Domain Information、Cloud Resources、Staff。
- [ ] HTB 列出的服务章节逐项完成真实组件与协议行为验收，或明确记录真实环境缺口。
- [ ] Linux 与 Windows Remote Management 分开验证，不用 Linux 服务冒充 Windows。
- [ ] Easy、Medium、Hard 三个综合实践能考察信息关联，而不是单纯汇总单服务 Flag。
- [ ] Question 与 Flag 数量由教学目标决定，不设固定数量，不堆砌无关步骤。
- [ ] 所有实现均从学员可见的外部路径验证；历史服务资产不计入 HTB 课程完成率。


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

## 20. 平台约束下的 HTB 章节处理

当前 Worker 以单个 Linux amd64 Docker 容器为目标，默认资源配额为 512 MB / 1 CPU / 256 PIDs，不授予特权容器、额外 Capabilities 或宿主机设备映射。

- Linux 容器可真实运行的协议，按 HTB 对应章节实现。
- NFS 必须先找到符合当前权限约束的真实 NFS Server；若不可行，记录为平台环境缺口。
- MSSQL、Oracle TNS 必须使用真实协议组件，先评估资源与许可条件。
- IPMI 需要真实 BMC/IPMI 环境；当前容器无法提供时，不做模拟。
- Windows Remote Management 需要真实 Windows 行为；当前 Linux-only Lab 不得使用 Samba、xrdp 或自制服务冒充。
- Domain Information、Cloud Resources、Staff 通过课程内容和独立练习完成，不在服务容器中伪造相应端口。

平台限制只决定实现环境，不改变 HTB 课程范围。未能实现的章节必须显式保留为待解决项。


## 21. 非课程服务的处理

旧分支中增加的 PostgreSQL、Redis、Memcached、rsync、TFTP、WebDAV、LDAP、Telnet、RSH、Finger、RADIUS、IRC 等实现不属于 HTB Footprinting 官方 21 个 Section。

这些实现不继续扩展，不进入 Footprinting 完成率，也不作为缺失课程章节的替代。代码暂时保留用于后续迁移评估；当前只推进 HTB 官方课程明确列出的内容。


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
| MSSQL | Microsoft SQL Server | TCP 1433 |
| Oracle TNS | Oracle TNS | TCP 1521 |
| IPMI | IPMI RMCP | UDP 623 |
| Linux Remote Management | 按课程实际协议确定 | 以组件默认值为准 |
| Windows Remote Management | 按真实 Windows 环境确定 | 以组件默认值为准 |

端口表不等于服务完成清单。只有真实组件、课程操作和外部 E2E 均完成后，才标记章节完成。Telnet、RADIUS、IRC 等非课程服务不加入本表。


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


## 27. 历史实现资产盘点（不代表 HTB 课程覆盖）

以下记录仅用于追踪旧分支已经写入的代码、Challenge 和 E2E 资产。旧分支把“21 个服务”误当成 HTB 的“21 个 Section”，因此该表不是课程完成清单，也不能用来决定下一步工作。新范围以第 2、4 节为准。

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
| Telnet | Telnet/TCP | 客户端连接、账户登录、远程命令、Flag 读取 | 基础服务 E2E 待验收 |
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


## 28. 历史扩展：RSH（非 HTB Footprinting 范围）

在 B 组 R-services 候选中，先选择 **RSH**，不同时开放 rlogin / rexec：

- 使用 Debian Bookworm 的真实 `rsh-redone-server`，由现有 inetd 监听 TCP 514。
- 独立账户 `support` 的 `~/.rhosts` 使用宽松信任规则，目标是验证来源主机/远端用户名信任配置带来的无口令远程命令执行。
- Flag 位于该账户 Home 中的独立维护记录；不依赖 Telnet、SSH 或邮件服务账户。
- 新增 Challenge：`footprinting-rsh`；E2E 攻击端使用独立的 `rsh-redone-client`。

**状态：已完成独立协议 E2E，并计入上面的 21 项已验证基线。** 测试确认客户端通过 TCP 514 建立 RSH 会话，在目标端以 `support` 身份执行命令并读取独立 Flag；保留了 RSH 对保留源端口及 `.rhosts` 文件所有权/权限的实际检查。


## 29. 历史扩展：Finger（非 HTB Footprinting 范围）

- `/etc/efingerd/list` 提供公开用户目录，列出 `operator`、`guest`、`support`；查询 `operator` 时由 `luser` 返回该账户的公开资料和独立 Flag。
- AttackBox / E2E 攻击端使用标准 `finger` 客户端完成列表枚举与单用户查询。
- 新增 Challenge：`footprinting-finger`；Flag 位于 Finger 用户资料响应中，不依赖 RSH、SSH 或邮件账户。

**状态：已通过独立协议 E2E。** 测试先查询远端用户目录，再查询 `operator` 的详细资料并取得完整 Flag。

来源：[Debian Bookworm efingerd package](https://packages.debian.org/bookworm/efingerd)、[efingerd manual](https://manpages.debian.org/bullseye/efingerd/efingerd.8.en.html)。


## 30. 历史扩展：RADIUS（非 HTB Footprinting 范围）

- 使用 Debian Bookworm 的真实 FreeRADIUS 3.2 服务端，独立监听 UDP 1812（Authentication）；没有开放 UDP 1813 Accounting，因此不存在未配置 Flag 的第二个 RADIUS 入口。
- 认证数据使用 FreeRADIUS 本地 files 模块：独立 RADIUS 用户 `guest` 使用常见弱口令，客户端共享密钥采用公开默认值 `testing123`。
- 正确认证后，服务器返回真实的 `Access-Accept`，并在 `Reply-Message` 属性中携带独立 Flag。
- AttackBox / E2E 攻击端使用 `radclient` 构造 Access-Request、提交用户凭据并解析响应属性。
- 新增 Challenge：`footprinting-radius`；不依赖 Linux 系统账户、LDAP、邮件服务或其他服务的认证结果。

**状态：已通过独立协议 E2E。** 测试确认 RADIUS 客户端使用共享密钥发送认证请求，服务端返回 Access-Accept，并从 Reply-Message 读取完整 Flag。

来源：[Debian Bookworm FreeRADIUS](https://packages.debian.org/bookworm/freeradius)、[Debian Bookworm FreeRADIUS client utilities](https://packages.debian.org/bookworm/freeradius-utils)、[radclient manual](https://www.freeradius.org/radiusd/man/radclient.html)。


## 31. 历史扩展：IRC（非 HTB Footprinting 范围）

- 使用 Debian Bookworm 的真实 ngIRCd 服务端，监听 TCP 6667。
- MOTD 文件包含独立 Flag；客户端需要完成 `NICK` / `USER` 注册，再查询 `MOTD`。
- AttackBox / E2E 攻击端使用 IRC 客户端或原始 TCP 客户端。
- 新增 Challenge：`footprinting-irc`；Flag 独立于其他服务。
- 目标镜像已加入 Supervisor 管理和 Healthcheck 计数；Dockerfile 已执行 ngIRCd 配置检查。

**状态：已通过独立协议 E2E。** 已确认 ngIRCd 在默认 512 MB / 1 CPU / 256 PIDs 限制下正常启动，客户端可完成注册并读取 MOTD 中的独立 Flag。

## 32. 旧服务清单审查记录（已归档）

旧版 21 服务审查表与 HTB Footprinting 官方课程范围不一致，已停止作为制作计划。它只保留作历史记录，不再据此增加 Question、Flag、协议服务或 E2E。后续审查必须按第 2 节的 21 个课程 Section 逐项进行。


## 33. Quiz 与 Flag 的简化规则

- 不设置固定 Question 数量，不为了“多阶段”而堆 Quiz。
- 每个课程 Section 只检查该节真正教授的操作、输出和判断。
- 知识点使用 Question；需要证明实际访问资源时才设置 Flag。
- 综合 Lab 通过多个服务线索和枚举结果考察信息关联能力，不把每个服务的独立 Flag 简单拼成题量。
- 不引入与 HTB Footprinting 无关的爆破、抓包、权限专题或额外服务。
