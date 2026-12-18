# main 分支靶机清单

> 本文仅作为阅读入口；机器状态、CI 工作流、运行证据、提交 SHA 和 backlog 的唯一事实来源是 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)。

> 当前快照：本清单与 catalog 同步至 2026-12-12；Titanic 0.2.0 四阶段独立玩家 E2E 已通过并合并。Facts 1.1.0 三 Flag / 七问答的 post-main-sync Web→Root E2E 已通过（run 47979338121），PR #255 已合并。Principal 完整 Web→SSH User→SSH CA Root 链已通过最终验收并合并发布 1.0.0；Guardian 0.1.0 七枚 Flag 完整攻击链与工程验收已通过，PR #261 已合并 main（`f0f0a055`）。Forgot 0.1.0 两 Flag 独立玩家完整链与 TensorFlow 修复对照已通过 Full CI #92，PR #263 已创建；当前 PR 触发的 19 项工作流全部通过，等待明确合并授权；尚未发布 GHCR。Lab、技能映射与制作状态以 catalog 为准；统计摘要由 `scripts/generate_lab_skill_coverage.py` 生成，CI 检查是否过期。

## 当前总览

<!-- BEGIN GENERATED WEB COVERAGE SUMMARY -->
## Current snapshot

- **72 台 Lab**
- **30 台统一 E2E 通过**
- **36 台专用完整攻击链 CI 通过**
- **6 台专用分段利用 E2E 通过**
- **0 台待完成**
- **0 台当前 E2E 失败**
- **40 个精选知识点/场景变体：22 个已完成、0 个进行中、18 个计划中、0 个阻塞**
- 旧字段 `lab_ci_status`：72 台 `full_chain_ci`、0 台 `partial`、0 台 `unverified`

### Full Web skill coverage

- **31 个 Academy 主题、222 个细分技能**，以 Lab 为单位统计。
- **67 / 70 台 Web Lab** 已声明细分技能；3 台 Web Lab 仍需映射审计。
- 另有 **2 台非 Web/网络服务 Lab**，不纳入 Web 技能映射缺口。
- **93 / 222 个细分技能**至少有一台 Lab 通过对应范围的 E2E。
- **211 条通过对应范围 E2E 的 Lab-to-Skill 映射**，覆盖 26 / 31 个主题。
- 只实现但未明确映射的技能不计入已验证覆盖。

完整逐台考察点见 [Lab-to-Skill 覆盖矩阵](LAB_SKILL_COVERAGE.md)。
<!-- END GENERATED WEB COVERAGE SUMMARY -->

