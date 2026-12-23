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
| 6 | FTP | FTP/TFTP 服务识别、匿名访问、目录/文件与传输方式枚举 |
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
| 17 | Linux Remote Management Protocols | SSH、rsync、R-services（rlogin/rsh/rexec 等）等 Linux 远程管理子主题 |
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
| FTP | 真实 FTP/TFTP 相关服务行为 | 当前 FTP 已有实现；TFTP 作为 FTP 章节子主题复核，不单独计数 |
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
| Linux Remote Management | 真实 Linux 远程管理协议 | 当前 SSH、rsync、RSH 资产可按子主题复核，不拆成额外课程章节 |
| Windows Remote Management | 真实 Windows 远程管理协议 | 需要真实 Windows 环境；当前 Linux-only Lab 不得用 Linux 服务冒充 |
| Easy / Medium / Hard Labs | 多服务综合实践 | 尚未按 HTB 结构制作 |

### 不属于本课程范围的现有服务

以下内容不属于 HTB Footprinting 官方独立 Section，不再作为独立课程章节：Telnet、Finger、RADIUS、IRC、Redis、Memcached、WebDAV、LDAP、PostgreSQL、VNC、distccd、RMI、AJP。rsync 与 R-services（含 RSH）归入 Linux Remote Management 子主题；TFTP 归入 FTP 章节相关内容，不另计章节。

这些服务的现有实现可以作为历史代码保留，后续如有价值应迁移到独立 Lab 或其他课程，不得继续挤占 Footprinting 的制作与验收顺序。Telnet 也不再扩展成口令审计、IAC、抓包或权限专题。

### 不得使用的替代方式

- 不用 RADIUS、IRC、Finger 等非课程协议替代 HTB 明确列出的服务；rsync/R-services 与 TFTP 只能按各自 HTB 父章节的子主题处理。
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
- MySQL/MSSQL：对应数据库客户端与 Nmap scripts。
- Oracle TNS：课程实际采用的 Oracle TNS 工具，例如 ODAT、sqlplus。
- IPMI：Nmap IPMI scripts 与课程实际使用的管理工具。
- Linux/Windows Remote Management：按真实协议选择 SSH、RDP、WinRM、WMI 等客户端。

只检查课程实际教授的操作、参数、返回结果和下一步判断。没有课程依据的 Hydra 爆破、抓包、RADIUS、IRC 或额外服务不加入。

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

### Phase 0 - HTB 课程映射

- 按官方 21 个 Section 建立章节清单。
- 为每个 Section 记录学习目标、核心概念、工具、可观察输出、练习形式和验收方式。
- 标出当前 Linux-only Docker 环境无法真实提供的章节。
- 不新增任何 HTB 目录之外的协议服务。

### Phase 1 - 基础枚举章节

完成 Enumeration Principles、Enumeration Methodology、Domain Information、Cloud Resources、Staff。优先让学员理解如何收集和关联基础设施信息，而不是先堆服务端口。

### Phase 2 - 服务章节

按 HTB 顺序完成 FTP、SMB、NFS、DNS、SMTP、IMAP/POP3、SNMP、MySQL、MSSQL、Oracle TNS、IPMI。每个服务只实现对应章节真正需要的协议交互和信息枚举。

### Phase 3 - 远程管理章节

分别处理 Linux Remote Management 与 Windows Remote Management。必须使用真实协议和对应系统行为；平台不能提供的环境单独记录，不以其他服务代替。

### Phase 4 - 综合实践与最终验收

制作 Footprinting Lab - Easy、Medium、Hard，综合使用前面章节的枚举方法和服务发现结果。最终验收以官方 21 个 Section 为准，不以容器里开放了多少端口为准。

## 11. 当前明确不做

