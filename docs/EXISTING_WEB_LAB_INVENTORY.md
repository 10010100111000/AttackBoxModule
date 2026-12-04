# main 分支靶机清单

> 本文仅作为阅读入口；机器状态、CI 工作流、运行证据、提交 SHA 和 backlog 的唯一事实来源是 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)。

> 当前快照：PR #217 更新后的 main 候选快照，2026-12-05。Lab、技能映射与制作状态以 catalog 为准；统计摘要由 `scripts/generate_lab_skill_coverage.py` 生成，CI 检查是否过期。

## 当前总览

<!-- BEGIN GENERATED WEB COVERAGE SUMMARY -->
## Current snapshot

- **53 台 Lab**
- **30 台统一 E2E 通过**
- **18 台专用完整攻击链 CI 通过**
- **3 台专用分段利用 E2E 通过**
- **2 台待完成**
- **0 台当前 E2E 失败**
- **35 个精选知识点/场景变体：14 个已完成、0 个进行中、21 个计划中、0 个阻塞**
- 旧字段 `lab_ci_status`：48 台 `full_chain_ci`、5 台 `partial`、0 台 `unverified`

### Full Web skill coverage

- **31 个 Academy 主题、220 个细分技能**，以 Lab 为单位统计。
- **49 / 51 台 Web Lab** 已声明细分技能；2 台 Web Lab 仍需映射审计。
- 另有 **2 台非 Web/网络服务 Lab**，不纳入 Web 技能映射缺口。
- **60 / 220 个细分技能**至少有一台 Lab 通过对应范围的 E2E。
- **129 条通过对应范围 E2E 的 Lab-to-Skill 映射**，覆盖 16 / 31 个主题。
- 只实现但未明确映射的技能不计入已验证覆盖。

完整逐台考察点见 [Lab-to-Skill 覆盖矩阵](LAB_SKILL_COVERAGE.md)。
<!-- END GENERATED WEB COVERAGE SUMMARY -->

