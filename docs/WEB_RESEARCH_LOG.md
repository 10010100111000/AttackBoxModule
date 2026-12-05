# Web 靶机研究记录

> **持续使用的选题研究资料：** 持续使用的研究过程记录：每轮来源、候选线索、技术比较和研究结论是下一台 Lab 选题的重要输入；可以继续补充、纠错、交叉验证。历史日期、当时的分支和已完成状态只是对应时间的快照，需在制作前与当前 main 核对。 

本文件记录每轮研究新增了哪些候选和设计产物。候选详情和组合分析分别维护在独立文档中。

## Round 01 — 2026-12-02

- [Web 综合靶机候选库](WEB_MACHINE_CANDIDATE_CATALOG.md)：HTB 与 OffSec PG 第一批单机候选。
- [单机综合靶机组合研究](WEB_LAB_COMPOSITION_PROPOSALS.md)：SSRF 内部应用、DNS/VHost、多业务应用、现代框架/本机服务、文件管理/上传等组合假设。
- PR：[ #109 ](https://github.com/10010100111000/AttackBoxModule/pull/109)。

## Round 02 — 2026-12-02

新增来源和候选：
- OffSec PG：Readys、Silicon、Lunar、My-CMSMS、Photographer、Potato、ProStore、PwnLab、Quackerjack、CTF-200-01/03/04。
- TryHackMe：Extract、SSRF 房间及 Web Application Pentesting 路线。
- VulnHub：DC 系列、SickOS 1.1/1.2、Stapler。
- 读取 PG Walkthroughs 仓库逐台 README，交叉检查 Amaterasu、Apex、Banzai、Lunar、Readys 的攻击链摘要。

新增组合研究：
- C06 Readys：WordPress LFI → Redis → Web Shell。
- C07 Silicon：Winter CMS + Kortex Lite 双 Web 应用。
- C08 Lunar：源码泄露 → PHP 逻辑缺陷 → LFI / Log Poisoning。
- C09 Extract：SSRF/gopher → 内部 Next.js → 认证与 2FA。
- C10 DC-9：SQLi → LFI → Port Knocking → SSH。
- C11 SickOS 1.1：Squid Proxy → Wolf CMS → SSH。
- C12 SickOS 1.2：WebDAV PUT → PHP 执行 → Cron。
- C13 Stapler：多端口多服务综合枚举。

研究边界继续遵守：
- 一个 Lab 只有一台目标主机；允许同机多服务、多应用和内部监听服务。
- 不因知识点重复排除候选。
- 不考虑多机网络环境。
- Environment 沿用已有分支，Browsed 排除。
- 本轮只扩充研究文档，不启动靶机实现。

## 后续轮次

每轮新增候选和组合分析都追加独立轮次记录，并同步更新候选库与组合研究文档。正式 Lab Design 与制作队列另行审批。


## Round 03 — 2026-12-02

研究方向调整：不要求 Web 是初始入口，也不要求 Web 是主要漏洞类别。服务类攻击面（FTP、SMB、Redis、数据库、监控、API Gateway、邮件、代理、DNS、原始 TCP 等）均可进入候选；只要同一目标主机上有值得研究的 Web 应用/管理面/API，或可与 Web 场景合理组合即可。

新增 HTB 候选：
- Chemistry、CozyHosting、BoardLight、Analytics、Bank、Blocky、Paperwork、Slonik、Editor、TwoMillion、Nexus、Orion、Reactor、Fireflow。

新增 PG 服务优先候选：
- Clue、Fantastic、Monitoring、Flimsy、Chatty、Catto、Djinn3、Hetemit、Election1、Exfiltrated、GLPI、Pelican、Fowsniff、Bratarina、Exghost。

新增组合研究：
- C14 Chemistry：文件解析器 → SQLite / 本机服务。
- C15 BoardLight：ERP → 本机权限边界。
- C16 Monitoring：监控平台 → Secrets → Host。
- C17 APISIX：API Gateway → 后端服务。
- C18 Rocket.Chat：协作应用 → 身份/管理边界。
- C19 Catto：GraphQL / Development Server → Host。
- C20 Djinn3：原始 TCP 凭据 → Web SSTI。
- C21 Mail/Webmail：邮件服务 → Webmail/凭据 → Host。

本轮新增参考来源：
- [PG Walkthroughs 索引](https://github.com/TheNorthernLights/ProvingGrounds-Walkthroughs)：读取 README 中 Clue、Fantastic、Monitoring、Flimsy、Chatty、Catto、Djinn3 等条目。
- [HTB Writeups Knowledge Graph](https://github.com/momenbasel/htb-writeups)：按 Web、服务、二进制和系统方向发现机器。
- [TryHackMe Network Services](https://tryhackme.com/room/networkservices)：服务枚举和利用方向。
- [TryHackMe Linux PrivEsc](https://tryhackme.com/module/privilege-escalation-and-shells)：单机本地提权机制参考。

研究边界：
- 每个 Lab 仍只有一台目标主机；不考虑多机网络环境。
- 不因 Web 技能点或服务技术重复而排除候选。
- Web 可为初始入口、中间服务、管理面、API 或 Webmail。
- Environment 沿用已有分支；Browsed 排除。
- 本轮仅更新研究文档，不启动靶机实现。


## Round 04 — 2026-12-02

研究范围继续扩展：不要求 Web 是初始入口，也不要求靶机必须以 Web 为主要类别。优先从 PG Walkthroughs 115 台目录中读取逐台 README，补充服务优先、管理平台、数据库、代码托管、文件/备份和网络协议场景。

本轮逐台读取并加入候选：
- Roquefort：Gitea Git Hooks RCE → Cron。
- Sar：sar2HTML RCE → Cron。
- Sirol：Kibana Timelion Prototype Pollution。
- Snookums：Photo Gallery RFI → MySQL → SSH。
- Tre：MantisBT 配置泄露 → Adminer → DB 凭据。
- Sybaris：FTP 文件写入 → Redis MODULE LOAD。
- Thor：OpenLiteSpeed 管理面 → Webmin 服务权限链。
- Zino：SMB 日志凭据 → Booked Scheduler RCE。
- Vanity：上传文件名命令注入 → rsync 参数注入。
- Walla：管理 Console → 命令执行。
- Shakabrah：Ping 功能 → 命令注入 → SUID Vim。
- Nukem：WordPress 插件 RCE → 凭据复用 → SUID DOSBox。
- Exghost：FTP/PCAP → ExifTool CVE-2021-22204。

补充 HTB 观察池：
- Broker、Monitoring、Nineveh。
- Jeeves 标记 deferred（Windows 服务环境，需评估是否符合当前 Linux Docker 约束）。
- OpenAdmin、Nibbles 标记 existing_reference，不重复制作。

新增组合研究：
- C22 Roquefort：Gitea / Git Hooks → Scheduled Task。
- C23 Monitoring：监控/分析平台 → Secrets → Host。
- C24 Tre：Bug Tracker + Adminer → Credentials。
- C25 Zino：SMB / Logs → Booking Application → Cron。
- C26 Sybaris：FTP + Redis Module Loading。
- C27 Thor：OpenLiteSpeed Admin + Webmin Service Control。
- C28 Exghost：SMB/FTP/PCAP → File Parser Vulnerability。
- C29 Walla：Management Console → Built-in Command Runner。
- C30 Shakabrah：API/Ping Utility → Command Injection。
- C31 Vanity：File Upload Name → Backup/rsync Argument Injection。

本轮直接核对的 PG README 包括 Roquefort、Sar、Sirol、Snookums、Tre、Sybaris、Thor、Zino、Vanity、Walla、Shakabrah、Nukem。候选攻击链依据社区 README 摘要，原始镜像版本和独立 Docker 复现仍未完成。

边界：
- 每个 Lab 只有一台目标主机。
- 同机可以包含多个服务、应用、管理面和内部监听服务。
- 不因 Web 或服务技术重复排除候选。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。


## Round 05 — 2026-12-02

本轮继续从 PG Walkthroughs 逐台 README 中扩充服务优先候选，不要求 Web 是初始入口。

新增逐台核对候选：
- Djinn3：原始 TCP ticket service → Flask/Jinja2 SSTI。
- Fowsniff：OSINT/security.txt → POP3 → SSH。
- ICMP：Monitorr → SSH → sudo hping3 / ICMP key exfiltration。
- Katana：多个 HTTP 端口、上传与文件托管分离。
- Moneybox：Web 线索 → 匿名 FTP → steganography → SSH。
- LazySysAdmin：SMB notes → WordPress 用户线索 → SSH。
- Election1：Web 日志泄露凭据 → SSH → Serv-U 本机提权。
- Empire-breakout：Web 源码编码线索 + SMB 枚举 → Webmin。
- Lampiao：非标准端口 Drupal → 配置凭据 → Linux。
- Bratarina：SMB 备份 → SMTPD 文件覆盖。
- Seppuku：Web 线索 → SSH restricted shell → 多用户凭据/密钥链。
- Sona：Telnet 线索 → Nexus Repository Manager。
- Sorcerer：Web ZIP → SSH Key / SCP wrapper → SUID。
- Sumo：CGI ShellShock → 旧内核。
- SunsetTwilight：FTP + SMB + Gallery 上传。
- Surf：PHPFusion 客户端认证 Token → RCE → sudo PHP。
- Twiggy：SaltStack Master 服务 → 文件读写 → SSH。
- Y0usef：X-Forwarded-For 管理路径绕过 → 管理面上传。

新增组合研究：
- C32 Djinn3：TCP Ticket Service → Flask / SSTI。
- C33 Sona：Telnet → Nexus Repository Manager。
- C34 Bratarina：SMB → SMTP 文件操作。
- C35 ICMP：Monitorr → ICMP side channel。
- C36 Katana：多端口上传/文件托管分离。
- C37 Moneybox：Web clue → FTP → Steganography → SSH。
- C38 Empire-breakout：SMB → Webmin / Backup。
- C39 SunsetTwilight：FTP / SMB → Gallery Upload。
- C40 Twiggy：SaltStack Master → File Read/Write → SSH。
- C41 Surf：Client-side Auth Token → CMS RCE → Sudo Script。

新增 VulnHub / OSCP-like 观察池：Kioptrix 系列、DC-3、ICA:1、Worst Western Hotel、CengBox:1、The Library:1、Tommy Boy:1、BlueSky:1。部分只取得社区索引线索，仍标记为 discovered。

研究边界：
- 每个 Lab 只有一台目标主机；同机可有多个服务、应用、端口和内部监听服务。
- Web 不必是初始入口或主要漏洞类别。
- 不因技术重复排除候选。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只扩充研究文档，不启动靶机实现。


## Round 06 — 2026-12-02

本轮聚焦 HTB Hard/Insane Linux 单机机器和 HTB Fortresses 的单主机多 Flag 设计。Fortress 与 ProLab/Endgame 区分：只纳入单主机 Fortress，不纳入多机环境。

新增 HTB Hard/Insane 候选：
- Caption：GitBucket、HAProxy、Varnish、管理员 XSS、H2C Smuggling、copyparty、Apache Thrift。
- Mailroom：Stored XSS、SSRF、MongoDB、KeePass；待核实容器执行是否依赖容器逃逸。
- BlockSynergy：Flask 区块链业务逻辑、SSRF、命令注入、路径遍历、FTP、TOCTOU。
- Helix：Apache NiFi、H2 JDBC、SSH Key、OPC UA、维护控制台。
- Sorcery：Neo4j、WebAuthn、Kafka、FreeIPA。
- NanoCorp：自定义协议与二进制分析。
- Oouch：OAuth/CSRF、SSRF、D-Bus、uWSGI。
- Travel：Gopher SSRF、Memcached、PHP 反序列化、LDAP。
- Response：SSRF、Socket.IO、内部应用、LDAP。
- Derailed：Rails/XSS/CSRF/Ruby pipe injection。
- Corporate：CSP XSS、Bitwarden、Gitea、LDAP。
- Laser：打印/文档服务、gRPC/Protobuf、Solr、Pickle。
- Unbalanced：rsync、EncFS、Squid、XPath、Pi-hole。
- Zetta：FTP bounce、IPv6、rsync、PostgreSQL。
- Quick：QUIC/HTTP3、ESI、SSRF、竞态。
- Mischief：SNMP、IPv6、命令注入。
- CrossFit：XSS、CORS、CSRF、FTP。
- Nightmare：二阶 SQLi。
- Patents：DOCX XXE、LFI、自定义二进制。
- Gofer：Gopher SSRF、代理、文档宏、tcpdump。
- Barrier、Guardian、Giveback、Gavel、Fries、Snapped、RustyKey 作为 Hard 候选补充；Giveback 因 Kubernetes 依赖标记 deferred。

新增 HTB Fortress 单主机多 Flag 参考：
- Jet（11 Flags，多服务、多攻击向量）。
- Akerva（8 Flags，WordPress、SNMP、Web）。
- Context（7 Flags，Web + Infrastructure）。
- Synacktiv（Symfony、PHP、子域名、AppSec）。
- Faraday（7 Flags，多攻击向量）。
- AWS Fortress（云服务专用，标记 deferred）。

新增组合研究：
- C42 Caption：Git/Proxy/Cache/H2C/Internal File Service/Thrift。
- C43 BlockSynergy：Business Logic/Blockchain/SSRF/TOCTOU。
- C44 Helix：NiFi/H2/OPC UA。
- C45 Mailroom：Stored XSS/SSRF/MongoDB/Browser Credential Boundary。
- C46 Sorcery：Neo4j/WebAuthn/Kafka/FreeIPA。
- C47 Jet/Akerva/Context Fortress 多 Flag 单机模式。
- C48 Monitoring/Identity/Internal Service Composite 模板。

重要边界：
- Fortress 单机多 Flag 可以作为产品设计参考；不纳入多机 ProLab/Endgame。
- 不复刻受限 Fortress 的专有代码、Flag、题面或原始素材，只独立重建公开技术机制和设计理念。
- 不考虑容器逃逸；Mailroom 需先核实容器阶段性质。
- 不使用 privileged 容器、Docker socket 或宿主机逃逸作为普通靶机攻击链。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。


## Round 07 — 2026-12-02

本轮继续深入 HTB Insane / Hard Linux，并研究 HTB Fortresses 的单机多 Flag 设计。来源包括 momenbasel/htb-writeups 的 Insane、Hard 和 Fortresses 索引。

新增/补充 HTB 候选：
- PlayerTwo：Twirp/Protobuf API、固件更新、二进制/堆利用。
- Dyplesher：Git 凭据、Minecraft 插件、Wireshark 组流量分析。
- Fatty：Java 厚客户端、协议逆向、反序列化/Classpath。
- CTF：LDAP Injection、OTP 绕过、Token。
- Intense：SQL truncation、SNMP、定制 SUID 二进制。
- Undetected：Apache 模块和内核模块后门分析。
- Sink：HTTP Request Smuggling、Secrets Manager/KMS。
- Nightmare：Second-order SQLi。
- Jail、Rope 作为系统/二进制方向参考。
- Brainfuck、Fulcrum、CrossFitTwo、Stacked 按容器逃逸、多主机或 BSD 等限制标记 deferred。

Fortress 深入参考：
- Jet：11 Flags，多服务、多攻击向量。
- Akerva：8 Flags，WordPress + SNMP。
- Context：7 Flags，Web + Infrastructure。
- Synacktiv Dojo：Symfony、PHP、Profiler、VHost、AppSec。
- Faraday：7 Flags，多攻击向量。

新增组合设计：
- C49 Sink：HTTP Request Smuggling → Secrets/KMS。
- C50 PlayerTwo：Protobuf/Twirp → Firmware → Binary。
- C51 Fatty：Java Thick Client → Server Deserialization。
- C52 CTF：LDAP → OTP → Token。
- C53 Intense：SQL Truncation → SNMP → Custom Binary。
- C54 Fortress Multi-Flag Single Host Pattern。

新增候选评价机制：
- 原题复刻价值（1–5）。
- 组合重构价值（1–5）。
- source_confidence、docker_feasibility、single_host_fit、container_escape_dependency 独立记录。
- 两项价值不合并为唯一总分。

研究边界：
- 只研究单台目标主机；同机多服务、多应用、多 Flag 允许。
- 不考虑多机 ProLab/Endgame。
- 不因知识点重复排除候选。
- 不使用容器逃逸、privileged 或 Docker socket 作为普通题目攻击链。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。


## Round 08 — 2026-12-02

本轮研究 HTB Hard Linux 机器索引，重点筛选多应用、多协议、服务管理和自定义应用链；不因 Web 不是初始入口而排除。

新增候选：
- Writer：SQLi 文件读取 → Postfix/SMTP 邮件处理 → apt Pre-Invoke。
- MonitorsThree：Cacti SQLi → Duplicati 备份服务。
- Compiled：Gitea → Go 二进制 → Git Hook。
- Snoopy：DNS Zone Transfer/BIND9 → SSH → Git Hook。
- Vessel：PyInstaller → Node.js ReDoS → PDF 服务。
- Extension：Gitea → Shared Snippet → Browser Extension。
- Moderators：WordPress 自定义插件 → VNC 凭据 → SSH。
- Pollution：XXE → Redis → Prototype Pollution。
- Yummy：JWT → Cron 竞态 → rsync。
- Lantern：Blazor/.NET → 内部自定义服务。
- Resource：ITDB → SSH CA 私钥/证书。
- Seventeen：考试管理 Web + Roundcube Stored XSS + 部署配置。
- Falafel、Chainsaw、Usage 等作为补充参考。

新增组合研究：
- C55 Writer：SQLi File Read → SMTP Processing → Package Hook。
- C56 MonitorsThree：Monitoring Web + Backup Management Service。
- C57 Pollution：XXE → Redis → Prototype Pollution。
- C58 Snoopy：DNS / SSH Trust / Git Hook。
- C59 Yummy：JWT / Background Jobs / rsync。
- C60 Seventeen：Multiple Web Applications + Mail Client + Deployment Boundary。

本轮补充候选评价：分别记录原题复刻价值和组合重构价值，避免将两者混为一个总分。容器逃逸依赖、Docker socket、外部云依赖仍需单独标记；不符合单机约束的原题可保留技术参考，不进入完整复刻队列。

研究边界：
- 一个 Lab 只有一台目标主机；同机允许多个服务、应用、VHost、数据库和 loopback 服务。
- 不考虑多机 ProLab/Endgame。
- 不因技能重复排除候选。
- Web 不必是初始入口或主要类别。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。


## Round 09 — 2026-12-02

本轮补足 Easy/Medium 服务型单机候选，并开始记录带有源码和 Docker Compose 的真实业务应用项目，作为 TryToPwn Composite 的素材来源。

新增 HTB 候选：
- Underpass：SNMP/daloRADIUS/Mosh。
- Postman：Redis 文件写入/SSH/Webmin。
- Valentine：Heartbleed/SSH Key/tmux。
- Lame：FTP/SMB/distcc/SUID。
- Paper：网站信息泄露/Rocket.Chat。
- Pit：SNMP/SeedDMS。
- Pandora：SNMP/Pandora FMS。
- Admirer：备份文件/Adminer/数据库/SSH。
- Doctor：Flask/SSTI/系统服务。
- PC：gRPC/RPC（标记 service_reference_only，是否有 Web 需另核）。
- Ellingson：Web/凭据/SUID ROP。
- Chainsaw：区块链/IPFS/SUID（标记 service_reference_only，不强行归为 Web）。

新增 GitHub 应用素材：
- OWASP crAPI：真实业务 API；原始多微服务 Compose 仅作架构参考，不直接当作单机目标。
- JavaVulnerableLab / VulnerableSpring：Java/Tomcat/Spring + MySQL 应用素材。
- WebSploit Labs：大量漏洞练习与自定义 Flask labs；整体平台不搬入 TryToPwn，且不把 Juice Shop 作为默认素材。
- SecureStay：Flask/SQLite 预订业务、多条攻击路径；待审查代码真实性。
- vulnerable-api-lab：Django REST/GraphQL/WebSocket 应用素材；其云元数据模拟需排除或核实。
- VulnWeb：PHP/MariaDB 23 个 OWASP 练习；仓库成熟度需审查。

新增组合设计：
- C61 Pit：SNMP Enumeration → SeedDMS → Host。
- C62 Pandora：SNMP → Monitoring Platform → Linux Access。
- C63 Postman：Redis → SSH Key → Web Management Plane。
- C64 Paper：Web Information Disclosure → Rocket.Chat Discovery。
- C65 PC：gRPC/Protobuf API → Application Logic → Host。
- C66 JavaVulnerableLab：Java Web Application Multi-Challenge Source。
- C67 crAPI：API Business Logic/BOLA 单机重构素材。
- C68 SecureStay：Single-App Multi-Stage Booking/Business Logic。
- C69 vulnerable-api-lab：Django API/WebSocket/GraphQL 素材。

本轮根据 main 的 EXISTING_WEB_LAB_INVENTORY.md 修正去重：
- Usage 与 Intense 已是 AttackBoxModule 完成 Lab，状态改为 existing_reference，不再视为新建候选。
- MonitorsThree 的难度修正为 Medium（此前误写 Hard）。
- PC 与 Chainsaw 标记 service_reference_only，避免在没有 Web 证据时强行纳入 Web 候选。
- OpenAdmin、Nibbles、Bashed 等现有 Lab 继续只保留原题参考。

研究边界：
- 一个 Lab 只有一台目标主机；同机多服务/多应用允许。
- 不考虑多机 ProLab/Endgame 或原始多目标微服务拓扑。
- 不因技能重复排除候选。
- Web 不必是初始入口，但若无 Web/API/管理面，只作为服务参考，不强行归类为 Web Lab。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。


## Round 10 — 2026-12-02

本轮聚焦新近 HTB 高难度多应用链和具备源码、Docker Compose、ground truth 的开源应用素材。

新增 HTB 候选：
- WhiteRabbit：Uptime Kuma 状态页 → 内部子域名/Wiki.js → webhook workflow → HMAC SQLi → restic 备份 → 7z/SSH Key → SSH → 自定义 PRNG 时间种子恢复高权限凭据。
- WhiteRabbit 的攻击链依据 2026-08 公开 Writeup；原始镜像版本、各服务版本和单机部署关系仍待独立核实。

新增 GitHub 应用素材：
- cepexeo/vuln-lab：ClaimDesk（Spring Boot）、Kestrel Courier（PHP 8.3）、Stagehand（React/Express）；Compose、ground_truth 和版本化 Lab 说明。
- JavaVulnerableLab：Java/Tomcat + MySQL，多类 OWASP 2025 应用漏洞。
- SecureStay：Flask/SQLite 单体预订业务。
- vulnerable-api-lab：Django REST/GraphQL/WebSocket。
- OWASP crAPI：汽车业务 API，原始多微服务拓扑只作架构参考。
- OWASP AttackForge、AnonShield/LabVulnerabilities、WebSploit Labs：作为应用/服务发现目录，不整体搬入 TryToPwn。

新增组合研究：
- C70 WhiteRabbit：Status Page → Knowledge Base → Workflow → Backup → SSH。
- C71 ClaimDesk：Spring Boot Insurance Application Multi-Challenge。
- C72 Kestrel Courier：PHP 8.3 Advanced Business Application。
- C73 Stagehand：React/Express Advanced Application。
- C74 Single-Application Multi-Stage Source Review：JavaVulnerableLab、SecureStay、vulnerable-api-lab 的源码审查方法。

本轮重要区分：
- 完整单机原题、单应用源码素材、多容器参考平台分开记录。
- 多容器 Compose 平台不自动等于单机目标；仅抽取一个真实应用/服务作为单目标素材。
- 项目 README 的漏洞声明不是验证证据；必须读取源码、ground_truth、Dockerfile、依赖和测试代码。
- 不把模拟云元数据、mock API 或扫描器回显作为真实攻击链。
- WhiteRabbit 为单篇公开 Writeup 支持的候选，不是原始镜像独立复现。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。


## Round 11 — 2026-12-02

本轮对 cepexo/vuln-lab 做源码、Ground Truth、Dockerfile 和依赖审查，而非继续只增加机器名称。

已核对：
- ClaimDesk：Spring Boot 2.7.18 / Java 17 / H2 / Thymeleaf / Actuator。源码确认 claim owner check 缺失、搜索 SQL 拼接、文档路径未 canonicalize、Thymeleaf string template 处理、Base64 Java ObjectInputStream。Ground Truth 同时将注册接口的参数化 SQL 标记为负例。
- GeoServer：Dockerfile 固定 GeoServer 2.23.1 镜像 digest，Ground Truth 指向 CVE-2024-36401。它是真实上游受影响组件；原始 Compose 中与 ClaimDesk 是两个独立服务。
- Kestrel Courier：PHP 8.3 + Apache + SQLite，单容器；Ground Truth 有 14 个漏洞和 4 个 decoy。源码确认 SSRF host 前缀过滤、XML external entity 处理、PHP loose comparison 等真实运行时路径。它是自定义故意脆弱应用，不是上游 CVE 集合。
- Stagehand：React 18/Vite + Node 22/Express，单容器；Express 4.22.3、GraphQL 16.15.0、Nunjucks、Mingo、ws。Ground Truth 有 14 个漏洞和 4 个 decoy；源码确认 GraphQL members resolver 缺少 session/role check 并返回 magic sign-in link。它是自定义故意脆弱应用。
- vuln-lab 整体是面向扫描器/AI Pentest 的 benchmark，含 ground truth、decoys 和可选 prompt-injection bait；不能直接视为一台 Boot2Root 靶机。

新增组合设计：
- C75 Kestrel Courier：PHP 业务系统多 Challenge。
- C76 Stagehand：React/Express 多协议活动管理系统。
- C77 ClaimDesk + GeoServer：明确区分独立 Lab 与 Composite；未证明业务关系前不强行合并。

本轮新增质量标签：
- upstream_vulnerable_component
- intentionally_vulnerable_custom_app
- benchmark_fixture
- reference_only

本轮决策：
- Kestrel 和 Stagehand 进入 Lab Design 候选，不代表批准制作。
- ClaimDesk 保留为 Java 应用素材；GeoServer 作为独立真实 CVE 组件候选。
- benchmark decoy 和 AI prompt-injection bait 不作为正式玩家题目目标。
- 原始多服务 Compose 不等于单目标容器；必须重新明确目标实例边界。
- Environment 沿用已有分支；Browsed 排除。
- 本轮只更新研究文档，不启动靶机实现。

## Round 12 — 2026-12-02

本轮继续对 JavaVulnerableLab 和 SecureStay 做源码级审查，重点核对 Docker 部署、依赖版本、初始化流程和真实服务端处理代码。

JavaVulnerableLab 核查：
- Java 8 Maven 构建、Tomcat 7.0.82 运行时、MySQL 5.7 独立 Compose 服务。
- 依赖包含 MySQL Connector/J 5.1.26、Hibernate 4.0.1.Final、Log4j 2.12.1、Commons Collections 3.1、Commons FileUpload 1.3.3。
- 手动安装页面初始化数据库；默认 Compose 将 9080 绑定所有接口。
- 抽查 LoginValidator SQL 拼接、XPathQuery XPath 拼接、xxe Servlet 默认 XML 解析、AvatarUpload Webroot 上传、URLPreview 任意 URLConnection、preferences.jsp ObjectInputStream 反序列化、Transfer 无事务转账。
- README 说明 Log4Shell CVE-2021-44228、OTP、JWT、CSRF、日志注入和业务逻辑等内容；这些需分别核实触发条件，不能仅凭依赖存在认定全部可利用。
- GPL-2.0；派生分发需履行对应许可义务。
- 结论：教学覆盖广，原题复刻价值 4/5、组合重构价值 5/5，但 Docker 风险高；不原样部署，抽取少数真实 Java 场景重新设计。

SecureStay 核查：
- Python 3.12 slim + Flask + SQLite 单容器；requirements 只声明 Flask，未 pin 版本。
- 自动 init_db；包含固定用户、静态 reset token、固定 ADMIN_PASSWORD、SUPPORT_CODE 和 Flask session secret。
- 抽查 property search SQL 拼接、profile IDOR、download 路径处理、admin/support 静态码返回 reset token、管理员密码恢复流程。
- 日志使用 X-Lab-Source-IP 请求头作为来源 IP；没有可信代理清洗时可伪造。
- 结论：原题复刻价值 3/5、组合重构价值 4/5、Docker 风险低；业务模型轻量，但需重构秘密管理/账户恢复并独立验证攻击链。

新增组合设计：
- C78 JavaVulnerableLab：Java Web 多 Challenge 素材重构。
- C79 SecureStay：预订平台业务逻辑多阶段 Challenge。

本轮采用结论：
- Kestrel Courier 与 Stagehand 仍是更贴合当前单容器目标的 P1 素材。
- JavaVulnerableLab 和 SecureStay 进入 P2 素材储备，不是制作批准。
- 不照搬 benchmark decoy/AI bait；不照搬人工安装、浮动依赖、默认公开端口绑定或静态秘密。
- 每个正式 Lab 仍需固定依赖、自动初始化、健康检查和 CI 固定 Flag 同步。
- Environment 沿用已有分支；Browsed 排除；本轮未启动靶机实现。
## Research Scope Decision — 2026-12-02

用户明确决定：不再主动搜集通用开源漏洞应用项目，因为用户/平台用户可以自行配置这类应用，研究它们没有必要。

后续研究重心调整为：
- 完整的 HTB、OffSec PG、THM、VulnHub 等单机靶机及社区公认优秀的 Boot2Root。
- 有可信 Writeup、可追溯真实攻击路径、技术栈和服务关系的原题。
- Web 不必是初始入口；可从 FTP、SMB、DNS、SNMP、邮件、数据库、RPC、监控或管理服务开始。
- 从多个完整原题抽取真实攻击阶段，设计一台有自然业务/配置/凭据/数据关系的单机综合靶机。
- 多 Challenge、多 Flag 的单机设计与 Fortress-style 公开设计理念。

停止主动扩展的开源应用素材方向：JavaVulnerableLab、SecureStay、crAPI、vuln-lab、WebSploit 等。Round 09–12 已有记录保留为历史资料，不继续投入源码审计，也不自动纳入制作队列；除非用户明确要求使用其中某个项目。

这不是排除真实上游产品漏洞。若某个完整原题使用 Jenkins、Gitea、Grafana、Nexus、Redis 等真实组件，仍按原题攻击链研究；停止的是把通用漏洞应用目录当成主要研究目标。

研究边界保持不变：一台 Lab 一台目标主机；同机允许多个真实服务/应用；不因知识点重复而淘汰；不考虑多机环境或容器逃逸。
## Round 13 — 2026-12-02

继续检查 PG Walkthroughs 中尚未逐台审查的 Linux 单机原题，补充具有发现过程、真实 Web/服务关联和多阶段攻击链的候选。

新增候选：
- Assertion101：PHP LFI / assert 风格代码执行。
- BBSCute：CuteNews RCE / hping3 SUID。
- BrokenGallery：Web README 图像线索 / SSH / timedatectl（低优先级，依赖口令破解）。
- Deception：WordPress / 多页面 HTML 与 API Token 片段 / SSH / SUID Python。
- Dibble：第二个 Node.js Web 应用 / Cookie 角色状态 / 服务端 JavaScript 注入。
- EvilCorp-One：LFI 读取 SSH Key / SSH / 可写 passwd（含口令破解，低优先级）。
- GlasgowSmile：Joomla / MySQL / 多用户凭据与编码线索 / Root Cron。
- Nappa：第二个论坛 Web 应用 / 源码凭据线索 / DOM 隐藏功能 / 命令执行。
- NoName：Ping 管理功能 / 命令注入过滤绕过 / SUID find。
- SoSimple：WordPress 文件读取 / SSH Key / 两阶段 sudo 用户切换。
- SunsetMidnight：WordPress / MySQL / Theme Editor / PATH Hijacking（暴力破解环节降低优先级）。

本轮过滤：
- Windows/AD 原题保留为未来参考，不纳入当前 Linux Docker 候选。
- Peppo、Pwned1 等依赖 Docker 组挂载宿主机文件系统提权的题目不纳入当前实现范围。
- 无 Web/API/管理面的纯服务题只保留服务参考，不强行纳入 Web 候选。
- 纯暴力破解作为主要门槛的题目不优先推荐。

新增组合研究：
- C80 Nappa：双 Web 应用 / DOM 隐藏管理功能。
- C81 Dibble：多端口 Node.js / Cookie 角色状态 / 服务端 JS。
- C82 GlasgowSmile：Joomla / DB / 多用户切换 / Cron。
- C83 SoSimple：WordPress 文件读取 / SSH Key / 两阶段 sudo。
- C84 Deception：多页面线索 / 隐藏 Token 组合。

研究边界保持：单台目标主机；允许多服务、多应用、多 Challenge 和多 Flag；Web 不必是初始入口；不考虑多机环境、容器逃逸或宿主机逃逸；不再主动搜集通用开源漏洞应用。
## Round 14 — 2026-12-02

继续审查 PG Walkthroughs 中未纳入的 Linux 单机原题，关注 API 文件处理、SMB/邮件与 Web 凭据关系、Node.js 业务应用和高级 PHP 链。

新增候选：
- Amaterasu：REST API 枚举 → 上传路径穿越/任意文件写入 → SSH authorized_keys → Cron。
- Photographer：SMB 共享邮件/备份 → Koken CMS 凭据 → Burp multipart filename 上传绕过 → PHP Shell。
- ProStore：Node.js 电商结账 → 服务端 JavaScript 注入 → 自定义 SUID 日志程序。
- PwnLab：PHP Filter LFI → 配置/数据库凭据 → 上传绕过 → Filter Chain RCE → 自定义二进制。
- Quackerjack：rConfig 密码重置 → Vendor Management 上传 Content-Type 绕过 → SUID find。
- My-CMSMS：CMS Made Simple + MySQL → 管理员凭据修改 → User Defined Tags RCE → sudo Python。
- Apex：文件管理器任意文件读取 → SMB/OpenEMR 配置 → MySQL → OpenEMR RCE（口令破解成分较重）。
- HAWordy：WordPress Reflex Gallery 上传 RCE → SUID wget/cp。

本轮低优先级/排除：
- BTRSys2.1、JISCTF、Exfiltrated、ZenPhoto：主要为默认凭据/简单 CMS RCE + 旧内核提权，组合增量较低。
- Banzai、Born2Root、Funbox、Potato、Covfefe、SunsetDecoy、SunsetNoontide、Vegeta1：暴力破解/弱口令/直接修改系统关键文件占比较高。
- OnSystemShellDredd：FTP + SSH Key + mawk 文件读取，保留为服务参考，Web 关联较弱。
- Inclusiveness：README 仅有初始 FTP 枚举，攻击链证据不足。
- Flimsy 已在之前轮次收录，不重复计数。
- Windows 目标不进入当前 Linux Docker 候选；Docker 组挂载宿主机提权不纳入。

新增组合设计：
- C85 Amaterasu：REST API Upload Traversal → SSH Key → Cron。
- C86 Photographer：SMB/Mail Artifact → Koken CMS → Upload Processing。
- C87 ProStore：E-commerce Checkout → Server-side JavaScript Injection → Custom SUID Program。
- C88 PwnLab：PHP Filter LFI → Database → Upload → Filter-chain RCE。
- C89 Quackerjack：rConfig Password Reset → Vendor Upload → SUID。

本轮仍只研究完整原题和公开 Writeup；不主动搜集通用开源漏洞应用，不启动靶机制作。单台目标主机、多服务、多 Challenge/Flag 的边界保持不变。
## Round 15 — 2026-12-02

本轮转向 HTB 2026 Season 10 Linux 单机原题，逐台读取机器 README，重点研究多 VHost、真实上游 CVE、数据库和 localhost 内部服务。

新增候选：
- VariaType（Medium/Linux）：Git VHost 历史泄露凭据 → fontTools CVE-2025-66034 任意文件写入 → FontForge CVE-2024-25082 命令注入 → setuptools CVE-2025-47273 路径穿越写 Root SSH Key。
- Interpreter（Medium/Linux）：Mirth Connect CVE-2023-43208 XStream 反序列化 RCE → MySQL 凭据/哈希 → SSH → localhost-only Python Channel eval → Root。
- Pterodactyl（Insane/openSUSE）：Pterodactyl Panel CVE-2025-49132 文件路径穿越 → PEAR pearcmd LFI-to-RCE → PAM/Polkit；标记 conditional_review，需核实 Wings/Docker daemon/游戏容器依赖。

交叉核对：
- Facts、Code、Helix、Sorcery、Cobblestone 已在之前轮次收录，不重复计数。
- Pterodactyl 不因 Panel 名称直接判定为单机可复刻；先核实 Docker/节点边界。

新增组合设计：
- C90 VariaType：多 VHost / Git 历史 / fontTools / FontForge / setuptools。
- C91 Interpreter：Mirth Connect / MySQL / SSH / localhost Python 内部服务。
- C92 Pterodactyl：Game Server Panel / PEAR LFI / openSUSE PAM/Polkit（条件候选）。

本轮没有搜索通用开源漏洞应用；仅研究完整 HTB 原题及其公开 Writeup。没有启动靶机制作。
## Round 16 — 2026-12-02

本轮继续检查 PG Walkthroughs 的 CTF 系列与 Proving-Grounds-CTF-200 系列，并交叉审查 HTB 近期机器索引。

新增 PG 候选：
- CTF2（Intermediate/Linux）：Blaze Web 登录 SQLi → 用户凭据/Base64 信息 → 第二个 9090 Web 面板 → SSH 公钥植入 → sudo tar。
- Proving-Grounds-CTF-200-01（Intermediate/Linux）：Node.js PDF 生成 → gzip 响应识别 → PDF 元数据识别 wkhtmltopdf 0.12.6.1 → PDFKit/wkhtmltopdf SSRF/RCE → sudo Ruby 脚本。

PG 系列筛选：
- CTF1 Grav CMS authenticated RCE + SUID PHP：保留 Easy 参考，路径较直接。
- CTF3 README 只有枚举摘要，后续 PDF 以图片为主：攻击链证据不足。
- CTF4 默认文件管理器凭据 + 上传 + disk group：依赖默认凭据/密码破解，低优先级。
- PG-CTF-200-02 默认 CMS 凭据/上传/密码复用：组合增量低。
- PG-CTF-200-03 Gerapy 默认凭据 + RCE + Python capability：作为管理平台参考，P2 观察。
- PG-CTF-200-04 FuguHub 上传 LUA 直接 Root：缺少独立多阶段链，低优先级。

HTB 同批候选交叉筛选：
- Kobold：Docker group + host root bind mount，排除容器/宿主机逃逸。
- AirTouch：依赖真实无线网卡、Monitor Mode、Evil Twin 和 VPN，不适合当前普通单机 Docker Lab。
- Eighteen：Windows Server 2025 / AD，保留未来 Windows 方向。
- Pirate：双网络段、多主机 AD pivot，不符合单机目标范围。
- PingPong：双森林 AD、多域控制器，不符合当前 Linux 单机范围。
- MonitorsFour：Docker API/容器逃逸，排除。

新增组合设计：
- C93：Node.js PDF Renderer / Gzip Fetch / wkhtmltopdf / Ruby sudo。
- C94：SQLi Credential Discovery / Secondary Web Panel / SSH / sudo tar。

研究边界保持：一台 Lab 一台目标主机；允许多服务、多 Web 面板和多个 Challenge/Flag；不因技能点重复淘汰；不考虑多机、容器逃逸、宿主机逃逸；不再主动研究通用开源漏洞应用。
## Round 17 — 2026-12-02

本轮将研究范围从 PG 回到 HTB 近期退休 Linux 单机原题，并使用多篇公开 Writeup 交叉核对攻击路径。已排除候选库中重复出现的 Nineveh、Cronos、Delivery、Era、MonitorsThree、Paperwork 等。

新增候选：
- Alert（Easy）：Markdown Viewer / 管理员 Blind XSS / 内部文件读取 / SSH / Root 加载的可写 PHP 配置。
- Headless（Easy）：Werkzeug 报告表单 / User-Agent Blind XSS / 管理员 Cookie / Dashboard 命令注入 / sudo 相对路径。
- FriendZone（Easy）：DNS AXFR / VHost / SMB 凭据与可写共享 / PHP include / Python 模块劫持。
- Instant（Medium）：Android APK 逆向 / Swagger API VHost / 日志路径穿越 / SSH Key / Solar-PuTTY 备份。
- BroScience（Medium）：双重编码 LFI / 时间种子激活码 / PHP 反序列化 / PostgreSQL / SSH / 证书 CN 命令注入。
- Imagery（Medium）：Blind XSS / 管理员会话 / 日志路径穿越 / 图片处理命令注入 / 加密备份 / Cron。
- Editorial（Easy）：SSRF / 内部 Flask API / 开发凭据 / Git 历史 / sudo GitPython。
- Cohort（Hard）：Full-read SSRF / 内部 marimo WebSocket / PackageKit TOCTOU。
- MakeSense（Medium）：WordPress 自定义主题 / 管理员 bot Stored XSS / SSH / localhost Root OCR 服务。
- Enigma（Easy）：NFS / 邮件服务 / OpenSTAManager / 数据库 / localhost OliveTin。
- DevArea（Medium）：匿名 FTP / Java JAR / Apache CXF SOAP XOP file read / Hoverfly RCE / localhost SysWatch。
- Abducted（Medium）：Samba 打印子系统命令注入 / rclone / Samba wide links / systemd/Polkit；作为非 Web service-first 参考。

本轮候选排除/暂缓：
- Bedside：公开攻击链涉及容器 pivot，不符合当前不做容器/宿主机逃逸的约束。
- Altered：保留观察，当前公开路径的账户/密码攻击占比较高。
- Principal：JWT/SSH CA 值得关注，但本轮未取得足够完整的交叉攻击路径证据。
- Paperwork、Nineveh、Cronos、Delivery、Era、MonitorsThree：旧候选库已有记录，不重复计数。

新增组合设计：
- C95 Alert：Markdown Report / Admin Browser / Internal File Read。
- C96 Headless：Support Form / Blind XSS / Dashboard Command / Sudo Relative Path。
- C97 FriendZone：DNS AXFR / SMB / PHP Include / Python Module Hijack。
- C98 Instant：Android APK / Swagger API / Log Traversal / Backup。
- C99 BroScience：Double Decode LFI / PHP Deserialization / PostgreSQL / Certificate CN。
- C100 Imagery：Admin XSS / Log Traversal / Image Processing / Encrypted Backup。
- C101 Editorial：SSRF / Internal Flask API / Git History / GitPython。
- C102 Cohort：Full-read SSRF / Internal marimo / WebSocket / PackageKit TOCTOU。
- C103 MakeSense：WordPress Admin Bot / Stored XSS / Internal OCR Service。
- C104 Enigma：NFS / Mail / OpenSTAManager / OliveTin。
- C105 DevArea：Anonymous FTP / Java SOAP / XOP File Read / Hoverfly / SysWatch。
- C106 Abducted：Samba Printer / rclone / Wide Links / systemd。

本轮来源交叉核对包括 HTB 机器页面、0xdf、Ilias Georgopoulos、Peter Rakolcza、独立研究者的机器 Writeup。公开 Writeup 只用于研究候选，不等于在 TryToPwn Docker 中独立复现。

研究边界保持：一台 Lab 一台目标主机；允许多个服务、应用、VHost、内部 loopback 服务和多 Flag；不因技能重复淘汰；不考虑多机环境、容器逃逸或宿主机逃逸；不再主动研究通用开源漏洞应用。
## Round 18 — 2026-12-02

本轮从 VulnHub 完整 Linux Boot2Root 原题与社区 Writeup 中筛选，重点关注多服务发现、Web 与 SMB/FTP/LDAP/邮件关系、内部服务和多阶段权限链。通用开源漏洞应用不在本轮研究范围。

新增候选：
- Symfonos 1：SMB anonymous share → 凭据线索 → 隐藏 WordPress → Mail-Masta LFI → 邮件/账户恢复 → Web foothold。
- Symfonos 3：多层隐藏目录 → CGI-BIN Shellshock → Shell → FTP 流量/凭据线索 → 后续用户/Root 阶段（后半段需进一步核实）。
- Symfonos 4：PHP LFI → SSH auth.log poisoning → DB 凭据 → localhost Flask/jsonpickle 服务 → Root。
- Symfonos 5：PHP URL/file read → LDAP 凭据 → LDAP 用户枚举 → SSH → sudo dpkg。
- Digitalworld.local Joy：Anonymous FTP → ProFTPD mod_copy → Shell → 用户秘密/自定义 sudo 脚本；另有 SMB/HTTP/邮件服务。
- Digitalworld.local Development：HTTP 8080 隐藏页面/源码 → SiTeFiLo 文件披露 → restricted SSH shell → 用户切换 → sudo Vim/Nano。
- Prime: 1：WordPress/隐藏页面 → PHP Filter LFI → Web foothold → sudo AES 解密辅助程序。
- WestWild:1.1：SMB 凭据 → SSH → sudo ALL，保留为低优先级入门参考。

筛选/去重：
- Symfonos 2 保留参考但降低优先级，因公开路径依赖 FTP 口令暴力破解。
- Pumpkin Raising 的 GPG/谜题/密码猜测比重较高，不优先。
- DC-5、DC-7、DC-8、DC-9 与 Wordy 已在候选/现有记录中，不重复计数。
- Sunset 的匿名 FTP 有参考价值，但 sudo ed 较直接，低于 Joy/Development。
- 2Much 后续容器边界需审查，当前不优先。
- CyberSploit1、DriftingBlues6、Loly 主要依赖旧内核提权/密码破解，组合价值较低。

新增组合设计：
- C107 Symfonos 1：SMB Credential Discovery → Hidden WordPress → Mail-Masta LFI。
- C108 Symfonos 3：Shellshock CGI → FTP Traffic / Credential Discovery。
- C109 Symfonos 4：PHP LFI / SSH Log Poisoning → Localhost Flask Service。
- C110 Symfonos 5：File Read → LDAP Credentials → SSH → DPKG。
- C111 Joy：Anonymous FTP / ProFTPD mod_copy / Multi-Service Host。
- C112 Development：Hidden Web Pages / File Disclosure / Restricted SSH / User Pivot。
- C113 Prime: 1：WordPress LFI / PHP Filter / AES Helper via Sudo。

本轮参考 mzfr/vulnhub-writeups 中 Symfonos、DC、Joy、Development、Prime 等逐台 Writeup，并对照对应 VulnHub 原题页面。公开 Writeup 不是 TryToPwn Docker 独立复现；Symfonos 3 后半段与部分组件版本仍需进一步核对。

研究边界保持：一台 Lab 一台目标主机；同机允许多个服务、应用、VHost、loopback 服务和多个 Challenge/Flag；不因知识点重复而淘汰；不考虑多机、容器逃逸或宿主机逃逸；不再主动研究通用开源漏洞应用。
## Round 19 — 2026-12-02

继续从 A70xa/Vulnhub-Writeups 检查 VulnHub 完整 Linux VM，补充具有多 Web 服务、端口敲门、内部 API、目录服务和文件处理关系的原题。

新增候选：
- Hacker Kid：Apache XXE 文件读取 → Python/Tornado 第二 Web 应用 → SSTI → sys_ptrace capability/进程调试提权。
- Digitalworld.local Mercy：Tomcat 8080/SMB 线索 → port knocking → 隐藏 RIPS 0.53 → LFI 读取 Tomcat Manager 凭据 → WAR 上传 → 定时脚本。
- Nagini：HTTP/3 VHost → Joomla → internalResourceFetcher SSRF/Gopher → MySQL → Joomla 管理面/多 Flag。
- HackMePlease：SeedDMS 5.1.22 → settings.xml 配置泄露 → MySQL → 文档上传执行 → sudo。
- Dobby：隐藏目录/日志 → Brainfuck 博客线索 → WordPress 插件编辑 → SUID find/base32 → 用户切换。
- Digitalworld.local Torment：Anonymous FTP 备份 → IRC/ngIRCd 配置/频道凭据 → SSH → Apache 服务控制。

观察但不优先：
- HMS：FTP/7080 管理面/上传/SUID bash/Cron/sudo tar，链较直接。
- Corrosion：LFI/SSH log poisoning/用户拥有目录中的 SUID 工具源码覆盖，组合较单薄。
- SkyTower：SQLi/Squid/被过滤 SSH，适合代理边界但 Root 链较弱。
- Fawkes：自定义服务缓冲区溢出、SSH、多 Flag，偏二进制服务方向。
- Hackable II/III：FTP/Web 映射、port knocking 等入门服务参考，整体路径较直。

新增具体组合：
- C114 Hacker Kid：XXE File Read → Secondary Tornado App → SSTI。
- C115 Mercy：SMB/Port Knocking → RIPS LFI → Tomcat Manager。
- C116 Nagini：HTTP/3 VHost → Joomla → Internal Resource Fetcher → MySQL。
- C117 HackMePlease：SeedDMS → Configuration Disclosure → MySQL → Document Upload。
- C118 Torment：Anonymous FTP Backup → IRC Credential Exchange → SSH → Service Control。
- C119 Dobby：Hidden Blog / Encoded Clue / WordPress Plugin Execution / SUID。

新增组合模式分析：
- C120 外部共享/文件服务 → Web 应用发现（FriendZone、Symfonos 1、Joy、Torment）。
- C121 Web foothold → DB/配置 → localhost-only 内部服务（Interpreter、Symfonos 4、Enigma、DevArea、MakeSense）。
- C122 真实文件处理流水线（VariaType、PDF CTF、Imagery、ProStore）。
- C123 LDAP/邮件/数据库身份 → SSH/用户切换（Symfonos 5、Enigma、Photographer）。
- C124 管理员浏览器/后台任务 → 内部数据或执行边界（Alert、Headless、MakeSense、Imagery）。

组合关系分析原则：不因技术相似就机械合并；必须有真实业务、文件、凭据、数据流或信任关系。C120–C124 是设计模式，不是已批准的具体 Lab。

本轮继续遵循：单台目标主机；允许多服务、多应用、loopback 服务和多个 Challenge/Flag；不考虑多机、容器逃逸或宿主机逃逸；不再主动研究通用开源漏洞应用；本轮只研究，不启动制作。
## Round 20 — 2026-12-02

继续审查 A70xa/Vulnhub-Writeups 中尚未收录的完整 Linux VM，重点关注 TLS/证书工件、加密流量、代理访问边界和 Root 后台任务。

新增候选：
- Breach:1（Beginner–Intermediate）：员工门户/邮件线索 → Java KeyStore → TLS PCAP 解密 → Tomcat Manager 凭据/隐藏端点 → Java WAR 上传 → sudo tee 覆盖 Root 定时清理脚本。
- SkyTower（Intermediate）：Web SQLi → SSH 凭据 → SSH 外部过滤 → Squid Proxy → Shell 限制 → MySQL 用户凭据 → sudo cat/ls 受限读取。
- Aragog（Easy–Intermediate）：WordPress File Manager 插件 → MySQL 凭据/用户哈希 → 用户切换 → Root 备份 Cron。

本轮复核但不提升优先级：
- Digitalworld.local FALL：LFI 读取 SSH Key → SSH → sudo ALL，路径较短。
- Digitalworld.local SNAKEOIL：URL 参数命令注入 → SSH → sudo ALL，入口较直接。
- Corrosion：LFI/SSH log poisoning → SUID 工具目录替换，需核实父目录和 SUID 权限模型。
- HMS：匿名 FTP/7080 上传/SUID bash/Cron/tar，Web foothold 较直接。
- Fawkes：FTP/HTTP/自定义 TCP/缓冲区溢出/多 Flag，偏二进制服务方向。

新增组合设计：
- C125 Breach:1：Employee Portal / Keystore / TLS PCAP / Tomcat Manager。
- C126 SkyTower：SQLi / Squid Proxy / Filtered SSH / Restricted Shell。
- C127 Aragog：WordPress File Manager / Database / Backup Cron。
- C128 Encrypted Traffic Artifact → Hidden Management Interface：从真实 KeyStore/PCAP 恢复管理端点的设计模式。

本轮重要结论：Breach:1 适合 Beginner–Intermediate，不应只因包含多个步骤就评为 Hard；TLS 解密、流量分析、Tomcat 管理面和定时任务之间存在真实信息关系。C128 是模式参考，不是批准制作的具体 Lab。

本轮只研究完整 VulnHub VM，不搜索通用漏洞应用，不启动靶机制作。单目标主机、多服务、多 Challenge/Flag 的研究边界保持不变。
## Round 21 — 2026-12-02

继续审查 A70xa/Vulnhub-Writeups 中未进入候选库的 Linux VM，重点关注多端口 Web、数据库管理工具、LFI/日志处理和用户身份关系。

新增候选：
- Zico2（Intermediate）：多端口枚举 → phpLiteAdmin 默认管理凭据 → SQLite → view.php LFI → 利用数据库内容写入 PHP → Web Shell → WordPress 配置 SSH 凭据 → sudo tar/zip。
- Bellatrix（Medium）：源码提示隐藏页面 → LFI → SSH auth.log → 日志投毒 → 隐藏 Base64 目录/凭据 → 用户切换 → sudo Vim。

筛选/排除：
- Mr-Robot：WordPress 用户名/密码暴力破解为主要入口，不纳入优先队列。
- Brainpan1：主要是自定义 TCP 缓冲区溢出，Writeup 混有 Windows 调试与 Linux 实际目标，留作二进制服务参考。
- Hackable II：匿名 FTP 上传目录直接映射 Web，Shell 路径较直接，保留 Easy 入门参考。
- Hackable III：隐藏线索/SQLi/Steganography/Port Knocking 有价值，但最终依赖 LXD privileged container 提权，排除当前范围。
- DC6/DC9 已有候选记录；Aragog、Breach:1、SkyTower 已在 Round 20 收录，不重复添加。

新增组合：
- C129 Zico2：phpLiteAdmin / SQLite → LFI → WordPress Config → SSH。
- C130 Bellatrix：LFI → SSH auth.log Poisoning → Hidden Credentials → User Pivot。

本轮重点风险：Zico2 的 SQLite 数据内容与 LFI 执行关系需在原始 VM 中复核，不能只依据 Writeup 摘要；Bellatrix 需要确认 Apache/PHP 读取 auth.log 的真实权限，不得通过 Web 进程 Root 化来简化。

本轮只研究完整 VulnHub VM，不搜索通用漏洞应用，不启动靶机制作。单目标主机、多服务、多 Challenge/Flag 的研究边界保持不变。
## Round 22 — 2026-12-02

本轮从第二个独立社区仓库 saantiidp/vulnhub-machines-writeups 交叉检索完整 VulnHub 原题，避免依赖单一 Writeup 仓库。

新增候选：
- Matrix v2.0：多个 HTTPS 服务 → robots.txt/file_view.php LFI → Nginx Basic Auth 配置 → 隐藏站点/Steghide → ShellInABox Web Terminal → SUID morpheus。
- Matrix v3.0：多端口 Web/SSH → Matrix 隐藏路径/Brainfuck/Base64 → Basic Auth → 数据文件 → restricted bash → sudo cp SSH Key 用户切换 → 缺失 oracle 路径 sudo Root。
- Tr0ll：FTP anonymous PCAP → 流量/文件线索 → Web 隐藏目录/robots → SSH → 可写 Root Cron Python 脚本。
- Rickdiculously Easy：FTP anonymous Flag → HTTP/robots → Cockpit 9090 Flag → 非标准 SSH → safe 二进制/凭据 → 用户切换/Root。

筛选/排除：
- Matrix v1.0：静态 Python HTTP/Brainfuck/掩码猜测/restricted bash/sudo ALL，线索谜题较多、Root 阶段过于直接。
- Mr-Robot：WordPress 口令暴力破解为主要入口，不优先。
- Brainpan1：自定义 TCP 缓冲区溢出，保留未来二进制服务参考。
- Deathnote 1：WordPress/SSH 暴力破解占主导，不优先。
- Kioptrix：旧版 OpenSSL/Apache/Samba 历史漏洞组合，环境过旧，不优先 Docker 复刻。

新增组合：
- C131 Matrix v2.0：Hidden HTTPS File Viewer / Basic Auth / Web Terminal / SUID。
- C132 Tr0ll：FTP PCAP → Hidden Web Resource → SSH → Root Cron。
- C133 Rickdiculously Easy：Multi-Service / Multi-Flag Beginner Boot2Root。
- C134 Matrix v3.0：Multi-Port Web / Restricted Shell / SSH User Pivot。

重要说明：Matrix v2/v3 官方 VulnHub 条目 ID 尚未核对，候选库使用社区逐台 Writeup 链接作为来源，不猜测官方 URL。原题中的密码破解步骤需评估是否保留，避免暴力破解成为唯一推进方式。

本轮只研究完整 VulnHub VM，不搜索通用漏洞应用，不启动靶机制作。
## Research Priority Decision — 2026-12-02 (Effective Round 23)

用户明确调整研究来源优先级：**优先 HTB 与 OffSec Proving Grounds（尤其 OSCP 风格 PG Linux Machines）；VulnHub 可以继续研究，但不作为主要方向。** 原因是 VulnHub 原题对 TryToPwn 产品推广和品牌认知的支撑相对弱，更适合作为补充设计灵感。

执行规则：
- HTB Machines：主研究来源，覆盖 Easy–Insane，优先多服务、多应用、隐藏入口、真实组件与多阶段攻击链。
- OffSec PG：主研究来源，重点 Linux 单机与 OSCP 风格枚举、利用、凭据发现和权限提升过程。
- VulnHub：次要参考；只有具备独特服务组合、发现体验或教学价值时才深入研究。
- THM/其他社区：按完整单机体验和可验证攻击链择优补充。
- 不照搬原题专有内容；将公开攻击路径/设计理念转化为原创业务背景、服务关系和 Challenge/Flag 设计。
- 后续轮次优先扩充 HTB/PG，不再默认先找 VulnHub。

Round 18–22 的 VulnHub 候选和组合设计保留为历史资料，不删除。
## Round 23 — 2026-12-02: HTB/PG 全量候选基线与新一轮 HTB 深审

本轮根据用户要求，停止按零散机器小批次推进，先建立 HTB/PG Linux 主索引，再按难度、服务关系和产品价值推进逐台审查。

### HTB 覆盖盘点
- 数据源：momenbasel/htb-writeups 的 `0xdf-htb-machines.json` 社区索引快照。
- 数据集共 500 条机器记录，其中 Linux 340 条：Easy 107、Medium 125、Hard 75、Insane 33。
- 当前候选库中有 112 个 Linux 机器名称记录；其中 8 个与现有 Lab 重叠。
- AttackBoxModule main 的 `labs/` 目录中有 24 个同名 HTB Linux Lab。
- 以现有 Lab 优先标记后，104 台为候选库已有记录、212 台仍待逐台审查。
- 已新增 `docs/HTB_PG_LINUX_MASTER_INDEX.md`，记录 340 台 Linux 机器的难度、发布日期、索引标签、Writeup 和当前研究状态。
- 这 340 是一个公开社区索引快照，不是 HTB 官方完整机器总数；仍需继续补充未被该索引覆盖的机器。

### 本轮新增 HTB 候选
- Bamboo（Medium）：Squid Proxy → 内部 PaperCut NG → CVE-2023-27350 auth bypass → Print Scripting → Root 脚本。
- Conversor（Easy）：Flask Nmap XML/XSLT 转换 → `os.path.join` 任意写入/XSLT document 写入 → Cron → SQLite 凭据 → needrestart CVE-2024-48990。
- Soulmate（Easy）：PHP Dating Site + CrushFTP → 两个 auth bypass CVE → PHP 上传 → Erlang SSH 凭据/Console。
- Outbound（Easy）：Assume-breach Roundcube → CVE-2025-49113 反序列化 → 邮件凭据恢复 → `below` CVE-2025-27591。
- Artificial（Easy）：TensorFlow H5 模型反序列化 → DB/SSH → localhost Backrest → Restic 备份。
- Watcher（Medium）：Zabbix CVE-2024-22120 Blind SQLi → Admin/RCE → localhost TeamCity → Build Pipeline。
- Eureka（Hard）：Spring Boot Heapdump → SSH → Spring Cloud Gateway 凭据捕获 → Cron Bash Arithmetic Injection。
- Monitored（Medium）：SNMP → Nagios API Token → Nagios XI SQLi → Admin/Command → sudo。
- Surveillance（Medium）：Craft CMS Object Injection → DB backup → localhost ZoneMinder → sudo/命令注入。
- Skyfall（Insane）：Nginx/Flask parser differential → MinIO → Vault token → Vault/SSH → FUSE。
- Ouija（Insane）：HTTP Request Smuggling → HAProxy 内部 Dev Site/Gitea API → Hash Extension → SSH → 自定义 PHP C module Integer Overflow。
- EvilCUPS（Medium）：CUPS/IPP 多 CVE → cupsd RCE → Print Job/PDF 凭据。
- Strutted（Medium）：Apache Struts CVE-2024-53677 上传 → Tomcat 凭据 → tcpdump sudo。
- Blurry（Medium）：ClearML 漏洞 → ML Model Pipeline → 恶意模型执行。

### 本轮暂缓/排除
- Forgotten：共享目录写 SUID 跨容器/宿主机边界，排除当前范围。
- Planning：Grafana 容器到宿主机的凭据 pivot，待明确边界后再决定。
- CodeTwo、Build、Dump、Store、Checker、BigBang、FormulaX 等进入下一批审查。

### PG / OSCP 覆盖盘点
- TheNorthernLights/ProvingGrounds-Walkthroughs 有 115 个机器目录；之前 108 个名称已在候选库出现，本轮补查 7 个剩余 Linux README。
- BossPlayersCTF：隐藏 Base64 endpoint → command injection → SUID find；P3。
- DepthB2R：JSP 直接 RCE → sudo ALL；排除优先队列。
- Five86.2：WordPress brute force → plugin RCE → PwnKit；P3。
- Geisha：Web passwd/shadow disclosure → SSH brute force → SUID base32；P3。
- Ha-natraj：已确认 LFI，但公开 README 未给出完整后续链；暂缓。
- KeyVault：default creds → 参数信息泄露 → SSH；P3。
- PyExp：MySQL brute force → Fernet 凭据 → SSH → editable sudo Python；P3。
- 另检查 adarsh-hue799/pgplay-oscp-writeups：17 台 PG Play 机器均注明源自 VulnHub VM 并由 PG Play 托管；新增补充参考 Katana、TRE:1、Blogger-1、JIS-CTF、Funbox: Rookie、EvilBox:1。TRE:1 的 Adminer/MantisBT/DB/SSH/Cron 链最值得继续研究。
- PG Play 的 VulnHub-origin 机器标记为平台补充参考，不与 OffSec 原创/PG Practice 候选混为一类。

### 新增组合设计
- C135 Bamboo：Squid Proxy → Internal PaperCut → Print Scripting。
- C136 Conversor：Flask XML Converter → XSLT/Arbitrary Write → Cron。
- C137 Soulmate：PHP Dating Site → CrushFTP → Erlang SSH。
- C138 Outbound：Roundcube Assume Breach → Deserialization → Mail Credential Pivot。
- C139 Artificial：TensorFlow Model Upload → Local Backrest → Restic。
- C140 Watcher：Zabbix Blind SQLi → TeamCity Build Pipeline。
- C141 Eureka：Spring Boot Heapdump → Spring Cloud Gateway → Cron。
- C142 Monitored：SNMP → Nagios API → SQLi → Command。
- C143 Surveillance：Craft CMS → DB Backup → Local ZoneMinder。
- C144 Skyfall：Nginx/Flask → MinIO → Vault → FUSE。
- C145 Ouija：Request Smuggling → HAProxy/Gitea API → PHP C Module。
- C146 EvilCUPS：CUPS/IPP → Print Job Artifact。
- C147 Strutted：Struts Upload → Tomcat Config → tcpdump。
- C148 Blurry：ClearML → ML Model Pipeline。

本轮引用的主要 HTB Writeups：Bamboo、Conversor、Soulmate、Outbound、Artificial、Watcher、Eureka、Planning、Blurry、Monitored、Forgotten、Strutted、EvilCUPS、Surveillance、Skyfall、Ouija。公开 Writeup 只用于候选研究，仍需逐台核对原题镜像、组件版本、单机 Docker 适配和安全边界。

研究边界保持：HTB 与 OffSec PG 为主要来源；VulnHub 为辅助；PG Play 若来源于 VulnHub 要标注原始来源；一台 Lab 一台目标主机；允许多服务、多应用、loopback 服务和多个 Challenge/Flag；不因知识点重复淘汰；不考虑容器/宿主机逃逸；不再主动研究通用开源漏洞应用。

## Round 12 — 2026-12-04 — HTB HackNet 选型与复现研究

本轮从既有候选库选定 HackNet。Perfection PR #194 已合并 main，完整攻击链 E2E 与 GHCR 发布均通过；HackNet 作为下一台单机 Lab 建立分支 `lab/htb-hacknet`。

### 已核实的原题证据

- 主参考：[0xdf — HTB HackNet](https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html)；官方机器页：[HTB HackNet](https://www.hackthebox.com/machines/hacknet)。
- 原题为 Debian 12 Linux 主机，公开证据显示 Nginx 1.22.1、OpenSSH 9.2p1 Debian-2+deb12u7、Gunicorn 22.0.0。Django、Python 和 MySQL Server 的精确版本未在该 Writeup 中披露，不得猜测或冒称已锁定。
- Django 项目使用 `django.db.backends.mysql`，数据库为 `hacknet`，通过 localhost:3306 连接；同目录的 `db.sqlite3` 为 0 字节文件，不是活跃数据库。复现不得将真实 SQL 行为替换为 SQLite。
- `likes()` 从 `post.likes.all()` 构造用户列表，将 `user.username` 拼入 HTML 字符串，再调用 Django `engine.from_string()`。这是实际 Django Template SSTI/对象属性读取，不是 Jinja2，也不是直接 XSS 或模拟回显。
- `explore` 使用 `cache_page(60)`；缓存后端为 Django `FileBasedCache`，位置 `/var/tmp/django_cache`，TTL 60 秒、MAX_ENTRIES 1000。目录权限为 0777，缓存文件为 0600，进程由 sandy 身份运行。mikey 可通过可写父目录替换缓存文件，下一次缓存读取触发真实 Pickle 反序列化，执行身份为 sandy。
- GPG 证据：sandy 持有受口令保护的 RSA 1024 私钥与三个 GPG 加密 SQL 备份；离线恢复私钥口令后解密并比较历史备份，可找到数据库 root 密码；该密码复用于 Linux root。
- Flag 边界只有两处：`/home/mikey/user.txt` 与 `/root/root.txt`。sandy 是中间执行身份，不新增第三枚 Flag。

### 源码可用性与未确定项

- 本轮未找到 HackNet 原始 Django 应用的完整公开源码仓库。0xdf 公开了漏洞函数、settings 配置和关键运行证据，但不是完整项目源码。
- Django、Python 与 MySQL Server 精确版本未知。实现必须在 `source-lock.json` 区分“原题观察值”和“本项目为兼容性选择的固定版本”，不得将后者描述成原题版本。
- 正常业务页面按公开页面/路由证据重建；不宣称像素级原版，也不把自编普通业务代码冒充上游源码。
- MySQL 数据库必须是真实 MySQL-compatible 服务；若使用 MariaDB，明确记录其兼容性偏差，不能写成原题已确认 MariaDB。
- 单容器中运行 Nginx、Gunicorn/Django、数据库、OpenSSH、cron 和 GPG。数据库只监听 loopback；玩家网络只开放原题的 HTTP/SSH 服务。镜像体积、内存、PID、启动时间必须由最终 CI 实测，当前没有虚构估值。

### 实施边界与验收

- 保留用户名写入 Django 模板源码、QuerySet 数据读取、真实 MySQL 数据、真实 FileBasedCache/Pickle、真实 GPG 私钥与加密 SQL 备份的机制。
- 使用 TryToPwn 自有测试域名 `hacknet.trytopwn.test`，玩家需按题面说明配置 hosts；不在题面使用 HTB 的 `.htb` 域名。
- 两个复用同一镜像的 Challenge：Web Security 题取得 mikey User Flag；Linux Privilege Escalation 题复用 User Flag 并取得 Root Flag。最终映射在业务实现和阶段 E2E 完成后定稿。
- 独立非特权攻击端必须真实完成 HTTP SSTI、SSH mikey、缓存 Pickle 反序列化到 sandy、GPG 私钥离线口令恢复、SQL 备份差异分析和 root SSH/Flag 读取；不得使用 docker exec、目标文件挂载或直接读数据库/Flag。
- 不涉及 Worker 部署、容器逃逸、第二目标容器或额外服务伪装。

本轮来源：
- https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html
- https://www.hackthebox.com/machines/hacknet
- https://docs.djangoproject.com/en/5.2/topics/cache/
- https://docs.djangoproject.com/en/5.2/ref/templates/api/


## Round 12 implementation update — 2026-12-04 — HTB HackNet engineering verification

HackNet 的单容器 Debian 12 实现已通过工程与正常业务 CI。最新工作流 [#47214821923](https://github.com/10010100111000/AttackBoxModule/actions/runs/47214821923) 在 commit `7fecc4383ecb5af6907174db972cfb4701fcf9e7` 通过：

- Flag Manifest 与两个 Challenge 答案同步、实际 User/Root Flag 内容与文件权限校验；
- 单一 Debian 12 镜像构建，MariaDB 10.11.19 初始化，Django 4.2.16 migrations；
- MariaDB service-root 与 Sandy SSH 密码按实例生成；应用 DB 密码、25 个账户密码、Mikey SSH 密码、Linux root 密码及 GPG passphrase 恢复为公开 Writeup 中的原始值。
- Nginx 1.22.1、Gunicorn 22.0.0、OpenSSH 9.2p1 Debian-2+deb12u10 启动和 healthcheck；
- 真实 Django admin 静态资源、jQuery 3.7.1 本地资源、Django 默认 404；
- 注册、登录/登出、资料修改、空 multipart 图片字段、真实 ImageField/Pillow 图片上传、发帖、搜索可见性、联系人请求/接受、非联系人评论/私信限制、点赞/取消点赞、Explore；
- 种子关系：25 个初始用户 ID 2–26，第一个玩家 ID 27；Post #10 与 Post #14 的点赞用户集合匹配公开 Writeup；Mikey 通过其他帖子的点赞枚举发现，不在 Post #10 的初始点赞列表；
- 完整业务数据库克隆为临时归档库，创建 46 条基线消息、47–52 号凭据对话和 53 号后续消息；三份全 Schema SQL dump 使用真实 GPG 加密并在启动时自检解密；
- Mikey 可读 Django source/settings 并使用原始 DB 密码连接本机 hacknet 数据库；sudo client 与 `.sudo_as_admin_successful` 存在但 Mikey 无权限；Mikey/Sandy 文件权限、缓存目录/文件权限、Sandy GPG key、原始 root 凭据只在 backup02 出现、容器重启与健康恢复。

实测镜像 **392,610,759 bytes（约 374.4 MiB）**；首次运行 **206.3 MiB / 30 PIDs**，重启后 **180.9 MiB / 27 PIDs**。配置和版本选择继续以 `labs/hacknet/source-lock.json` 为准。

**验收边界：** 当前 CI 只验证工程、正常业务、Flag/Challenge 同步、权限、缓存/备份/GPG key 关键路径和重启；按项目规则不在 CI 执行完整攻击链。SSTI→mikey SSH→FileBasedCache/Pickle→Sandy SSH→GPG/SQL diff→Linux root 的完整玩家侧路径仍待人工逐阶段验证，因此 HackNet 仍为 `implementation_in_progress`，不能合并或发布为完成状态。

## Round 13 — 2026-12-05 — HTB CodePartTwo selection and implementation

用户确认选择 HTB CodePartTwo（Linux / Easy）作为下一台独立 Lab；开发分支为 `lab/htb-codeparttwo`。本轮不是新增候选批量扩展，而是用户对单一目标的明确批准。详细来源、版本、原题业务边界与未决项记录于 [HTB_CODEPARTTWO_SELECTION_PLAN.md](research/HTB_CODEPARTTWO_SELECTION_PLAN.md)。

### 已核实的技术方向

- Web：真实 Flask 应用、SQLite、js2py 0.74；CVE-2024-28397 是实际 JavaScript/Python bridge 沙箱逃逸。
- User：SQLite 中的 MD5 用户 verifier，恢复 Marco 凭据后使用真实 OpenSSH。
- Root：sudo 允许执行真实 NPBackup 3.0.1；配置文件为 root:marco、0664，默认备份路径为 `/home/app/app/`，最小备份间隔为 1440 分钟。通过修改真实 `repos.default.backup_opts.paths` 并使用 `--backup --force` 创建 Root 快照，再用 `--dump /root/root.txt` 读取。
- 三个 Flag 阶段：Web（TryToPwn 新增的 app 身份检查点，不冒称原题 Flag）、User（原题用户边界）、Root（原题 Root 文件边界）。Challenge 渐进复用前置 Flag。
- 原题公开配置中的 `repo_uri` 为加密值，真实后端无法从公开材料确认。单容器复现采用真实本地 Restic repository，作为明确记录的存储后端适配，不模拟 NPBackup。

### 当前状态

已建立分支、研究计划、source lock、真实 Flask/SQLite 应用、多阶段 Focal Dockerfile、NPBackup/Restic 集成、三枚版本化 Flag、三份渐进式 Challenge 与独立业务/玩家 E2E。**实现完成；独立业务、重启持久化、权限边界、完整 Web→User→Root 玩家路径和题解同步均已通过**（完整 E2E：[CI #47489640731](https://github.com/10010100111000/AttackBoxModule/actions/runs/47489640731)）。PR #226 已合并；Lab 镜像构建、CodePartTwo 业务/E2E、Web curriculum、题解一致性及其他受影响工作流均已通过，GHCR 镜像已发布。镜像 96,164,930 bytes，运行样本 64.93 MiB / 6 PIDs。本轮不涉及 Worker 部署、容器逃逸或额外目标容器。


## Round 14 — 2026-12-05 — HTTP Header Security Lab 真实漏洞研究计划

用户确认开展 HTTP Request Header Security 综合靶机研究。研究计划与候选证据已保存至 [HTTP_HEADER_SECURITY_LAB_PLAN.md](research/HTTP_HEADER_SECURITY_LAB_PLAN.md)。

本轮确定的方向：
- 不使用 bWAPP、Mutillidae 等专门教学靶场作为主体；以真实 Bug Bounty 披露、CVE、安全公告、公开源码和修复提交为选题依据。
- 优先研究 Concrete CMS、RubyGems.org、Discourse、Weblate；扩展线索包括 CKAN/catalog.data.gov、WordPress.com、Slack 文件服务、Basecamp 2、HackerOne 缓存案例及 UPchieve CORS 案例。
- 一个真实应用可承载多个独立漏洞、多个 Challenge 和多个 Flag；Flag 数量按真实业务利用阶段决定。
- 原始产品闭源或无法合理部署时，允许选择业务形态相近的开源应用还原真实漏洞机制；必须记录原始事件与替代实现的差异，不冒称原产品源码复现。
- 单 Docker 镜像、单 Docker 容器；允许容器内运行多个 Web 项目并通过不同端口暴露；不使用 Docker Compose。
- 保留真实 Nginx 代理与缓存配置攻击面，不制作 Nginx 自身 CVE 靶场。
- 本轮只保存研究计划，不启动具体 Lab 实现；候选版本、源码差异和漏洞利用仍需逐项核验。


## Round 15 — 2026-12-05 — Concrete CMS 源码交叉审计与请求头候选扩展

本轮对真实 H1 报告、受影响历史版本和官方修复代码做了交叉检查。研究计划已扩展：[HTTP_HEADER_SECURITY_LAB_PLAN.md](research/HTTP_HEADER_SECURITY_LAB_PLAN.md)。

### 1. Concrete CMS：8.5.4 成为第一优先级候选

已确认 Host Header 密码重置的源码路径：
- `forgot_password()` 位于 `concrete/authentication/concrete/controller.php`；
- `View::url()` 经 `URL::to()` 生成绝对 URL；
- `concrete/src/Url/Resolver/CanonicalUrlResolver.php` 在没有 Canonical URL 时回退到当前 Request 的 `getHost()`；
- 8.5.4 源码注释明确警告 fallback 有风险，建议设置 canonical URL。
- 因此 H1 #226659 可按相同根因在 8.5.4 上做配置依赖型复现；报告本身未给出可确认的 8.5.4 版本，最终需人工复现并记录配置前提。
- H1 #59666 为 Informative，#301592 为 Duplicate，不当作独立漏洞累计。

8.5.4 与 8.5.7 的源码对比确认了多个真实安全修复：
- Group bulk update：8.5.7 增加 `canAddTreeSubNode()` 权限检查，对应 CVE-2021-22966 / H1 #1362747。
- Conversation attachment：CVE-2021-22967 / H1 #869612，权限路径待继续定位。
- Remote file import：8.5.7 在下载写入临时目录前检查扩展名（CVE-2021-22968 / H1 #1350444）；拒绝非公网 IP（CVE-2021-22970 / H1 #1364797）；DNS 验证后通过 `CURLOPT_RESOLVE` 固定 IP（CVE-2021-22969 / H1 #1369312）。
- Block template：8.5.7 的 `Block::updateBlockInformation()` 限制模板文件名字符，对应 CVE-2021-40097 / H1 #1102067。
- Local Storage：8.5.7 的 `LocalConfiguration::validateRequest()` 明确拒绝 `phar:` scheme，对应 CVE-2021-40102 / H1 #921288。
- Calendar event：8.5.7 的 `Dialog\\Event\\Edit::addEvent()` 增加 `validateAction()`，对应 CVE-2021-40108 / H1 #1102018。
- 其他可继续研究的同产品 CVE：CVE-2021-40101 (#1065577)、CVE-2021-22951 (#1102014)、CVE-2021-40107 (#1102020)。

**版本判断：** 8.5.4 是当前最有价值的候选交集：多个报告直接使用 8.5.4，且多个 8.5.6/8.5.7 安全修复所覆盖的旧版本范围包含它。还不能把整张 CVE 表视为已复现；每条路径仍需逐项确认前置权限、初始化和真实利用。

### 2. Discourse：XFH XSS 有精确修复提交

- H1 #394016：`X-Forwarded-Host` 影响特殊字体资源 URL，并与缓存组合形成 XSS。
- 已找到源码修复提交 [71b65be6](https://github.com/discourse/discourse/commit/71b65be6f6e0a289dffce3f7d02df819d9482cc3)，将主机来源改为站点配置的 `Discourse.base_url_no_prefix`。
- H1 #260697 是 Cloudflare 静态缓存导致 CSRF Token 泄露/账号接管的配置依赖事件；与 #394016 是否能在同一 Discourse 版本复现尚未确认。
- #228377 远程图片 SSRF、#242765 邀请 Token 账号接管、#333507 Stored XSS 继续作为候选，不能在没有版本交集证据前组合。

### 3. WordPress：一个版本可同时研究 Origin 和 Method Override

- H1 #591302：WordPress.com WP-JSON 的 Origin 回显响应被边缘缓存错误共享，导致跨来源 CORS 失败。原问题属于 WordPress.com CDN 缓存行为，不是普通 WordPress 核心 CVE。
- WordPress 5.2.1 的 `rest_send_cors_headers()` 确实回显 Origin、设置 `Access-Control-Allow-Credentials: true` 和 `Vary: Origin`。本地复现必须用真实代理缓存错误处理 Vary，明确标注这是边缘缓存配置复现。
- 同一版本的 `WP_REST_Server` 支持 `HTTP_X_HTTP_METHOD_OVERRIDE`；REST 路由支持 HEAD 处理并可返回空响应。可用 Nginx 缓存键未区分 override header / method 的配置，重建 Mozilla Add-ons #2860983 与 GitLab #1160407 的同类缓存污染机制。它是基于真实 WordPress 源码的替代实现，不是原始 Mozilla/GitLab 资产复现。

### 4. 其他真实候选与排除判断

- RubyGems.org H1 #2627221：`Forwarded: host=` 重定向问题；修复提交 [e50cfbe](https://github.com/rubygems/rubygems.org/commit/e50cfbe2d08007b1bdee00ce51105284ab4624ce) 在部署 Nginx 配置中清除 `Forwarded` 与 `X-Forwarded-Host`。这是代理配置漏洞。
- Weblate H1 #4059744：DRF 默认 throttle identity 使用可受 XFF 影响的客户端识别；当前源码显式用 `REMOTE_ADDR`。H1 #296632 是旧 Docker 部署中的审计 IP 伪造，报告没有证明 UA XSS。
- Nextcloud H1 #146278 / CVE-2016-9459：Host 写入应用日志，管理员下载日志后打开可触发 HTML 注入；另外 #736867 / CVE-2020-8138 与 #1702864 是 SSRF IP 过滤绕过。不同年代版本暂不组合。
- GoAccess CVE-2026-54715：User-Agent 日志解析越界写，1.10.2 受影响、1.11 修复。属于请求头进入日志分析器的二次处理风险，主要是 DoS，不作为主要 Flag 链。
- Wordfence H1 #476526 提及 User-Agent / Referer XSS，但目前可访问的 IPTraf.php 镜像使用 `wp_kses($v['UA'], array())`；精确受影响插件版本未找到，暂不计入确认漏洞。
- express-useragent H1 #362702 的 Resolution 为 Informative；#130951 Referer XSS 也为 Informative，均不计入确认漏洞。

### 5. 本轮选型结论

- 第一优先级：Concrete CMS 8.5.4，先验证 Host ATO → Editor/Admin 权限 → 远程文件导入/SSRF/RCE 等真实链路，并决定同一镜像中的独立 Challenge/Flag。
- 第二优先级：WordPress 5.2.1 + Nginx Proxy Cache，验证 Origin/Vary 与 X-HTTP-Method-Override/HEAD 两种真实缓存处理差异。
- 第三优先级：Discourse 历史版本，确认 #260697 与 #394016 的版本交集。
- Weblate、RubyGems、Nextcloud、GoAccess 作为补充候选。
- 不设应用数量目标；优先选覆盖率高且业务真实的最小项目集合。本轮仍只做研究，不启动 Lab 实现。


## Round 16 — 2026-12-05 — 开源 SaaS 主应用重新筛选：Nextcloud 25.0.4 版本交集

用户明确认为从零手写 SaaS 不划算，要求优先寻找真实开源业务项目并允许必要修改。本轮将策略调整为：先选成熟开源业务应用，保留真实业务和漏洞代码；只有缺少的场景才寻找其他真实开源项目或做有证据的最小适配，不从零写 SaaS。

研究计划已更新：[HTTP_HEADER_SECURITY_LAB_PLAN.md](research/HTTP_HEADER_SECURITY_LAB_PLAN.md)。

### Nextcloud 25.0.4：新增第一优先级 SaaS 候选

项目：[nextcloud/server](https://github.com/nextcloud/server)。官方产品包含 Files、Talk、Groupware、Office、Deck 等协作业务；官方 Docker 镜像默认支持 SQLite，单容器部署可行。

已核实同一版本 25.0.4 同时落在两个真实 Header/认证漏洞的受影响范围：

1. [H1 #2230915 / CVE-2023-49792](https://hackerone.com/reports/2230915)：可信反向代理场景下，`X-Forwarded-For` 链解析顺序不正确，攻击者可影响 Nextcloud 识别的客户端 IP，绕过登录暴力破解保护。CVE 受影响范围包含 Nextcloud 25.0.0 至 25.0.13.3；修复 PR [#41526](https://github.com/nextcloud/server/pull/41526) 反向遍历 forwarded header 与 IP 列表，并跳过可信代理。已检查 25.0.4 的 `lib/private/AppFramework/Http/Request.php::getRemoteAddress()`，确认旧实现从左侧读取首个有效 IP。
2. [H1 #1879549 / CVE-2023-32319](https://hackerone.com/reports/1879549)：WebDAV `Authorization: Basic` 认证在用户名登录分支没有登记失败尝试，允许针对该入口进行无预期限速的密码尝试。该问题在 Nextcloud 25.0.5 修复，故 25.0.4 仍受影响。已检查 25.0.4 的 `lib/private/User/Session.php::logClientIn()`：用户名（非邮箱）登录失败时提前返回，没有调用 `registerAttempt()`；修复 PR [#37227](https://github.com/nextcloud/server/pull/37227) 增加统一 `handleLoginFailed()`。
3. **版本交集确认：** 25.0.4 同时早于两个修复版本，因此可以在一个 Nextcloud 25.0.4 实例中研究两个独立真实漏洞。仍需隔离环境人工复现完整业务路径。
4. 历史 Host 案例：[H1 #146278 / CVE-2016-9459](https://hackerone.com/reports/146278) 是 Host 值进入日志后，日志下载响应的 MIME 类型处理不当导致特定浏览器 HTML 注入；影响 Nextcloud 9.0.52 之前版本，修复提交 [94975af6](https://github.com/nextcloud/server/commit/94975af6db1551c2d23136c2ea22866a5b416070) 将日志下载 Content-Type 设为 `application/octet-stream`。**它不是 Nextcloud 25.0.4 的原生漏洞，不能混算。**
5. [H1 #429747](https://hackerone.com/reports/429747) 的资产是 `help.nextcloud.com`，不是 `nextcloud/server` 源码。该报告的 X-Forwarded-Host cache poisoning 不能算成 Nextcloud Server 核心漏洞。
6. 单容器依据：Nextcloud 官方 Docker 镜像默认支持 SQLite。若复现 XFF 可信代理问题，可在同一个镜像/容器中将真实 Nginx 作为入口进程，代理到 Nextcloud 服务；仍遵守单镜像、单容器、不用 Compose。

### 策略与候选排序调整

- 不再把从零手写 SaaS 作为默认方案。
- 优先评估 Nextcloud 25.0.4（两个 Header CVE 同版本交集）和 Concrete CMS 8.5.4（较多真实业务漏洞组合）。
- Discourse、WordPress + Nginx Cache 作为补充，只有在真实漏洞覆盖有明显增益时才加入。
- 目标是最小真实项目集合，不追求项目数量或技术栈数量。
- 本轮只做源码/版本研究与计划更新，没有开始 Lab 实现。


## Round 17 — 2026-12-05 — 决定采用单一自研 SaaS 承载大量真实 Header 漏洞机制

用户明确反馈：仅靠 Nextcloud 两个漏洞远远不够；若自研业务更高效，可以由助手编写代码。方向调整如下：

### 决策

- 不再以部署 Nextcloud、Concrete CMS、Discourse、WordPress、Weblate 等多套完整应用作为默认方案。
- 改为一个**完整的模块化 SaaS（Modular Monolith）**，使用成熟开源 SaaS Starter 作为骨架，由我们实现业务模块和真实漏洞机制。
- 这不是 bWAPP 式漏洞演示站：页面、路由、用户、租户、权限、邮件、文件、项目、API、Webhook、审计和管理后台均须构成正常业务流程。
- 每个正式漏洞机制都必须追溯真实 HackerOne/CVE/安全公告/修复提交。若原产品不直接运行在最终靶机中，应明确标注为“真实漏洞机制复现”，不可冒称原产品源码复现或原产品 CVE。
- 研究目标先建立至少 30 个真实报告驱动的候选场景；最终纳入数量以证据、可复现性和业务完整性为准，不为凑数虚构漏洞。

### 开源骨架初筛

1. **[nextjs/saas-starter](https://github.com/nextjs/saas-starter)**：MIT License。README 说明其包含 Next.js、TypeScript、Drizzle、shadcn/ui、用户/团队 CRUD、Owner/Member RBAC、JWT Cookie 登录、Activity Log。package.json 当前使用 PostgreSQL 与 postgres 驱动；需评估 SQLite 适配、稳定版本固定、移除不需要的 Stripe 等依赖后再决定 fork。
2. **[boxyhq/saas-starter-kit](https://github.com/boxyhq/saas-starter-kit)**：Apache-2.0。包含 SAML SSO、Svix Webhook、Retraced Audit Log 等企业功能，但集成依赖较多，优先参考业务模式，不默认整套引入。
3. **[ixartz/SaaS-Boilerplate](https://github.com/ixartz/SaaS-Boilerplate)**：MIT，包含多租户、角色权限、日志、测试等；当前 package 依赖 Clerk，且 Node >=24、PGlite 等需评估是否适合完全自托管的单容器。
4. 目前暂定以 nextjs/saas-starter 为首选轻量骨架候选，尚未 fork、尚未创建业务代码；在锁定之前需完成版本/依赖/许可证审查。

### SaaS 业务模块

- Account & Identity：注册、登录、密码重置、邮箱验证、会话、邀请、SSO/OAuth。
- Organizations & Members：组织/Workspace、多租户、成员、角色、权限。
- Projects & Tasks：项目、任务、评论、附件、活动流。
- Files & Sharing：文件上传/下载/预览、版本、分享链接、外部导入。
- API & Integrations：REST API、API Token、Webhook、回调、集成。
- Notifications & Mail：邀请、重置、项目通知、邮件模板、站内通知。
- Admin & Audit：管理员后台、登录历史、审计日志、API 使用记录。
- Gateway & Cache：真实反向代理、Host 路由、缓存、HTTP/1.1 与 HTTP/2 入口。

### 覆盖方向

候选至少覆盖 Host/Authority、Forwarded/X-Forwarded-*、客户端 IP 信任、Origin/CORS/Referer/Sec-Fetch、缓存键/Vary/Cache Deception、Method/Path Override、User-Agent/Referer/XFF/Host 日志与输出注入、CRLF、HTTP/1.1/HTTP/2 解析差异、Request Smuggling 等。具体场景逐一配对真实公开报告和修复证据。

### 部署原则

- 一个 Docker 镜像、一个 Docker 容器，不用 Docker Compose。
- 默认一个 SaaS 应用 + 一个真实 Nginx Gateway/Proxy Cache + SQLite/本地文件存储。
- 若 HTTP desync 场景需要其他真实代理/后端，可在同容器内加真实组件，但不增加整套业务应用，也不编写模拟协议解析器。
- 不依赖外部托管数据库、身份、邮件或缓存服务完成玩家流程。

### 下一阶段

1. 继续收集与筛选真实报告，建立至少 30 个候选场景的证据矩阵。
2. 对 nextjs/saas-starter 等骨架进行依赖与自托管适配审查。
3. 完成 SaaS IA、数据模型、业务流程和 Header 漏洞映射。
4. 再创建 Lab 代码；先实现完整正常业务，再逐项实现报告驱动的漏洞机制。


## Round 18 — 2026-12-05 — 确定自研轻量教学型 HeaderLab

用户最终明确选择“手搓”，并要求实现简单、直接、用于教学的漏洞场景。由此撤销上一轮“完整商业 SaaS + 30+ 候选”的过度设计，确定：

### 项目定位

- 自研一个轻量教学型企业管理应用，暂定名 **HeaderLab**。
- 不做商业 SaaS，不做 bWAPP 式漏洞分类菜单，也不继续拼接 Nextcloud / RuoYi / Concrete CMS 等完整产品。
- 业务只保留学习所需的真实流程：登录/密码重置、团队/角色、项目/任务、文件分享、API/Webhook、通知、登录和操作审计。
- 漏洞由我们直接编写，保持简单、清楚、可观察；每个正式场景仍尽量对应真实公开报告/CVE/修复提交。替代实现明确标注为“真实漏洞机制复现”，不冒称原产品 CVE。

### 第一版技术栈方向

- Node.js 26 LTS。
- Express 5。
- EJS 服务端模板，避免独立 React/Vue 前端和复杂构建链。
- better-sqlite3 + SQLite。
- Nginx 作为真实反向代理、缓存和协议入口。
- Bootstrap/Tabler 风格本地 UI。
- 一个 Docker 镜像、一个 Docker 容器，不使用 Docker Compose。
- Node 26 已进入 LTS；Express 5 支持 Node 18+；better-sqlite3 当前版本提供 Node 26 预构建。参考 Node.js Release Schedule、Express Version Support、better-sqlite3 Releases。

### 教学场景规模

- 第一批目标 20–30 个简单、直接的基础场景。
- 后续扩展到 30+；协议层 Request Smuggling/HTTP/2 解析差异放到进阶阶段。
- 候选方向包括 Host/Authority、Forwarded/X-Forwarded-*、XFF/IP 限流、Origin/CORS/Referer、缓存/Vary、Method/Path Override、User-Agent/Referer/Host 日志 XSS、CRLF/响应头注入。
- 每个正式场景必须有真实公开事件或可信研究依据；没有可靠依据的只作为补充练习，不计入正式漏洞覆盖。

### 已更新的执行顺序

1. 从现有研究材料筛选 20–30 个简单、明确的真实机制场景。
2. 搭建 HeaderLab 正常业务和基础 UI。
3. 使用真实 Nginx 入口。
4. 按 Host → Forwarded/IP → Origin/CORS → Cache → Method/Path → Audit 的顺序植入。
5. 最后再处理真实 HTTP/2 / Request Smuggling 组件。
6. 对每个场景验证正常业务、真实请求/响应、Flag、重置和容器构建。

研究计划已改为 HeaderLab 自研教学应用路线；原先对 Nextcloud、Concrete CMS、Discourse、WordPress、Weblate、RubyGems 的研究保留为漏洞来源材料，不再作为最终运行时项目。


## Round 19 — 2026-12-05 — 将 HeaderLab 技术栈进一步简化为 Node 原生模块

在确定教学应用应“简单、直接”后，进一步去掉 Express/EJS/ORM 等非必要层，避免框架把请求头处理过程藏起来，也避免依赖安装和前端构建链。

第一版改为：
- Node.js 26 LTS。
- Node 原生 `node:http`：直接处理 HTTP 请求、头部、路由与响应。
- Node 原生 `node:sqlite`：单文件数据库，不引入外部数据库和 ORM；API 在 Node 26 为 Release Candidate，需固定 Node 26 小版本并在 CI 验证基础 API。
- 原生服务端 HTML 模板函数 + 本地 CSS。
- Nginx 作为真实反向代理和缓存入口。
- 一个 Docker 镜像、一个 Docker 容器，不使用 Compose；应用依赖尽量为零。

这样 HeaderLab 的漏洞代码可以直接展示“请求头 → 业务判断 → 响应/数据库/日志”的完整数据流，适合教学。


## Round 20 — 2026-12-05 — HeaderLab 采用原生 HTTP + 单一 SQLite 驱动

进一步避免使用 Node 内置 SQLite 的 Release Candidate API。最终第一版技术栈收敛为：
- Node.js 26 LTS。
- Node 原生 `node:http`：不引入 Express/NestJS，直接展示请求头处理和路由逻辑。
- `better-sqlite3`：唯一运行时数据库依赖，使用固定支持 Node 26 的版本；不引入 ORM 或独立数据库服务。
- 原生 HTML 模板函数 + 本地 CSS，不使用独立前端构建链。
- Nginx 作为真实代理和缓存入口。
- 单镜像、单容器、无 Compose。

该方案比 Express/EJS + ORM 更直接，同时避免在教学靶机里依赖 Node 内置 SQLite 的 Release Candidate API。