- 不增加 HTB Footprinting 官方 21 个 Section 以外的服务专题。
- 不把 21 个 Section 错当成 21 个服务。
- 不为了展示工具而强行加入 Hydra、Hashcat、John、tcpdump 或协议负向测试。
- 不在发现 SSH/RDP/WinRM 后默认进行口令爆破。
- 不用 Linux 服务模拟 Windows Remote Management、IPMI 或 Oracle TNS。
- 不把单服务 Flag 数量当成课程完成度。
- 不把所有服务串成固定 Web → User → Root 攻击链。

## 12. 当前待研究事项

1. NFS 在当前单容器、无额外 Capabilities 的 Worker 中能否通过真实用户态实现运行。
2. MSSQL 与 Oracle TNS 的真实组件、镜像资源、分发许可和启动成本。
3. IPMI 练习是否需要独立 BMC 环境。
4. Windows Remote Management 是否通过独立 Windows Lab 提供真实行为。
5. Easy/Medium/Hard 三个综合实践如何覆盖多服务线索而不变成机械 Flag 汇总。

## 13. Flag 与 Question 设计

- Question 用于检查课程概念、工具参数、协议响应、字段含义和枚举判断。
- Flag 用于验证真实目标资源已通过对应协议取得。
- 不要求每个 Section 都有 Flag；基础方法、OSINT 和纯知识章节可以只设置 Question 或小练习。
- 不要求每个服务只有一枚 Flag，也不要求每个服务必须多 Flag；数量由 HTB 该节的实际目标决定。
- 不把 Banner、固定字符串、测试接口或容器内部文件检查伪装成服务 Flag。
- 综合 Lab 的答案应体现多条信息线索的关联，不是把所有服务 Flag 复制到一题。

## 14. HTB 课程推进顺序

按官方 21 个 Section 推进，不按“服务数量”推进：

1. Enumeration Principles 与 Enumeration Methodology。
2. Domain Information、Cloud Resources、Staff。
3. FTP（含课程相关 TFTP 内容）、SMB、NFS、DNS。
4. SMTP、IMAP/POP3、SNMP。
5. MySQL、MSSQL、Oracle TNS、IPMI。
6. Linux Remote Management（含 SSH、rsync、R-services 等课程子主题）、Windows Remote Management。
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
- FTP / TFTP：使用协议专用客户端枚举目录、文件和传输行为；SMB / NFS：枚举共享、Export 和文件。
- DNS：使用 dig 等工具检查记录、权威信息和区域传送行为。
- SMTP / IMAP / POP3：使用 SMTP 命令交互、邮件客户端和 OpenSSL 客户端读取协议能力与邮件内容。
- SNMP：使用 onesixtyone、snmpwalk、snmpget 等工具检查 Community 与 OID。
- MySQL / MSSQL / Oracle TNS：使用对应数据库客户端和课程涉及的枚举工具。
- IPMI：使用 Nmap IPMI 脚本及课程涉及的工具；必须连接真实 IPMI 服务。
- Linux Remote Management：按课程内容使用 SSH、rsync、R-services 等真实客户端；Windows Remote Management：使用真实 Windows 管理协议客户端。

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

当前 Worker 使用单容器目标运行方式，默认配额为 512 MB / 1 CPU / 256 PIDs；不授予特权容器、额外 Capabilities、宿主机目录或设备映射。所有拟实现服务都必须在该边界下验证。

Quiz 答案由平台按普通字符串比较，支持 question 与 flag 两类阶段。每道 Challenge 最多 30 个 Quiz 阶段。Challenge 结构应服务于 HTB 的课程章节和三个综合 Lab，而不是机械地为每个开放端口创建一道题。

- 基础方法、Domain Information、Cloud Resources、Staff：以课程内容和小型信息收集练习为主。
- 服务章节：根据真实协议操作设置必要的 Question 与 Flag。
- Easy/Medium/Hard：作为跨服务综合实践，分别检查枚举深度与信息关联能力。

同一课程章节可包含多个练习；只有需要独立启动、独立目标和独立完成条件时才拆成单独 Challenge。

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
| MSSQL | Microsoft SQL Server | TCP 1433 |
| Oracle TNS | Oracle TNS | TCP 1521 |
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