## 已通过 E2E（统一或 Lab 专用）
| Alert | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46174585608) |
| Artificial | [六阶段独立玩家 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47383536316) | 单一 Ubuntu 20.04 目标 + 独立 UID 65534 攻击端，六阶段连续验证：真实 TensorFlow HDF5 Lambda -> SQLite 用户/模型记录 -> MD5/SSH User -> Backrest JWT -> Snapshot Restore/签名下载 -> Restic password-command UID 0 / Root。两份累积 Challenge 共用一台靶机；原题 User/Root 路径保留。镜像 403,301,796 bytes，运行内存 229.1 MiB，33 PIDs；攻击端镜像 325,672,859 bytes。原 Flask 源码部分不可得，路由/UI 按公开观察重建；Worker 部署不在本仓库验收范围。 |
| Base | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46022242878) |
| Bashed | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172107125) |
| Bike | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45899322346) |
| BoardLight | [连续 Web→SSH→Root E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132270054) / [GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132990252) | **已合并 main 并发布。** 原版 Dolibarr 17.0.0 Website PHP 大小写权限绕过取得 Web Flag；同一 Web RCE 读取真实 CRM 凭据并通过 SSH 登录 larissa 取得 User Flag；保持同一 SSH 身份调用原生 Enlightenment SUID 程序取得 Root Flag。单一 CI 客户端、单一目标容器、连续攻击路径；镜像 285,143,425 bytes、运行内存 110.6 MiB。GHCR：`ghcr.io/10010100111000/attackbox-labs:boardlight-latest`. |
| Bountyhunter | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46288465048) | 单靶机、三个复用 Challenge、两枚版本化 Flag。真实 PHP/libxml XXE + php://filter -> development SSH/User Flag -> sudo Skytrain Python eval/Root Flag。Flag 由 CI 生成并烘焙进镜像，Manifest 与三个 Challenge 答案同步；entrypoint 不接受运行时 Flag 注入。镜像 30,141,287 bytes，运行内存 9.238 MiB，31 PIDs。只交付靶机镜像。 |
| Cap | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46066988029) |
| Cat | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47202837446)、[main 最新复验](https://github.com/10010100111000/AttackBoxModule/actions/runs/47426870173) | 单靶机 Debian Bullseye / PHP 7.4 / SQLite / Apache / OpenSSH / Postfix / Gitea 1.22.0 / Chromium；注册投稿、管理员 Stored XSS、SQLite stacked-query 文件写入、Rosa/Axel SSH、Apache 日志凭据、sendmail、Gitea CVE-2024-6886 至 root 完整通过。三枚 1.0.0 Flag 与三个 Challenge 答案一致；镜像 352,325,657 bytes，运行样本 238.9 MiB / 86 PIDs。私有 Employee Management dashboard 的重建边界见 SOURCE-LOCK。 |
| Code | [PR #175 merged](https://github.com/10010100111000/AttackBoxModule/pull/175)、[main E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005600517)、[main GHCR](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005600357) | passed | 已在 main 单靶机独立 HTTP→User Flag→SQLite 凭据→SSH martin→真实 sudo Backy→Root Flag 全链验收；两枚 Flag 匹配 0.1.0 发布 Manifest。镜像 `code-latest` 及不可变 `code-sha-f76d222c7359` 已发布，digest `sha256:dd05161392cbf80b2e36729293930cbf6e73140e39879d2976e0dd134dca58cf`；无 Worker 变更。 |
| Conversor | [PR #205](https://github.com/10010100111000/AttackBoxModule/pull/205) / [Root Web→User→Root E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016385) / [GHCR](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016122) | E2E 通过 | Release 0.2.0 三阶段完整链已合并并发布。needrestart 3.7 / CVE-2024-48990 Root 需要目标容器私有 PID namespace 内的 per-target CAP_SYS_PTRACE；不使用 privileged、host PID、SYS_ADMIN 或 Docker Socket。镜像 269,313,560 bytes；运行样本 59.1 MiB / 68 PIDs。GHCR tag conversor-latest 与 conversor-sha-4ffbc8820950，digest sha256:5aac287fefd9973b9234f49e9dcfc6010dd0129f4da9e4e32496b0849d3a357a。 |
| Cronos | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238) | 一台 Ubuntu 24.04 目标、真实 BIND9 DNS AXFR、Apache 多 VHost、PHP mysqli/MariaDB 注入、真实 ping 命令执行、Laravel 13.45.0 Artisan 与 root Cron 提权；四枚版本化 Flag、五道 Challenge 均通过独立加严 E2E。镜像 145,685,786 bytes，内存 146.3 MiB，32 PIDs。PR #134 未合并或发布。 |
| Cursed Stale Policy | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46173478010) |
| Delivery | [单目标三阶段完整 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47203717412)、[最终 PR-head E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47203155375) | 单一 Debian 10/Buster 容器，真实 osTicket / Postfix / Mattermost / MariaDB / OpenSSH。工单别名邮件验证 -> Internal Web Flag（TryToPwn 教学扩展）-> SSH maildeliverer User Flag -> bcrypt 离线恢复与真实 su Root Flag；错误工单邮箱和无效验证 Token 均被拒绝，容器重启后工单线程、验证账户和 SSH 账户持久。镜像 849,055,778 bytes，运行内存 198.4 MiB，67 PIDs。原始 HTB 目标为 User/Root；osTicket 精确补丁版本未确认；ticket-alias adapter 属于已披露的集成重建。PR #203 待合并。 |
| Devvortex | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46017292203) |
| Django Debug Xss | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46239409374) | 单靶机完整 E2E 通过：PostgreSQL duplicate-key -> Django 1.11.4 DEBUG XSS -> 编辑部 Chromium 会话 -> 受保护 Flag -> 独立非 root 攻击端回调。镜像 180482005 bytes，运行内存 155.1 MiB，71 PIDs。Worker 部署不在本次验收范围。 |
| Dog | [分阶段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461)、[业务回归](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993215824) | **已由 PR #164 合并 main（`0b14be9f8ea8`）并自动发布**，[CI #46995623198](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995623198) 验证 `ghcr.io/10010100111000/attackbox-labs:dog-latest` 与不可变标签 `dog-sha-0b14be9f8ea8`。真实 Backdrop CMS 1.27.1 多篇博客、搜索、账户登录、文章新建/编辑、FAQ 社区导航均通过正常业务 CI。独立非特权客户端从 HTTP Git 历史恢复 CMS 凭据，再通过原生模块安装取得 Web Flag，OpenSSH 得到 User Flag，真实 sudo Bee 取得 Root Flag；3 枚固定版本 Flag 同步到 3 个 Challenge。属于真实网络分阶段验证，非一次无缝连续会话。目标镜像 163441667 字节，运行内存 178.2 MiB、25 PIDs。 |
| Down | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46957566005) | 0.3.0 单靶机四枚独立版本化 Flag、五道 Challenge 完整 E2E 通过：curl file:// 本地文件读 → netcat www-data 执行 → PSWM 1.5 密文恢复和 aleks SSH → sudo Root。权限检查通过；目标镜像 92,433,014 bytes、14.66 MiB 内存、9 PIDs。PR #129 尚未合并，GHCR 未发布。 |
| Editorial | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46053249839) |
| Environment | [Full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46688468671) | Laravel 11.30.0/CVE-2024-52301 登录绕过 -> 真实 UniSharp v2.8.1 上传/PHP 执行 -> Web Flag -> GPG 凭据恢复 -> SSH hish/User Flag -> sudo BASH_ENV/Root Flag。单目标、独立 UID 65534 攻击者；三枚 Flag 与 Manifest、镜像种子和两道 Challenge 答案一致。镜像 212,852,620 bytes，运行内存 65.5 MiB，66 PIDs。原机 UniSharp 精确补丁版本未确认；User Flag 权限调整为 hish:hish 0600 是已披露的教学偏差。 |
| Era | [5 Flag 目标](https://github.com/10010100111000/AttackBoxModule/actions/runs/46984455426)、[Web SSH2 / Root Cron 分段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46986576791)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/46986892395) | **已合并 main（PR #136、#142、#147）**，一台真实 PHP/SQLite/FTP/SSH2/ELF 靶机、5 枚版本化 Flag / 6 道 Challenge。Archive/Identity/FTP/User/Root 目标值分别取得并与答案匹配；Web 预览实际打开 SSH2 命令流、ELF 签名缺陷触发真正 Root Cron 取得 Root Flag。**属于分段 E2E，不是完整连续五阶段攻击链**；User Web 盲执行和 SSH2 读取 User Flag 分别验证。 |
| Forge | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46298078823) | 单靶机五道复用 Challenge、四枚独立版本化 Flag：真实重定向 SSRF 读取内部公告 Flag；第二层 urllib FTP 读取 ftp.txt Flag；FTP chroot 内的 SSH 私钥登录后读取 user.txt Flag；sudo Python pdb 提取 Root Flag；另有综合题。镜像 92,356,422 bytes，运行内存 35.96 MiB，61 PIDs。只交付靶机镜像。 |
| Funnel | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46305308041) | 单靶机 E2E 通过：匿名 vsftpd FTP 下载邮件和密码策略 PDF -> SSH 凭据恢复 -> OpenSSH 登录 -> SSH 本地端口转发 -> PostgreSQL 15 数据库 Flag。单枚版本化 Flag 烘焙进镜像并同步 Challenge。镜像 142418142 bytes，运行内存 47.71 MiB，10 PIDs。只交付靶机镜像；临时攻击端 UID 65534，不发布。 |
| Gavel | [4-Flag independent E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407) | 单目标、独立非 root 攻击端依次通过 PDO sort SQLi 读取数据库 Flag 01、Runkit `www-data` Web Flag、PTY 认证 `su` User Flag、原生 `gaveld` `RULE_PATH` Root Flag；四枚版本化 Flag 与镜像种子、累计 Challenge 答案一致。原始 ELF 未公开，原生工具仍属于协议/行为重建，不冒充原始二进制。 |
| Goodgames | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46011059390) |
| HackNet | [五阶段玩家路径 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47416236959)、[业务 smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/47416214453) | 单目标 Django 模板注入、Mikey SSH、FileBasedCache pickle、Sandy、GPG 历史 SQL 快照与 Root 凭据复用；五枚 Flag 通过独立 Kali AttackBox 验证。母稿与两份累积 Challenge Writeup 已生成。 |
| Headless | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46292674223) | 单靶机三道复用 Challenge、两枚版本化 Flag。真实 User-Agent blind XSS -> 持久 Chromium 管理员会话 -> Dashboard 命令注入 -> User Flag；sudo syscheck 相对路径执行 -> Root Flag。CI 客户端 UID 65534，不发布。镜像 325,828,215 bytes，运行内存 278.1 MiB，117 PIDs。只交付靶机镜像。 |
| Health | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169948767)、[最终 PR-head E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169934468) | 单容器 Debian 12 / PHP 8.3 / Laravel 13.17+ / MariaDB 10.11；真实 Gogs 0.5.5.1010 Beta。普通 Webhook CRUD、重定向 SSRF、Gogs SQLi、PBKDF2 凭据恢复、SSH User、Root cron 文件读取与 SSH Root 全链通过。三枚版本化 Flag、三个累积 Challenge；镜像 647,125,447 bytes，运行内存 130.2 MiB、33 PIDs；GHCR `health-latest` / `health-sha-b419b2fe010d` 已发布。 |
| Imagery | [PR #201](https://github.com/10010100111000/AttackBoxModule/pull/201) / [三 Flag 完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016202) | E2E 通过 | 单容器 Flask/Chromium/ImageMagick/Charcol；存储型 XSS、管理员路径遍历、凭据恢复、crop 命令注入、mark 与 root cron 完整验证。镜像 341,700,394 bytes；运行 247.1 MiB / 131 PIDs。PR #201 已合并，GHCR 已发布 imagery-latest 与 imagery-sha-79cefe98485b（sha256:e88d31497403329e8839cac5e5f80a27404c2a387ac1ffb18d599dca8eb904e8）。Web Flag 为 TryToPwn 教学扩展；原始应用源码与 Charcol 二进制不可得，差异已披露。 |
| Inject | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46286769401) | 单靶机、单 Web Challenge 完整 E2E 通过：真实 Java UrlResource 上传目录枚举与路径遍历 -> pom.xml 指纹识别 -> Spring Cloud Function Web 3.2.2 / CVE-2022-22963 -> /functionRouter SpEL RCE -> Web Flag 回调提取。镜像 110520594 bytes，运行内存 118.2 MiB，27 PIDs。只交付靶机镜像，测试客户端不发布；不包含 SSH、phil 或 Root 阶段。 |
| Intense | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46028110921) |
| Lab | E2E 证据 |
| Ledger | [单目标 HTTP + 桌面浏览器 smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/47143215578) | 单容器 MIT Flask 发票系统，三枚业务记录 Flag。正常卖家/管理员流程与三个真实 HTTP 阶段通过；桌面浏览器只做关键页面和发票控件 smoke，不做移动端或产品级 UI 验收。镜像 148,668,970 bytes，运行内存 56.49 MiB，3 PIDs。 |
| Nibbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172765294) |
| Nocturnal | [4-stage full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46938711430) | 单台 Ubuntu 20.04 独立复刻，四道 Challenge、四枚版本化 Flag：用户名枚举/IDOR 与 Amanda ODT、管理员备份 newline/Tab 命令注入、SQLite MD5/Tobias SSH、SSH 隧道与真实 ISPConfig 3.2.10p1 CVE-2023-46818 提权到 UID 0。独立 UID 65534 网络攻击者完整 E2E 通过；镜像 160080135 bytes、内存 109.1 MiB、46 PIDs。 |
| Nodeblog | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46243830114) | 单靶机三枚 Flag 完整 E2E 通过：MongoDB NoSQLi -> 受保护文章 Flag；libxml2 XXE -> 源码及第二枚 Flag；node-serialize 0.0.4 Cookie RCE -> 最终 Web Flag。目标镜像 165559342 bytes，运行内存 135.5 MiB，65 PIDs。只交付靶机镜像，CI 客户端不发布。 |
| OpenAdmin | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46182527173) |
| Outbound | [PR #220](https://github.com/10010100111000/AttackBoxModule/pull/220)、[四阶段完整 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47420711917)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47426870242) | Roundcube CVE-2025-49113 RCE → Jacob Session 解密 → 邮箱/SSH 凭据 → User → below CVE-2025-27591 Root。四枚 Flag、四份累计 Writeup、文档同步 CI 均通过。GHCR outbound-latest 与 outbound-sha-16c37fad0a1e，digest sha256:6db791c804892af1155ee0387c0e6bab4a90d1044a2e06c8b416620a1f029bda。镜像 440,599,247 bytes，启动 6 秒，内存 127.8 MiB / 42 PIDs。 |
| Pebbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46186287508) |
| Perfection | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47167560639) | 单容器 Ubuntu 22.04；真实 Ruby/Sinatra ERB SSTI 通过换行过滤绕过取得 User Flag，读取邮件密码策略与 SQLite SHA-256 后用 Hashcat 掩码恢复凭据，真实 SSH 登录并通过 sudo 取得 Root Flag。普通页面、计算器、完整 HTTP→Hashcat→SSH→sudo 攻击链、重启与健康检查均通过。镜像 68,073,528 bytes，运行内存 42.74 MiB，11 PIDs；GHCR `perfection-latest` 与 `perfection-sha-ecd70237353b` 已发布，digest `sha256:da58d2a274cf1bf32b05c0e9454a54e5cd9ce3340c500e7c6163d9066b28a0b3`。CI Susan 哈希使用合法短数字 fixture，差异记录在 source-lock.json。 |
| Photobomb | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46189363495) |
| Precious | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45902207628) |
| Previous | [四阶段完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47154889678) | Next.js 15.2.2 Middleware 授权绕过 -> 下载路径遍历（相邻 `flag2.txt`）-> 编译后 NextAuth 凭据 -> SSH User -> sudo Terraform Provider symlink Root。单目标 Ubuntu 22.04，镜像 154,089,873 bytes，运行内存 50.59 MiB，18 PIDs；四枚版本化 Flag 与五道 Challenge 一致。PR #189 已合并 main。 |
| Race | [Race Web + Linux release CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699) / [Lab image CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501857422) | 同一 Ubuntu 22.04 镜像提供两道 Challenge：Race Web（Web Security，www-data Web Flag）和 Race（Linux Privilege Escalation，max User Flag + FIFO/TOCTOU Root Flag）。Web/User/Root 1.1.0 已同步并通过完整 CI。最终镜像 123,289,994 bytes（117.6 MiB）。GHCR 未发布。 |
| Shocker | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46171387248) |
| Soccer | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46252880451) | 单靶机 E2E 通过：真实 Tiny File Manager 2.4.3 上传 -> Nginx vhost 发现 -> WebSocket Boolean Blind SQLi -> MariaDB accounts.goal 精确 Flag。Flag 由 CI 生成并烘焙进数据库种子，无运行时注入、无独立 user.txt。镜像 165242605 bytes，运行内存 116.6 MiB，36 PIDs。只交付靶机镜像；标准库测试客户端临时运行、UID 65534，不发布。 |
| Trick | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46258786402) | 单靶机四道独立 Challenge、四枚版本化 Flag 完整 E2E 通过：Payroll Records（MariaDB Boolean-blind SQLi）、File Disclosure（LOAD_FILE）、Marketing Access（PHP LFI/SSH）、Service Recovery（Fail2ban Root action）。域名使用 trick.test，题目指导用户逐步修改 AttackBox `/etc/hosts`。镜像 105895687 bytes，运行内存 109.3 MiB，45 PIDs。只交付靶机镜像，测试客户端不发布。 |
| Union | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46232965382) |
| Usage | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46166974469) |
| Validation | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46192146157) |
| Wondercms Xss | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46241549046) | 单靶机完整 E2E 通过：真实 WonderCMS 3.4.2 contact form -> CVE-2023-41425 属性上下文 XSS -> 管理员 Chromium -> 受保护 Flag。正式交付仅靶机镜像；CI 辅助镜像不发布。 |
| Zipping | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46248323921) | 单靶机三枚 Flag 完整 E2E 通过：Archive Exposure（真实 PHP 配置读取）、Broken Query（MariaDB UNION 读取 internal_notes）、File to Execution（FILE + PHP LFI，以 www-data 执行）。镜像 123275607 bytes，运行内存 92.89 MiB，23 PIDs。Info-ZIP 与原 HTB p7zip 7z 的差异已披露。只交付靶机镜像。 |
|---|---|