## 已通过 E2E（统一或 Lab 专用）
| Alert | [single-instance browser E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48990090648) |
| Artificial | [六阶段独立玩家 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47383536316) | 单一 Ubuntu 20.04 目标 + 独立 UID 65534 攻击端，六阶段连续验证：真实 TensorFlow HDF5 Lambda -> SQLite 用户/模型记录 -> MD5/SSH User -> Backrest JWT -> Snapshot Restore/签名下载 -> Restic password-command UID 0 / Root。两份累积 Challenge 共用一台靶机；原题 User/Root 路径保留。镜像 403,301,796 bytes，运行内存 229.1 MiB，33 PIDs；攻击端镜像 325,672,859 bytes。原 Flask 源码部分不可得，路由/UI 按公开观察重建；Worker 部署不在本仓库验收范围。 |
| Base | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46022242878) / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50228645236) |
| Bashed | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172107125) |
| Bike | [历史 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45899322346) / [复审 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48716516173) |
| BoardLight | [连续 Web→SSH→Root E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132270054) / [GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132990252) | **已合并 main 并发布。** 原版 Dolibarr 17.0.0 Website PHP 大小写权限绕过取得 Web Flag；同一 Web RCE 读取真实 CRM 凭据并通过 SSH 登录 larissa 取得 User Flag；保持同一 SSH 身份调用原生 Enlightenment SUID 程序取得 Root Flag。单一 CI 客户端、单一目标容器、连续攻击路径；镜像 285,143,425 bytes、运行内存 110.6 MiB。GHCR：`ghcr.io/10010100111000/attackbox-labs:boardlight-latest`. / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50232100473) |
| Bountyhunter | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46288465048) | 单靶机、三个复用 Challenge、两枚版本化 Flag。真实 PHP/libxml XXE + php://filter -> development SSH/User Flag -> sudo Skytrain Python eval/Root Flag。Flag 由 CI 生成并烘焙进镜像，Manifest 与三个 Challenge 答案同步；entrypoint 不接受运行时 Flag 注入。镜像 30,141,287 bytes，运行内存 9.238 MiB，31 PIDs。只交付靶机镜像。 |
| Cap | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46066988029) |
| Cat | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47202837446)、[main 最新复验](https://github.com/10010100111000/AttackBoxModule/actions/runs/47426870173) | 单靶机 Debian Bullseye / PHP 7.4 / SQLite / Apache / OpenSSH / Postfix / Gitea 1.22.0 / Chromium；注册投稿、管理员 Stored XSS、SQLite stacked-query 文件写入、Rosa/Axel SSH、Apache 日志凭据、sendmail、Gitea CVE-2024-6886 至 root 完整通过。三枚 1.0.0 Flag 与三个 Challenge 答案一致；镜像 352,325,657 bytes，运行样本 238.9 MiB / 86 PIDs。私有 Employee Management dashboard 的重建边界见 SOURCE-LOCK。 |
| Chemistry | [主分支完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47561630205)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47561630154) | **已合并 PR #210 并发布。** 单一 Linux 目标容器；Home/Login/Register/Dashboard/Structure 正常业务、CIF 上传/解析/删除、内部 Monitor 的 CSS/JS 与 List Services 均通过。真实 pymatgen CVE-2024-23346 → SQLite 凭据 → SSH User → SSH 隧道 → aiohttp CVE-2024-23334 → SSH Root 完整链通过；两枚版本化 Flag、重启与持久化通过。镜像 219,909,294 bytes（约 209.7 MiB），稳态 107.3 MiB / 12 PIDs。GHCR `ghcr.io/10010100111000/attackbox-labs:chemistry-latest`、不可变标签 `chemistry-sha-0a69a5d4017f`；digest `sha256:4bf25e77ca68b84b8ba70dd1d4441c4ae0a2ce7f4098318aa13a9dae37014c8f`。 |
| Code | [PR #175 merged](https://github.com/10010100111000/AttackBoxModule/pull/175)、[main E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005600517)、[main GHCR](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005600357) | passed | 已在 main 单靶机独立 HTTP→User Flag→SQLite 凭据→SSH martin→真实 sudo Backy→Root Flag 全链验收；两枚 Flag 匹配 0.1.0 发布 Manifest。镜像 `code-latest` 及不可变 `code-sha-f76d222c7359` 已发布，digest `sha256:dd05161392cbf80b2e36729293930cbf6e73140e39879d2976e0dd134dca58cf`；无 Worker 变更。 |
| CodePartTwo | [三阶段完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47489640731) | 三个渐进式 Challenge 共用一台 Ubuntu 20.04 单容器：js2py 0.74 Web 沙箱逃逸（TryToPwn 教学 Web Flag）→ SQLite MD5/Marco SSH User Flag → sudo NPBackup 3.0.1 / Restic 0.17.3 快照读取 Root Flag。正常业务、SQLite 重启持久化、Flag/Challenge 同步均通过；镜像 96,164,930 bytes，运行 64.93 MiB / 6 PIDs。PR #226 已合并，GHCR 镜像已发布；不发布公网端口或 Worker 变更。 |
| Conversor | [PR #205](https://github.com/10010100111000/AttackBoxModule/pull/205) / [Root Web→User→Root E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016385) / [GHCR](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016122) | E2E 通过 | Release 0.2.0 三阶段完整链已合并并发布。needrestart 3.7 / CVE-2024-48990 Root 需要目标容器私有 PID namespace 内的 per-target CAP_SYS_PTRACE；不使用 privileged、host PID、SYS_ADMIN 或 Docker Socket。镜像 269,313,560 bytes；运行样本 59.1 MiB / 68 PIDs。GHCR tag conversor-latest 与 conversor-sha-4ffbc8820950，digest sha256:5aac287fefd9973b9234f49e9dcfc6010dd0129f4da9e4e32496b0849d3a357a。 |
| Cronos | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238) | 一台 Ubuntu 24.04 目标、真实 BIND9 DNS AXFR、Apache 多 VHost、PHP mysqli/MariaDB 注入、真实 ping 命令执行、Laravel 13.45.0 Artisan 与 root Cron 提权；四枚版本化 Flag、五道 Challenge 均通过独立加严 E2E。镜像 145,685,786 bytes，内存 146.3 MiB，32 PIDs。PR #134 未合并或发布。 |
| Cursed Stale Policy | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46173478010) |
| Delivery | [单目标三阶段完整 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47203717412)、[最终 PR-head E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47203155375) | 单一 Debian 10/Buster 容器，真实 osTicket / Postfix / Mattermost / MariaDB / OpenSSH。工单别名邮件验证 -> Internal Web Flag（TryToPwn 教学扩展）-> SSH maildeliverer User Flag -> bcrypt 离线恢复与真实 su Root Flag；错误工单邮箱和无效验证 Token 均被拒绝，容器重启后工单线程、验证账户和 SSH 账户持久。镜像 849,055,778 bytes，运行内存 198.4 MiB，67 PIDs。原始 HTB 目标为 User/Root；osTicket 精确补丁版本未确认；ticket-alias adapter 属于已披露的集成重建。PR #203 待合并。 |
| Devvortex | [IP-only full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48989964868) |
| Django Debug Xss | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46239409374) | 单靶机完整 E2E 通过：PostgreSQL duplicate-key -> Django 1.11.4 DEBUG XSS -> 编辑部 Chromium 会话 -> 受保护 Flag -> 独立非 root 攻击端回调。镜像 180482005 bytes，运行内存 155.1 MiB，71 PIDs。Worker 部署不在本次验收范围。 |
| Dog | [分阶段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461)、[Mailpit 原生密码重置业务验收](https://github.com/10010100111000/AttackBoxModule/actions/runs/47574027184)、[分阶段 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/47574027091)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47575374564) | PR #236 已合并。真实 Backdrop 原生密码重置邮件通过本地 Mailpit v1.34.1 捕获，完成一次性链接、密码更新和新会话登录。原有 Web/User/Root 分阶段攻击验证继续通过。GHCR 已更新 `dog-latest` 与 `dog-sha-f0cb0bc81c15`，digest `sha256:34ca6634895beed34c2e9866f8d1848269237627eb90e8d2bf81b3595fecd569`。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50241715680) |
| Down | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46957566005) | 0.3.0 单靶机四枚独立版本化 Flag、五道 Challenge 完整 E2E 通过：curl file:// 本地文件读 → netcat www-data 执行 → PSWM 1.5 密文恢复和 aleks SSH → sudo Root。权限检查通过；目标镜像 92,433,014 bytes、14.66 MiB 内存、9 PIDs。PR #129 尚未合并，GHCR 未发布。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50087940698) |
| Editorial | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46053249839) |
| Environment | [Full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46688468671) | Laravel 11.30.0/CVE-2024-52301 登录绕过 -> 真实 UniSharp v2.8.1 上传/PHP 执行 -> Web Flag -> GPG 凭据恢复 -> SSH hish/User Flag -> sudo BASH_ENV/Root Flag。单目标、独立 UID 65534 攻击者；三枚 Flag 与 Manifest、镜像种子和两道 Challenge 答案一致。镜像 212,852,620 bytes，运行内存 65.5 MiB，66 PIDs。原机 UniSharp 精确补丁版本未确认；User Flag 权限调整为 hish:hish 0600 是已披露的教学偏差。 |
| Era | [5 Flag 目标](https://github.com/10010100111000/AttackBoxModule/actions/runs/46984455426)、[Web SSH2 / Root Cron 分段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46986576791)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/46986892395) | **已合并 main（PR #136、#142、#147）**，一台真实 PHP/SQLite/FTP/SSH2/ELF 靶机、5 枚版本化 Flag / 6 道 Challenge。Archive/Identity/FTP/User/Root 目标值分别取得并与答案匹配；Web 预览实际打开 SSH2 命令流、ELF 签名缺陷触发真正 Root Cron 取得 Root Flag。**属于分段 E2E，不是完整连续五阶段攻击链**；User Web 盲执行和 SSH2 读取 User Flag 分别验证。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50346488813) |
| Forge | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46298078823) | 单靶机五道复用 Challenge、四枚独立版本化 Flag：真实重定向 SSRF 读取内部公告 Flag；第二层 urllib FTP 读取 ftp.txt Flag；FTP chroot 内的 SSH 私钥登录后读取 user.txt Flag；sudo Python pdb 提取 Root Flag；另有综合题。镜像 92,356,422 bytes，运行内存 35.96 MiB，61 PIDs。只交付靶机镜像。 |
| Funnel | [历史 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46305308041) / [复审 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48907548426) | 单靶机真实服务及数据库 Flag 网络验收通过；复审检查公开文档、预期账户认证、数据库监听边界和 Flag 一致性。保留单一版本化 Flag；独立候选身份发现不在该次测试范围内。 |
| Forgot | [两 Flag 独立玩家完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48474124125) | 单一 Ubuntu 20.04 Linux Docker 目标；Host Header 密码重置回调 → Varnish Web Cache Deception / 管理员会话泄露 → Diego SSH User Flag → TensorFlow 2.6.3 ML 审查脚本 Root Flag。两枚精确 Flag 与 Manifest、Challenge 答案一致；正常业务、外部重置回调、缓存匿名/管理员对照、TensorFlow 2.6.4 修复负向对照及重启持久性全部通过。镜像 614,384,547 bytes，稳态 430.0 MiB / 262 PIDs。原 Flask 源码未公开，重建边界见 SOURCE-LOCK；未发布 GHCR，Worker 部署不在本次验收范围。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/49418891325) |
| Gavel | [4-Flag independent E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407) | 单目标、独立非 root 攻击端依次通过 PDO sort SQLi 读取数据库 Flag 01、Runkit `www-data` Web Flag、PTY 认证 `su` User Flag、原生 `gaveld` `RULE_PATH` Root Flag；四枚版本化 Flag 与镜像种子、累计 Challenge 答案一致。原始 ELF 未公开，原生工具仍属于协议/行为重建，不冒充原始二进制。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/49448879117) |
| Guardian | [七枚 Flag 独立玩家完整攻击链与工程回归](https://github.com/10010100111000/AttackBoxModule/actions/runs/48360842517) | 单一 Ubuntu 22.04 Linux Docker 目标；学生门户 → Gitea 源码与凭据 → XLSX 存储型 XSS / Chromium → 讲师会话 → 管理员公告审阅 → PHP Filter Chain / www-data → Jamil SSH → Mark Python import → safeapache2ctl / Root。七枚 Flag 均由独立非 root 玩家在连续攻击链中取得并与 Manifest 精确比对；正常业务、课程隔离、公告审批、重启持久性、包版本和漏洞修复对照全部通过。镜像 970,726,267 bytes，稳态内存 576.6 MiB / 127 PIDs。Web Curriculum 与 Writeup consistency 均通过。Guardian 目标验收完成。 |
| Goodgames | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46011059390) / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/49447397604) |
| HackNet | [五阶段玩家路径 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47416236959)、[业务 smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/47416214453) | 单目标 Django 模板注入、Mikey SSH、FileBasedCache pickle、Sandy、GPG 历史 SQL 快照与 Root 凭据复用；五枚 Flag 通过独立 Kali AttackBox 验证。母稿与两份累积 Challenge Writeup 已生成。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/49444196065) |
| Headless | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46292674223) | 单靶机三道复用 Challenge、两枚版本化 Flag。真实 User-Agent blind XSS -> 持久 Chromium 管理员会话 -> Dashboard 命令注入 -> User Flag；sudo syscheck 相对路径执行 -> Root Flag。CI 客户端 UID 65534，不发布。镜像 325,828,215 bytes，运行内存 278.1 MiB，117 PIDs。只交付靶机镜像。 |
| Health | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169948767)、[最终 PR-head E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169934468) | 单容器 Debian 12 / PHP 8.3 / Laravel 13.17+ / MariaDB 10.11；真实 Gogs 0.5.5.1010 Beta。普通 Webhook CRUD、重定向 SSRF、Gogs SQLi、PBKDF2 凭据恢复、SSH User、Root cron 文件读取与 SSH Root 全链通过。三枚版本化 Flag、三个累积 Challenge；镜像 647,125,447 bytes，运行内存 130.2 MiB、33 PIDs；GHCR `health-latest` / `health-sha-b419b2fe010d` 已发布。 |
| Imagery | [PR #201](https://github.com/10010100111000/AttackBoxModule/pull/201) / [三 Flag 完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016202) | E2E 通过 | 单容器 Flask/Chromium/ImageMagick/Charcol；存储型 XSS、管理员路径遍历、凭据恢复、crop 命令注入、mark 与 root cron 完整验证。镜像 341,700,394 bytes；运行 247.1 MiB / 131 PIDs。PR #201 已合并，GHCR 已发布 imagery-latest 与 imagery-sha-79cefe98485b（sha256:e88d31497403329e8839cac5e5f80a27404c2a387ac1ffb18d599dca8eb904e8）。Web Flag 为 TryToPwn 教学扩展；原始应用源码与 Charcol 二进制不可得，差异已披露。 |
| Inject | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46286769401) | 单靶机、单 Web Challenge 完整 E2E 通过：真实 Java UrlResource 上传目录枚举与路径遍历 -> pom.xml 指纹识别 -> Spring Cloud Function Web 3.2.2 / CVE-2022-22963 -> /functionRouter SpEL RCE -> Web Flag 回调提取。镜像 110520594 bytes，运行内存 118.2 MiB，27 PIDs。只交付靶机镜像，测试客户端不发布；不包含 SSH、phil 或 Root 阶段。 |
| Intense | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46028110921) / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50198601939) |
| Lab | E2E 证据 |
| Ledger | [单目标 HTTP + 桌面浏览器 smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/47143215578) | 单容器 MIT Flask 发票系统，三枚业务记录 Flag。正常卖家/管理员流程与三个真实 HTTP 阶段通过；桌面浏览器只做关键页面和发票控件 smoke，不做移动端或产品级 UI 验收。镜像 148,668,970 bytes，运行内存 56.49 MiB，3 PIDs。 |
| Nibbles | [历史 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172765294) / [复审 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48882541998) |
| Nocturnal | [4-stage full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46938711430) | 单台 Ubuntu 20.04 独立复刻，四道 Challenge、四枚版本化 Flag：用户名枚举/IDOR 与 Amanda ODT、管理员备份 newline/Tab 命令注入、SQLite MD5/Tobias SSH、SSH 隧道与真实 ISPConfig 3.2.10p1 CVE-2023-46818 提权到 UID 0。独立 UID 65534 网络攻击者完整 E2E 通过；镜像 160080135 bytes、内存 109.1 MiB、46 PIDs。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50201105426) |
| Oouch | [三阶段完整玩家路径 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47752519387) | Consumer OAuth 账户绑定 CSRF → Authorization GET 授权 CSRF / SSH 私钥 API 泄露 → qtc SSH → qtc-app 双跳 → uWSGI 会话伪造 → 私有 D-Bus 命令注入 / 目标容器 UID 0。三枚版本化 Flag、三个累计 Challenge；正常 Consumer/Authorization 注册、登录、资料、静态资源、Contact、权限与退出流程均通过。镜像 589,116,145 bytes，压缩 149,955,442 bytes，启动 6.8 秒，稳态 270.5 MiB / 54 PIDs。原应用源码未找到可核实上游；应用与 UI 为按公开证据重建。目标 Root 不涉及 Worker 宿主机。尚未合并 PR。 |
| Nodeblog | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46243830114) | 单靶机三枚 Flag 完整 E2E 通过：MongoDB NoSQLi -> 受保护文章 Flag；libxml2 XXE -> 源码及第二枚 Flag；node-serialize 0.0.4 Cookie RCE -> 最终 Web Flag。目标镜像 165559342 bytes，运行内存 135.5 MiB，65 PIDs。只交付靶机镜像，CI 客户端不发布。 |
| OpenAdmin | [Full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47614719300), [GHCR publish](https://github.com/10010100111000/AttackBoxModule/actions/runs/47614719310) |
| Outbound | [PR #220](https://github.com/10010100111000/AttackBoxModule/pull/220)、[四阶段完整 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47420711917)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47426870242) | Roundcube CVE-2025-49113 RCE → Jacob Session 解密 → 邮箱/SSH 凭据 → User → below CVE-2025-27591 Root。四枚 Flag、四份累计 Writeup、文档同步 CI 均通过。GHCR outbound-latest 与 outbound-sha-16c37fad0a1e，digest sha256:6db791c804892af1155ee0387c0e6bab4a90d1044a2e06c8b416620a1f029bda。镜像 440,599,247 bytes，启动 6 秒，内存 127.8 MiB / 42 PIDs。 |
| Pebbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46186287508) |
| Perfection | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47167560639) | 单容器 Ubuntu 22.04；真实 Ruby/Sinatra ERB SSTI 通过换行过滤绕过取得 User Flag，读取邮件密码策略与 SQLite SHA-256 后用 Hashcat 掩码恢复凭据，真实 SSH 登录并通过 sudo 取得 Root Flag。普通页面、计算器、完整 HTTP→Hashcat→SSH→sudo 攻击链、重启与健康检查均通过。镜像 68,073,528 bytes，运行内存 42.74 MiB，11 PIDs；GHCR `perfection-latest` 与 `perfection-sha-ecd70237353b` 已发布，digest `sha256:da58d2a274cf1bf32b05c0e9454a54e5cd9ce3340c500e7c6163d9066b28a0b3`。CI Susan 哈希使用合法短数字 fixture，差异记录在 source-lock.json。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50282685323) |
| Photobomb | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46189363495) |
| Precious | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45902207628) |
| Previse | [独立玩家完整攻击链、桌面 Chromium 与镜像安全 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48519024513) / [PR #267](https://github.com/10010100111000/AttackBoxModule/pull/267) / [PR #268](https://github.com/10010100111000/AttackBoxModule/pull/268) / [PR #269](https://github.com/10010100111000/AttackBoxModule/pull/269) | 五枚独立 Flag、七道 Quiz、三个累计 Challenge。HTTP 302 原始响应、备份/配置泄露、PHP exec 命令执行、Unicode MD5Crypt 登录/离线恢复、SSH User、sudo PATH Root 全链通过；正常账户、Files、三种日志导出、桌面 Chromium、重启权限、MySQL 回环隔离和镜像/运行时明文口令扫描全部通过。镜像 129,394,227 bytes，稳态 198.9 MiB / 37 PIDs。GHCR 未发布；Worker 不在本次验收范围。 |
| Previous | [四阶段完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47154889678) | Next.js 15.2.2 Middleware 授权绕过 -> 下载路径遍历（相邻 `flag2.txt`）-> 编译后 NextAuth 凭据 -> SSH User -> sudo Terraform Provider symlink Root。单目标 Ubuntu 22.04，镜像 154,089,873 bytes，运行内存 50.59 MiB，18 PIDs；四枚版本化 Flag 与五道 Challenge 一致。PR #189 已合并 main。 |
| Principal | [PR #258 merged](https://github.com/10010100111000/AttackBoxModule/pull/258) / [最终三阶段玩家路径、Chromium、重启复验与 6.3.3 修复对照](https://github.com/10010100111000/AttackBoxModule/actions/runs/47932664903) / [main GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47978302542) | **完整链已合并 main 并发布 1.0.0。** 单台 Linux Docker 目标、三道渐进 Challenge 与三枚 Flag：raw JSON claims JWE 管理员访问 → svc-deploy 凭据复用和真实 SSH User → deployers 组读取 SSH CA 私钥并签发 root 证书。桌面 Chromium、完整玩家攻击链、重启后复验及 pac4j-jwt 6.3.3 修复对照均通过。GHCR：`ghcr.io/10010100111000/attackbox-labs:principal-latest`、`ghcr.io/10010100111000/attackbox-labs:principal-sha-c6492af89018`；digest `sha256:9ad53f585b907cdfcef1b609f615553ec290926b9d098a9f68e4fb539e0d8476`。PR #252 的 Web-only 0.1.0 历史镜像保留不变。原 HTB 应用源码未公开，门户业务为独立重建；Worker 部署不在本次验收范围。 |
| Race | [Race Web + Linux 历史 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699)、[PR #236 浏览器业务 + 全链 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/47574027090)、[主分支镜像发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47575374564) | PR #236 已合并。真实 Mailpit 密码重置邮件、Chromium/Grav Admin 页面创建、编辑、公开渲染、删除、FinderJS 移除及重启持久性均通过；Web/User/Root 1.1.0 完整攻击链同次 CI 通过。**发布门槛事故：合并时旧共享工作流意外自动发布了 `race-latest` 和 `race-sha-f0cb0bc81c15`，digest `sha256:ec3ebf11dbfc70162f8cd09171e8f7ece1c90faf2b0051b4d3e907375397e2b3`。这不是有意批准的发布。主分支已在提交 `7bdddb87f873` 增加保护：后续 push 不再自动发布 Race，只有显式手动 dispatch 才能发布。现有 GHCR 标签仍在，若要撤回需在 GHCR 手动删除对应 package version。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/46481105348;https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699;https://github.com/10010100111000/AttackBoxModule/actions/runs/46501857422;https://github.com/10010100111000/AttackBoxModule/actions/runs/47574027090) |
| Shocker | [three fresh-instance Challenge E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/48996166806) |
| Soccer | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46252880451) | 单靶机 E2E 通过：真实 Tiny File Manager 2.4.3 上传 -> Nginx vhost 发现 -> WebSocket Boolean Blind SQLi -> MariaDB accounts.goal 精确 Flag。Flag 由 CI 生成并烘焙进数据库种子，无运行时注入、无独立 user.txt。镜像 165242605 bytes，运行内存 116.6 MiB，36 PIDs。只交付靶机镜像；标准库测试客户端临时运行、UID 65534，不发布。 |
| Titanic | [PR 独立玩家 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47922586595) · [main 合并后 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47925771642) · [PR #257](https://github.com/10010100111000/AttackBoxModule/pull/257) | 四阶段 E2E 通过，PR 已合并 | TTP 0.2.0 四枚 Flag 全链验收：预订档案路径读取、Gitea SQLite/PBKDF2 凭据恢复与私有 ops-runbook、SSH Developer、ImageMagick AppImage/root cron。独立 UID 65534 攻击端逐枚与 Manifest 精确比对；Flag 源文件保护、私有 Git 存储隔离、清理及重启持久性均通过。原 0.1.0 User/Root Flag 值保留；Archive/Gitea 是明确标注的 TTP 教学扩展。镜像 453,670,234 bytes，运行 141.9 MiB / 74 PIDs；GHCR 已发布 `ghcr.io/10010100111000/attackbox-labs:titanic-latest`，digest `sha256:ced249f200b59abd8336799e665ddc1687c81044dc541ef6b7351aff305158e8`。 |
| Trick | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46258786402) | 单靶机四道独立 Challenge、四枚版本化 Flag 完整 E2E 通过：Payroll Records（MariaDB Boolean-blind SQLi）、File Disclosure（LOAD_FILE）、Marketing Access（PHP LFI/SSH）、Service Recovery（Fail2ban Root action）。域名使用 trick.test，题目指导用户逐步修改 AttackBox `/etc/hosts`。镜像 105895687 bytes，运行内存 109.3 MiB，45 PIDs。只交付靶机镜像，测试客户端不发布。 |
| Union | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46232965382) |
| Usage | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46166974469) |
| Validation | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46192146157) |
| Wondercms Xss | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46241549046) | 单靶机完整 E2E 通过：真实 WonderCMS 3.4.2 contact form -> CVE-2023-41425 属性上下文 XSS -> 管理员 Chromium -> 受保护 Flag。正式交付仅靶机镜像；CI 辅助镜像不发布。 |
| Zipping | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46248323921) | 单靶机三枚 Flag 完整 E2E 通过：Archive Exposure（真实 PHP 配置读取）、Broken Query（MariaDB UNION 读取 internal_notes）、File to Execution（FILE + PHP LFI，以 www-data 执行）。镜像 123275607 bytes，运行内存 92.89 MiB，23 PIDs。Info-ZIP 与原 HTB p7zip 7z 的差异已披露。只交付靶机镜像。 |
| Pollution | [三阶段完整玩家路径 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47629330176) | Blind XXE/OOB → APR1 离线口令恢复 → Redis Session/Web Flag → PHP Filter Chain/www-data → FastCGI/victor/User Flag → Node.js Prototype Pollution/Root Flag。单一 Debian 11 目标容器，三枚固定 Flag、三道累计 Challenge；镜像 286,255,225 bytes，运行样本 124.3 MiB / 90 PIDs。原 Collect/Developers 源码与 Node package-lock 未完整恢复，重建边界已在 source-lock 记录。 / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50287018659) |
|---|---|
| Soulmate | [PR #221](https://github.com/10010100111000/AttackBoxModule/pull/221)、[PR #223](https://github.com/10010100111000/AttackBoxModule/pull/223)、[完整 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47482320587)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47485113569) | 五枚 Flag；真实 CrushFTP CVE-2025-31161/VFS/PHP、OpenSSH、Erlang SSH CVE-2025-32433 与 Erlang REPL 备用路径均通过；正常业务流程和重启持久化通过。已发布 `ghcr.io/10010100111000/attackbox-labs:soulmate-latest` 与 `ghcr.io/10010100111000/attackbox-labs:soulmate-sha-be515a39d8f3`，digest `sha256:f90026587b82a6ac922b126d620b97448d2b48ad05229e5c8f79ad5e894a5136`。 |
| Sau | [PR #224 merged](https://github.com/10010100111000/AttackBoxModule/pull/224)、[User-only E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47487340876)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47487812472) | User 阶段完整链通过：Request Baskets 1.2.1 正常业务、loopback-only Maltrail SSRF、真实失败登录命令注入及 puma User Flag。已发布 `ghcr.io/10010100111000/attackbox-labs:sau-latest` 与不可变标签 `sau-sha-144696356248`，digest `sha256:d0311336e5e9c911d9b6d1da02a53211d80b502d5da78d5584f995003369d9c7`。镜像 193,099,402 bytes，运行样本约 33.7 MiB / 14 PIDs。**本 PR 按用户要求只交付 User 阶段；原机 systemd/Pager Root 阶段未实现。** |
| Codify | [PR #232](https://github.com/10010100111000/AttackBoxModule/pull/232)、[完整玩家 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564442575)、[普通业务 Smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564442523)、[Root 验收](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564442553) | PR #232 merged | 真实 vm2 3.9.16 / CVE-2023-30547 沙箱逃逸、Contact SQLite bcrypt/Hashcat、SSH User、sudo Bash glob 与备份客户端 -p 凭据复用；单容器，双 Flag。原题四个页面与 Examples/Support 两个补充页面均通过链接与重启检查。镜像 358,927,710 bytes（约 342.3 MiB）；原题 Ubuntu 22.04 与精确 MySQL 版本差异已披露，已合并并发布 GHCR：ghcr.io/10010100111000/attackbox-labs:codify-latest、ghcr.io/10010100111000/attackbox-labs:codify-sha-c9e37cf8eae1，digest sha256:67ce1fd6696b34b8b32dcbbb3f7a7b7a24e983fdd4f7c37c34cde78e619a9b59。 |
| Shared | [主分支完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47617917491) / [版本化发布验收](https://github.com/10010100111000/AttackBoxModule/actions/runs/47616438743) / [GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47617917475) | 单一 Debian 11 目标；Cookie UNION SQLi/Web Flag → MD5 凭据恢复/SSH → IPython 8.0.0 跨用户 startup/User Flag → loopback Redis 6.0.15/CVE-2022-0543/Root Flag。MariaDB 10.5.15、三枚版本化 Flag、四道复用 Challenge；镜像 150,635,038 bytes，运行 83.53 MiB / 26 PIDs。已合并 PR #237 并发布 GHCR shared-latest 与不可变提交标签；商店前台、Go Helper 与 root cleanup 源文件的重建边界已披露。 |
| Caption | [四阶段完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47700382224) / [实例隔离与重启验收](https://github.com/10010100111000/AttackBoxModule/actions/runs/47700377119) | 单一 Linux Docker 目标；GitBucket 历史凭据 → Varnish 跨用户缓存投毒 / 管理员 Chromium XSS → HAProxy H2C → Copyparty CVE-2023-37474 → SSH Margo → Thrift 命令注入 / Root。四枚版本化 Flag 全部由独立 AttackBox 网络路径取得；两个实例的 SSH/JWT/管理员凭据互相隔离，重启后保持稳定。镜像 2,245,553,287 bytes，稳态内存 376.3 MiB / 335 PIDs。原 Portal 与管理员访问触发器的重建边界已在 README/source-lock 披露。 |

| Yummy | [四阶段独立玩家完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47884892789) | 单一 Linux Docker 目标；预约日历路径遍历、RSA 弱因子恢复与 RS256 管理员 JWT、管理员 SQL 注入与 MySQL FILE、mysql cron、www-data 备份、Mercurial 凭据恢复、QA SSH、dev hook 和 sudo rsync SetUID；四枚版本化 Flag 均由独立玩家端取得。 |

| Facts | [PR #255](https://github.com/10010100111000/AttackBoxModule/pull/255) / [1.1.0 三 Flag / 七问答独立玩家 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47979338121) | 单一 Debian Bookworm Linux Docker 目标；Camaleon CMS 2.9.0 Mass Assignment → 受保护文件系统设置中的真实 MinIO S3 Secret Key（CMS Admin Flag）→ internal Bucket 加密 SSH 私钥 → trivia SSH / User Flag → sudo Facter 4.10.0 custom Ruby fact / Root Flag。两道 Challenge 合计 3 枚独立 Flag、7 道问答；1.1.0 独立玩家完整攻击链 E2E 通过。未发布 GHCR。 |
| OverGraph | [四阶段完整玩家攻击链与浏览器业务回归](https://github.com/10010100111000/AttackBoxModule/actions/runs/48174360253) | 单一 Linux Docker 目标；GraphQL API Explorer / NoSQL OTP → 私有 Inbox → Chromium 浏览器链与 Operations Review → FFmpeg 2.8.4 HLS 文件读取 → SSH User → Nreport Root。四枚版本化 Flag 均由独立非 root 玩家端取得；四道 Challenge 为累计 Flag。员工注册/登录、Profile 持久化、Tasks、Inbox、Admin 公告创建/删除、Reports、Uploads、Media Management 均通过浏览器回归；双实例凭据隔离及重启持久性通过。镜像 434,039,205 bytes，稳态内存 423.2 MiB / 198 PIDs。Admin Console 与 Nreport 重建边界已记录。 |
| VariaType | [PR #266](https://github.com/10010100111000/AttackBoxModule/pull/266) / [main-sync full-chain + browser CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/48536409886) | E2E 通过 | 单一 Debian 12 目标；Web 专项「字体交付」与 Linux Privilege Escalation「VariaType」复用同一靶机。完整 HTTP→Steve Cron→sudo/setuptools→Root SSH 玩家链、正常字体生成、Portal 浏览器流程和两枚 Flag 一致性均通过。镜像 402,442,572 bytes，稳态 77.05 MiB / 14 PIDs。原始 Flask 私有源码不可得，重建边界见 Lab README。 |

| Horizontall | [E2E evidence]( https://github.com/10010100111000/AttackBoxModule/actions/runs/50194378080 ) | Catalog records the dedicated segmented player E2E: independent Web/User stop-point and Root-chain targets passed; the delivered Lab exposes the documented Web scope. / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50194378080) |
| Strutted | [E2E evidence]( https://github.com/10010100111000/AttackBoxModule/actions/runs/49758950947 ) | Catalog records the complete Struts upload RCE → SSH User → sudo tcpdump Root chain and independent Challenge stop-point checks. / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/49758950947) |
| Underpass | [E2E evidence]( https://github.com/10010100111000/AttackBoxModule/actions/runs/50346274344 ) | Catalog records the latest IP-first full player chain from SNMP discovery through daloRADIUS credential recovery, SSH User and Mosh UDP Root; independent stage checks also passed. / [Catalog E2E evidence](https://github.com/10010100111000/AttackBoxModule/actions/runs/50346274344) |
## 其余 main Lab

| Lab | PR / CI | 状态 | 说明 |
|---|---|---|---|






(../catalog/web-curriculum.json)。

> 当前快照：2026-12-12，已同步 main `b1855b5558e1f6e4b6a3a011d047423a2b524306`。Lab、技能映射与制作状态以 catalog 为准；统计摘要由 `scripts/generate_lab_skill_coverage.py` 生成，CI 检查是否过期。




## 状态定义

- `e2e_ci_status=passed`：对应 Lab 明确声明的测试范围已经通过；`e2e_ci_type=dedicated_lab_segmented` 指分段核对机制和 Flag，不代表从零连续走完整条攻击链。
- `e2e_ci_status=pending`：尚未建立当前统一标准下的专用完整 E2E。
- `e2e_ci_status=configured`：专用工作流已建立，尚未取得完整攻击链通过记录。
- `e2e_ci_status=failed`：最近一次当前 E2E 失败；需区分靶机缺陷与测试 harness 缺陷。
- `lab_ci_status`：历史 CI 分类，不代替当前统一 E2E 结果。

## 下一步

**当前 catalog 共 72 台 Lab，69 台具备相应 E2E 通过证据（29 台统一、37 台专用完整链、3 台专用分阶段），其余 3 台待完成：Horizontall（Strapi/Ignition 完整链）、Underpass（SNMP 凭据发现链）与 Strutted（连续攻击链）。Titanic 0.2.0 的 Archive、Gitea、User、Root 四阶段已通过独立玩家 E2E；PR #257 已合并，main 合并后 E2E 复验通过。Sau 的 E2E 只覆盖明确交付的 User 阶段，不包含原机 Root 阶段。**

## Race 发布门槛

- [x] CI 已从实际镜像读取并锁定 Grav Admin 1.10.43、Form 7.2.1、Login 3.7.6、Email 4.0.4，并更新 source-lock。
- [x] 旧版双 Flag Manifest 1.0.0 保留为历史记录。
- [x] CI 已生成 Web/User/Root 三枚版本化 Flag 1.1.0，并验证 manifest、三个镜像 seed 与两个 Challenge 答案一致。
- [x] 已以 `publish_image=false` 完成 1.1.0 镜像构建、Race Web 的 www-data Flag 读取、Linux User/Root 完整链路验证；最终镜像 123,289,994 bytes（117.6 MiB），未发布 GHCR。
- [x] Challenge 已按新版分类体系拆为 `challenges/race-web/Race Web.md`（Web Security）与 `challenges/race/Race.md`（Linux Privilege Escalation）；两者复用同一个 Lab。
- [x] 版本化 Flag 生成器与发布工作流已同步两个 Challenge；1.1.0 增加 Web/User/Root 三枚 Flag。
- [ ] 仅在明确批准后，以 `publish_image=true` 发布 GHCR 镜像；发布后复核镜像标签与 Challenge 答案。

## 最近验收：Nocturnal 与 Gavel

Nocturnal 与 Gavel 都已经通过独立单靶机完整攻击链 E2E。Gavel 的四枚版本化 Flag 分别由 SQLi、Runkit Web 执行、真实用户切换和原生服务提权取得（[CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407)）。两台均不涉及 Worker 部署。

## 文档入口

- [靶机制作与 CI 操作规程](LAB_PRODUCTION_PLAYBOOK.md)：逐台执行、工程约束和会话交接。
- [Web 靶机课程设计](WEB_LAB_DESIGN.md)：知识分类、技能梯度和选题原则。
- [结构化靶机状态与 backlog](../catalog/web-curriculum.json)：唯一结构化状态来源。
- [技能分类表](../catalog/web-competencies.json)：技能 ID 和验收目标。
- `labs/<slug>/README.md` 与 `writeup.md`：各靶机实现说明与解题记录。