## 其余 main Lab

| Lab | PR / CI | 状态 | 说明 |
|---|---|---|---|
| Underpass | [PR #135](https://github.com/10010100111000/AttackBoxModule/pull/135)、[分阶段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46988291072)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/46988857028) | configured | **已合并 main 并发布** `ghcr.io/10010100111000/attackbox-labs:underpass-latest` 及 `underpass-sha-9a9a3bfb9a72`。原生 daloRADIUS + SNMP/MariaDB/SSH/Mosh；**User（SSH）和 Root（Mosh UDP/PTY）两枚 Flag 均由独立客户端实际读取并与三道 Challenge 答案匹配**。这是分阶段 E2E 已通过；SNMP 到凭据恢复的完整发现链未重跑，故全链状态保持 `configured`。Web 写表单未验收。 |



| Strutted | [PR #213](https://github.com/10010100111000/AttackBoxModule/pull/213)、[分阶段 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/47365660283)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47366366140) | configured | Web、SSH 与 tcpdump Root 阶段分别通过独立 CI；尚无一次连续 Web RCE → SSH → Root 玩家 E2E，因此保留 configured / partial。 |

(../catalog/web-curriculum.json)。

> 当前快照：PR #217 更新后的 main 候选快照，2026-12-05。Lab、技能映射与制作状态以 catalog 为准；统计摘要由 `scripts/generate_lab_skill_coverage.py` 生成，CI 检查是否过期。

## 当前总览

<!-- BEGIN GENERATED WEB COVERAGE SUMMARY -->
## Current snapshot

- **53 台 Lab**
- **30 台统一 E2E 通过**
- **18 台专用完整攻击链 CI 通过**
- **3 台专用分段利用 E2E 通过**
- **2 台待完成**
- **0 台当前 E2E 失败**
- **35 个精选知识点/场景变体：14 个已完成、0 个进行中、21 个计划中、0 个阻塞**
- 旧字段 `lab_ci_status`：48 台 `full_chain_ci`、5 台 `partial`、0 台 `unverified`

### Full Web skill coverage

- **31 个 Academy 主题、220 个细分技能**，以 Lab 为单位统计。
- **49 / 51 台 Web Lab** 已声明细分技能；2 台 Web Lab 仍需映射审计。
- 另有 **2 台非 Web/网络服务 Lab**，不纳入 Web 技能映射缺口。
- **60 / 220 个细分技能**至少有一台 Lab 通过对应范围的 E2E。
- **129 条通过对应范围 E2E 的 Lab-to-Skill 映射**，覆盖 16 / 31 个主题。
- 只实现但未明确映射的技能不计入已验证覆盖。

完整逐台考察点见 [Lab-to-Skill 覆盖矩阵](LAB_SKILL_COVERAGE.md)。
<!-- END GENERATED WEB COVERAGE SUMMARY -->

## 已通过 E2E（统一或 Lab 专用）

当前 51 台 Lab 有相应 E2E 通过证据：30 台统一 E2E、18 台专用完整攻击链、3 台专用分阶段 E2E。Ledger 的三个 Flag 阶段分别通过真实 HTTP 客户端验证，不宣称为一条连续利用链；Previous 的四阶段连续攻击链由独立非特权攻击端完整验证；Perfection 的 Ruby ERB SSTI、Hashcat、SSH 与 sudo Root 链也已通过独立客户端完整验收。

| Lab | E2E 证据 |
|---|---|
| Dog | [分阶段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461)、[业务回归](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993215824) | **已由 PR #164 合并 main（`0b14be9f8ea8`）并自动发布**，[CI #46995623198](https://github.com/10010100111000/AttackBoxModule/actions/runs/46995623198) 验证 `ghcr.io/10010100111000/attackbox-labs:dog-latest` 与不可变标签 `dog-sha-0b14be9f8ea8`。真实 Backdrop CMS 1.27.1 多篇博客、搜索、账户登录、文章新建/编辑、FAQ 社区导航均通过正常业务 CI。独立非特权客户端从 HTTP Git 历史恢复 CMS 凭据，再通过原生模块安装取得 Web Flag，OpenSSH 得到 User Flag，真实 sudo Bee 取得 Root Flag；3 枚固定版本 Flag 同步到 3 个 Challenge。属于真实网络分阶段验证，非一次无缝连续会话。目标镜像 163441667 字节，运行内存 178.2 MiB、25 PIDs。 |
| Soccer | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46252880451) | 单靶机 E2E 通过：真实 Tiny File Manager 2.4.3 上传 -> Nginx vhost 发现 -> WebSocket Boolean Blind SQLi -> MariaDB accounts.goal 精确 Flag。Flag 由 CI 生成并烘焙进数据库种子，无运行时注入、无独立 user.txt。镜像 165242605 bytes，运行内存 116.6 MiB，36 PIDs。只交付靶机镜像；标准库测试客户端临时运行、UID 65534，不发布。 |
| Trick | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46258786402) | 单靶机四道独立 Challenge、四枚版本化 Flag 完整 E2E 通过：Payroll Records（MariaDB Boolean-blind SQLi）、File Disclosure（LOAD_FILE）、Marketing Access（PHP LFI/SSH）、Service Recovery（Fail2ban Root action）。域名使用 trick.test，题目指导用户逐步修改 AttackBox `/etc/hosts`。镜像 105895687 bytes，运行内存 109.3 MiB，45 PIDs。只交付靶机镜像，测试客户端不发布。 |
| Inject | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46286769401) | 单靶机、单 Web Challenge 完整 E2E 通过：真实 Java UrlResource 上传目录枚举与路径遍历 -> pom.xml 指纹识别 -> Spring Cloud Function Web 3.2.2 / CVE-2022-22963 -> /functionRouter SpEL RCE -> Web Flag 回调提取。镜像 110520594 bytes，运行内存 118.2 MiB，27 PIDs。只交付靶机镜像，测试客户端不发布；不包含 SSH、phil 或 Root 阶段。 |
| Zipping | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46248323921) | 单靶机三枚 Flag 完整 E2E 通过：Archive Exposure（真实 PHP 配置读取）、Broken Query（MariaDB UNION 读取 internal_notes）、File to Execution（FILE + PHP LFI，以 www-data 执行）。镜像 123275607 bytes，运行内存 92.89 MiB，23 PIDs。Info-ZIP 与原 HTB p7zip 7z 的差异已披露。只交付靶机镜像。 |
| Nodeblog | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46243830114) | 单靶机三枚 Flag 完整 E2E 通过：MongoDB NoSQLi -> 受保护文章 Flag；libxml2 XXE -> 源码及第二枚 Flag；node-serialize 0.0.4 Cookie RCE -> 最终 Web Flag。目标镜像 165559342 bytes，运行内存 135.5 MiB，65 PIDs。只交付靶机镜像，CI 客户端不发布。 |
| Wondercms Xss | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46241549046) | 单靶机完整 E2E 通过：真实 WonderCMS 3.4.2 contact form -> CVE-2023-41425 属性上下文 XSS -> 管理员 Chromium -> 受保护 Flag。正式交付仅靶机镜像；CI 辅助镜像不发布。 |
| Alert | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46174585608) |
| Base | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46022242878) |
| Bashed | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172107125) |
| Bike | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45899322346) |
| Bountyhunter | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46288465048) | 单靶机、三个复用 Challenge、两枚版本化 Flag。真实 PHP/libxml XXE + php://filter -> development SSH/User Flag -> sudo Skytrain Python eval/Root Flag。Flag 由 CI 生成并烘焙进镜像，Manifest 与三个 Challenge 答案同步；entrypoint 不接受运行时 Flag 注入。镜像 30,141,287 bytes，运行内存 9.238 MiB，31 PIDs。只交付靶机镜像。 |
| Cap | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46066988029) |
| Cursed Stale Policy | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46173478010) |
| Devvortex | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46017292203) |
| Django Debug Xss | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46239409374) | 单靶机完整 E2E 通过：PostgreSQL duplicate-key -> Django 1.11.4 DEBUG XSS -> 编辑部 Chromium 会话 -> 受保护 Flag -> 独立非 root 攻击端回调。镜像 180482005 bytes，运行内存 155.1 MiB，71 PIDs。Worker 部署不在本次验收范围。 |
| Editorial | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46053249839) |
| Headless | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46292674223) | 单靶机三道复用 Challenge、两枚版本化 Flag。真实 User-Agent blind XSS -> 持久 Chromium 管理员会话 -> Dashboard 命令注入 -> User Flag；sudo syscheck 相对路径执行 -> Root Flag。CI 客户端 UID 65534，不发布。镜像 325,828,215 bytes，运行内存 278.1 MiB，117 PIDs。只交付靶机镜像。 |
| Forge | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46298078823) | 单靶机五道复用 Challenge、四枚独立版本化 Flag：真实重定向 SSRF 读取内部公告 Flag；第二层 urllib FTP 读取 ftp.txt Flag；FTP chroot 内的 SSH 私钥登录后读取 user.txt Flag；sudo Python pdb 提取 Root Flag；另有综合题。镜像 92,356,422 bytes，运行内存 35.96 MiB，61 PIDs。只交付靶机镜像。 |
| Funnel | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46305308041) | 单靶机 E2E 通过：匿名 vsftpd FTP 下载邮件和密码策略 PDF -> SSH 凭据恢复 -> OpenSSH 登录 -> SSH 本地端口转发 -> PostgreSQL 15 数据库 Flag。单枚版本化 Flag 烘焙进镜像并同步 Challenge。镜像 142418142 bytes，运行内存 47.71 MiB，10 PIDs。只交付靶机镜像；临时攻击端 UID 65534，不发布。 |
| Goodgames | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46011059390) |
| Nibbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46172765294) |
| Precious | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/45902207628) |
| Shocker | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46171387248) |
| Usage | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46166974469) |
| Union | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46232965382) |
| Validation | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46192146157) |
| Intense | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46028110921) |
| OpenAdmin | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46182527173) |
| Pebbles | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46186287508) |
| Perfection | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47167560639) | 单容器 Ubuntu 22.04；真实 Ruby/Sinatra ERB SSTI 通过换行过滤绕过取得 User Flag，读取邮件密码策略与 SQLite SHA-256 后用 Hashcat 掩码恢复凭据，真实 SSH 登录并通过 sudo 取得 Root Flag。普通页面、计算器、完整 HTTP→Hashcat→SSH→sudo 攻击链、重启与健康检查均通过。镜像 68,073,528 bytes，运行内存 42.74 MiB，11 PIDs；GHCR `perfection-latest` 与 `perfection-sha-ecd70237353b` 已发布，digest `sha256:da58d2a274cf1bf32b05c0e9454a54e5cd9ce3340c500e7c6163d9066b28a0b3`。CI Susan 哈希使用合法短数字 fixture，差异记录在 source-lock.json。 |
| Photobomb | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46189363495) |
| Strutted | [PR 分阶段 Flag CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/47365660283)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47366366140) | 已通过 PR #213 合并 main。单一 Ubuntu 22.04 Docker 目标，三枚固定 Flag、两道累积 Challenge。真实 Struts 6.3.0.1 旧 FileUploadInterceptor 上传路径执行 JSP，并读取 SQLite Web Flag；Tomcat 配置凭据复用到真实 OpenSSH james；sudo tcpdump 的 post-rotation helper 以 UID 0 运行并读取 Root Flag。正常图片托管业务、Flag/Quiz 一致性、权限边界、重启恢复通过。分阶段 CI 通过，不宣称一次连续 Web→SSH→Root 玩家 E2E。GHCR `strutted-latest` 与不可变 `strutted-sha-3a48bd43a351` 已发布，digest `sha256:a43e3c073ab3c51f544a16e183c97c0490c6687ba49eaf42a209841f090c0a60`。镜像 192,968,109 bytes，运行内存 168.3 MiB，50 PIDs。
| Race | [Race Web + Linux release CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699) / [Lab image CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501857422) | 同一 Ubuntu 22.04 镜像提供两道 Challenge：Race Web（Web Security，www-data Web Flag）和 Race（Linux Privilege Escalation，max User Flag + FIFO/TOCTOU Root Flag）。Web/User/Root 1.1.0 已同步并通过完整 CI。最终镜像 123,289,994 bytes（117.6 MiB）。GHCR 未发布。 |
| Environment | [Full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46688468671) | Laravel 11.30.0/CVE-2024-52301 登录绕过 -> 真实 UniSharp v2.8.1 上传/PHP 执行 -> Web Flag -> GPG 凭据恢复 -> SSH hish/User Flag -> sudo BASH_ENV/Root Flag。单目标、独立 UID 65534 攻击者；三枚 Flag 与 Manifest、镜像种子和两道 Challenge 答案一致。镜像 212,852,620 bytes，运行内存 65.5 MiB，66 PIDs。原机 UniSharp 精确补丁版本未确认；User Flag 权限调整为 hish:hish 0600 是已披露的教学偏差。 |

| Delivery | [单目标三阶段完整 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47203717412) | 单一 Debian 10/Buster 容器，真实 osTicket / Postfix / Mattermost / MariaDB / OpenSSH。工单别名邮件验证 -> Internal Web Flag（TryToPwn 教学扩展）-> SSH maildeliverer User Flag -> bcrypt 离线恢复与真实 su Root Flag；错误工单邮箱和无效验证 Token 均被拒绝，容器重启后工单线程、验证账户和 SSH 账户持久。镜像 849,055,778 bytes，运行内存 198.4 MiB，67 PIDs。原始 HTB 目标为 User/Root；osTicket 精确补丁版本未确认；ticket-alias adapter 属于已披露的集成重建。PR #203 待合并。 |
| Gavel | [4-Flag independent E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407) | 单目标、独立非 root 攻击端依次通过 PDO sort SQLi 读取数据库 Flag 01、Runkit `www-data` Web Flag、PTY 认证 `su` User Flag、原生 `gaveld` `RULE_PATH` Root Flag；四枚版本化 Flag 与镜像种子、累计 Challenge 答案一致。原始 ELF 未公开，原生工具仍属于协议/行为重建，不冒充原始二进制。 |
| Nocturnal | [4-stage full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46938711430) | 单台 Ubuntu 20.04 独立复刻，四道 Challenge、四枚版本化 Flag：用户名枚举/IDOR 与 Amanda ODT、管理员备份 newline/Tab 命令注入、SQLite MD5/Tobias SSH、SSH 隧道与真实 ISPConfig 3.2.10p1 CVE-2023-46818 提权到 UID 0。独立 UID 65534 网络攻击者完整 E2E 通过；镜像 160080135 bytes、内存 109.1 MiB、46 PIDs。 |

| Cronos | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238) | 一台 Ubuntu 24.04 目标、真实 BIND9 DNS AXFR、Apache 多 VHost、PHP mysqli/MariaDB 注入、真实 ping 命令执行、Laravel 13.45.0 Artisan 与 root Cron 提权；四枚版本化 Flag、五道 Challenge 均通过独立加严 E2E。镜像 145,685,786 bytes，内存 146.3 MiB，32 PIDs。PR #134 未合并或发布。 |
| Down | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46957566005) | 0.3.0 单靶机四枚独立版本化 Flag、五道 Challenge 完整 E2E 通过：curl file:// 本地文件读 → netcat www-data 执行 → PSWM 1.5 密文恢复和 aleks SSH → sudo Root。权限检查通过；目标镜像 92,433,014 bytes、14.66 MiB 内存、9 PIDs。PR #129 尚未合并，GHCR 未发布。 |

| Era | [5 Flag 目标](https://github.com/10010100111000/AttackBoxModule/actions/runs/46984455426)、[Web SSH2 / Root Cron 分段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46986576791)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/46986892395) | **已合并 main（PR #136、#142、#147）**，一台真实 PHP/SQLite/FTP/SSH2/ELF 靶机、5 枚版本化 Flag / 6 道 Challenge。Archive/Identity/FTP/User/Root 目标值分别取得并与答案匹配；Web 预览实际打开 SSH2 命令流、ELF 签名缺陷触发真正 Root Cron 取得 Root Flag。**属于分段 E2E，不是完整连续五阶段攻击链**；User Web 盲执行和 SSH2 读取 User Flag 分别验证。 |
| Code | [PR #175 merged](https://github.com/10010100111000/AttackBoxModule/pull/175)、[main E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005600517)、[main GHCR](https://github.com/10010100111000/AttackBoxModule/actions/runs/47005600357) | passed | 已在 main 单靶机独立 HTTP→User Flag→SQLite 凭据→SSH martin→真实 sudo Backy→Root Flag 全链验收；两枚 Flag 匹配 0.1.0 发布 Manifest。镜像 `code-latest` 及不可变 `code-sha-f76d222c7359` 已发布，digest `sha256:dd05161392cbf80b2e36729293930cbf6e73140e39879d2976e0dd134dca58cf`；无 Worker 变更。 |
| BoardLight | [连续 Web→SSH→Root E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132270054) / [GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/47132990252) | **已合并 main 并发布。** 原版 Dolibarr 17.0.0 Website PHP 大小写权限绕过取得 Web Flag；同一 Web RCE 读取真实 CRM 凭据并通过 SSH 登录 larissa 取得 User Flag；保持同一 SSH 身份调用原生 Enlightenment SUID 程序取得 Root Flag。单一 CI 客户端、单一目标容器、连续攻击路径；镜像 285,143,425 bytes、运行内存 110.6 MiB。GHCR：`ghcr.io/10010100111000/attackbox-labs:boardlight-latest`. |
| Ledger | [单目标 HTTP + 桌面浏览器 smoke](https://github.com/10010100111000/AttackBoxModule/actions/runs/47143215578) | 单容器 MIT Flask 发票系统，三枚业务记录 Flag。正常卖家/管理员流程与三个真实 HTTP 阶段通过；桌面浏览器只做关键页面和发票控件 smoke，不做移动端或产品级 UI 验收。镜像 148,668,970 bytes，运行内存 56.49 MiB，3 PIDs。 |
| Health | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169948767) | 单容器 Debian 12 / PHP 8.3 / Laravel 13.17+ / MariaDB 10.11；真实 Gogs 0.5.5.1010 Beta。普通 Webhook CRUD、重定向 SSRF、Gogs SQLi、PBKDF2 凭据恢复、SSH User、Root cron 文件读取与 SSH Root 全链通过。三枚版本化 Flag、三个累积 Challenge；镜像 647,125,447 bytes，运行内存 130.2 MiB、33 PIDs；GHCR `health-latest` / `health-sha-b419b2fe010d` 已发布。 |
| Previous | [四阶段完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47154889678) | Next.js 15.2.2 Middleware 授权绕过 -> 下载路径遍历（相邻 `flag2.txt`）-> 编译后 NextAuth 凭据 -> SSH User -> sudo Terraform Provider symlink Root。单目标 Ubuntu 22.04，镜像 154,089,873 bytes，运行内存 50.59 MiB，18 PIDs；四枚版本化 Flag 与五道 Challenge 一致。PR #189 已合并 main。 |
| Imagery | [PR #201](https://github.com/10010100111000/AttackBoxModule/pull/201) / [三 Flag 完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016202) | E2E 通过 | 单容器 Flask/Chromium/ImageMagick/Charcol；存储型 XSS、管理员路径遍历、凭据恢复、crop 命令注入、mark 与 root cron 完整验证。镜像 341,700,394 bytes；运行 247.1 MiB / 131 PIDs。PR #201 已合并，GHCR 已发布 imagery-latest 与 imagery-sha-79cefe98485b（sha256:e88d31497403329e8839cac5e5f80a27404c2a387ac1ffb18d599dca8eb904e8）。Web Flag 为 TryToPwn 教学扩展；原始应用源码与 Charcol 二进制不可得，差异已披露。 |
| Cat | [完整攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47202837446) | 单靶机 Debian Bullseye / PHP 7.4 / SQLite / Apache / OpenSSH / Postfix / Gitea 1.22.0 / Chromium；注册投稿、管理员 Stored XSS、SQLite stacked-query 文件写入、Rosa/Axel SSH、Apache 日志凭据、sendmail、Gitea CVE-2024-6886 至 root 完整通过。三枚 1.0.0 Flag 与三个 Challenge 答案一致；镜像 352,325,657 bytes，运行样本 238.9 MiB / 86 PIDs。私有 Employee Management dashboard 的重建边界见 SOURCE-LOCK。 |
| Conversor | [PR #205](https://github.com/10010100111000/AttackBoxModule/pull/205) / [Root Web→User→Root E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016385) / [GHCR](https://github.com/10010100111000/AttackBoxModule/actions/runs/47198016122) | E2E 通过 | Release 0.2.0 三阶段完整链已合并并发布。needrestart 3.7 / CVE-2024-48990 Root 需要目标容器私有 PID namespace 内的 per-target CAP_SYS_PTRACE；不使用 privileged、host PID、SYS_ADMIN 或 Docker Socket。镜像 269,313,560 bytes；运行样本 59.1 MiB / 68 PIDs。GHCR tag conversor-latest 与 conversor-sha-4ffbc8820950，digest sha256:5aac287fefd9973b9234f49e9dcfc6010dd0129f4da9e4e32496b0849d3a357a。 |

| Artificial | [六阶段独立玩家 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/47383536316) | 单一 Ubuntu 20.04 目标 + 独立 UID 65534 攻击端，六阶段连续验证：真实 TensorFlow HDF5 Lambda -> SQLite 用户/模型记录 -> MD5/SSH User -> Backrest JWT -> Snapshot Restore/签名下载 -> Restic password-command UID 0 / Root。两份累积 Challenge 共用一台靶机；原题 User/Root 路径保留。镜像 403,301,796 bytes，运行内存 229.1 MiB，33 PIDs；攻击端镜像 325,672,859 bytes。原 Flask 源码部分不可得，路由/UI 按公开观察重建；Worker 部署不在本仓库验收范围。 |

## 其余 main Lab

| Lab | PR / CI | 状态 | 说明 |
|---|---|---|---|
| Underpass | [PR #135](https://github.com/10010100111000/AttackBoxModule/pull/135)、[分阶段 E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46988291072)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/46988857028) | configured | **已合并 main 并发布** `ghcr.io/10010100111000/attackbox-labs:underpass-latest` 及 `underpass-sha-9a9a3bfb9a72`。原生 daloRADIUS + SNMP/MariaDB/SSH/Mosh；**User（SSH）和 Root（Mosh UDP/PTY）两枚 Flag 均由独立客户端实际读取并与三道 Challenge 答案匹配**。这是分阶段 E2E 已通过；SNMP 到凭据恢复的完整发现链未重跑，故全链状态保持 `configured`。Web 写表单未验收。 |



## 状态定义

- `e2e_ci_status=passed`：对应 Lab 明确声明的测试范围已经通过；`e2e_ci_type=dedicated_lab_segmented` 指分段核对机制和 Flag，不代表从零连续走完整条攻击链。
- `e2e_ci_status=pending`：尚未建立当前统一标准下的专用完整 E2E。
- `e2e_ci_status=configured`：专用工作流已建立，尚未取得完整攻击链通过记录。
- `e2e_ci_status=failed`：最近一次当前 E2E 失败；需区分靶机缺陷与测试 harness 缺陷。
- `lab_ci_status`：历史 CI 分类，不代替当前统一 E2E 结果。

## 下一步

**当前 catalog 共 53 台 Lab，51 台具备相应 E2E 通过证据（30 台统一、18 台专用完整链、3 台专用分阶段），其余 2 台待完成：Underpass（完整发现链）与 Strutted（连续攻击链）。**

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
