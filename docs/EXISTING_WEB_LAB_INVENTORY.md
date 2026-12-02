# main 分支靶机清单

> 本文仅作为阅读入口；机器状态、CI 工作流、运行证据、提交 SHA 和 backlog 的唯一事实来源是 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)。

> 当前快照：main，2026-12-03。Lab、技能映射与制作状态以 catalog 为准；统计摘要由 `scripts/generate_lab_skill_coverage.py` 生成，CI 检查是否过期。

## 当前总览

<!-- BEGIN GENERATED WEB COVERAGE SUMMARY -->
## Current snapshot

- **40 台 Lab**
- **30 台统一 E2E 通过**
- **7 台专用完整攻击链 CI 通过**
- **3 台待完成**
- **0 台当前 E2E 失败**
- **35 个精选知识点/场景变体：14 个已完成、0 个进行中、21 个计划中、0 个阻塞**
- 旧字段 `lab_ci_status`：37 台 `full_chain_ci`、2 台 `partial`、1 台 `unverified`

### Full Web skill coverage

- **31 个 Academy 主题、219 个细分技能**，以 Lab 为单位统计。
- **36 / 38 台 Web Lab** 已声明细分技能；2 台 Web Lab 仍需映射审计。
- 另有 **2 台非 Web/网络服务 Lab**，不纳入 Web 技能映射缺口。
- **51 / 219 个细分技能**至少有一台 Lab 通过完整 E2E。
- **93 条通过 E2E 的 Lab-to-Skill 映射**，覆盖 14 / 31 个主题。
- 只实现但未明确映射的技能不计入已验证覆盖。

完整逐台考察点见 [Lab-to-Skill 覆盖矩阵](LAB_SKILL_COVERAGE.md)。
<!-- END GENERATED WEB COVERAGE SUMMARY -->

## 已通过 E2E（统一或 Lab 专用）

以下 37 台当前 PR 分支 Lab 已由独立攻击端通过真实网络入口完成预期攻击链并取回精确 Flag：30 台通过统一 E2E，Race、Environment、Nocturnal、Gavel、Down、Cronos 和 Dog 通过专用完整攻击链 CI。Down 已在 main 并发布；Cronos 仍在 PR #134，尚未合并或发布。

| Lab | E2E 证据 |
|---|---|
| Dog | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993663461) | 原生 Backdrop CMS 1.27.1 + 真实 Git 历史恢复账号与密码 -> CMS 插件安装读取 Web Flag -> OpenSSH 用户 Flag -> sudo Bee Root Flag；三个 Flag 与版本化 0.1.0 Manifest 及三道 Challenge 同步。非特权客户端分阶段 E2E 通过，业务 CI [#46993215824](https://github.com/10010100111000/AttackBoxModule/actions/runs/46993215824) 通过新增/编辑、搜索、FAQ/社区导航和重启持久化。镜像 163441667 bytes，运行内存 178.2 MiB，25 PIDs。当前 PR 分支尚未合并 main 或发布 GHCR。 |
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
| Photobomb | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46189363495) |
| Race | [Race Web + Linux release CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501844699) / [Lab image CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46501857422) | 同一 Ubuntu 22.04 镜像提供两道 Challenge：Race Web（Web Security，www-data Web Flag）和 Race（Linux Privilege Escalation，max User Flag + FIFO/TOCTOU Root Flag）。Web/User/Root 1.1.0 已同步并通过完整 CI。最终镜像 123,289,994 bytes（117.6 MiB）。GHCR 未发布。 |
| Environment | [Full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46688468671) | Laravel 11.30.0/CVE-2024-52301 登录绕过 -> 真实 UniSharp v2.8.1 上传/PHP 执行 -> Web Flag -> GPG 凭据恢复 -> SSH hish/User Flag -> sudo BASH_ENV/Root Flag。单目标、独立 UID 65534 攻击者；三枚 Flag 与 Manifest、镜像种子和两道 Challenge 答案一致。镜像 212,852,620 bytes，运行内存 65.5 MiB，66 PIDs。原机 UniSharp 精确补丁版本未确认；User Flag 权限调整为 hish:hish 0600 是已披露的教学偏差。 |

| Gavel | [4-Flag independent E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46954403407) | 单目标、独立非 root 攻击端依次通过 PDO sort SQLi 读取数据库 Flag 01、Runkit `www-data` Web Flag、PTY 认证 `su` User Flag、原生 `gaveld` `RULE_PATH` Root Flag；四枚版本化 Flag 与镜像种子、累计 Challenge 答案一致。原始 ELF 未公开，原生工具仍属于协议/行为重建，不冒充原始二进制。 |
| Nocturnal | [4-stage full-chain E2E](https://github.com/10010100111000/AttackBoxModule/actions/runs/46938711430) | 单台 Ubuntu 20.04 独立复刻，四道 Challenge、四枚版本化 Flag：用户名枚举/IDOR 与 Amanda ODT、管理员备份 newline/Tab 命令注入、SQLite MD5/Tobias SSH、SSH 隧道与真实 ISPConfig 3.2.10p1 CVE-2023-46818 提权到 UID 0。独立 UID 65534 网络攻击者完整 E2E 通过；镜像 160080135 bytes、内存 109.1 MiB、46 PIDs。 |

| Cronos | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238) | 一台 Ubuntu 24.04 目标、真实 BIND9 DNS AXFR、Apache 多 VHost、PHP mysqli/MariaDB 注入、真实 ping 命令执行、Laravel 13.45.0 Artisan 与 root Cron 提权；四枚版本化 Flag、五道 Challenge 均通过独立加严 E2E。镜像 145,685,786 bytes，内存 146.3 MiB，32 PIDs。PR #134 未合并或发布。 |
| Down | [CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46957566005) | 0.3.0 单靶机四枚独立版本化 Flag、五道 Challenge 完整 E2E 通过：curl file:// 本地文件读 → netcat www-data 执行 → PSWM 1.5 密文恢复和 aleks SSH → sudo Root。权限检查通过；目标镜像 92,433,014 bytes、14.66 MiB 内存、9 PIDs。PR #129 尚未合并，GHCR 未发布。 |

## 其余 main Lab

| Lab | PR / CI | 状态 | 说明 |
|---|---|---|---|
| Conversor | [PR #111](https://github.com/10010100111000/AttackBoxModule/pull/111) | pending | 已合并到 main，基础构建、Web、Flag CI 已通过；完整攻击链未验收 |
| Era | [PR #136](https://github.com/10010100111000/AttackBoxModule/pull/136) | pending | 独立分支 `lab/htb-era`：PHP 文件网站、5 Flag / 6 Challenge 已提交，CI 镜像构建与运行检查尚未通过；不计入已验证技能覆盖。 |

| Underpass | [PR #135](https://github.com/10010100111000/AttackBoxModule/pull/135)、[服务 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46983976827)、[GHCR 发布](https://github.com/10010100111000/AttackBoxModule/actions/runs/46984410088) | configured | **已合并 main 并自动发布** `ghcr.io/10010100111000/attackbox-labs:underpass-latest`，及不可变标签 `underpass-sha-e4e52034e942`。真实 daloRADIUS 2.2 beta、SNMP/MariaDB/SSH/Mosh 单容器和 2 Flag/3 Challenge 已通过镜像构建、原生 Web/服务/答案检查；[分阶段读取 CI](https://github.com/10010100111000/AttackBoxModule/actions/runs/46987818474) 已通过：独立 SSH 读取 User Flag、真实 Mosh UDP/PTY Root UID 0 读取 Root Flag，两者与 Challenge 答案一致；没有从 SNMP 重走全部前置步骤，故完整链路状态仍是 `configured`。Web 表单写操作未验收。 |



## 状态定义

- `e2e_ci_status=passed`：独立攻击端通过真实网络入口完成预期路径，并精确取回当前 Flag。
- `e2e_ci_status=pending`：尚未建立当前统一标准下的专用完整 E2E。
- `e2e_ci_status=configured`：专用工作流已建立，尚未取得完整攻击链通过记录。
- `e2e_ci_status=failed`：最近一次当前 E2E 失败；需区分靶机缺陷与测试 harness 缺陷。
- `lab_ci_status`：历史 CI 分类，不代替当前统一 E2E 结果。

## 下一步

**当前 PR 分支 catalog 有 40 台 Lab：37 台当前完整 E2E 通过（30 台统一、7 台专用）。Cronos 的四枚 Flag 和五道 Challenge 已在 PR #134 通过独立网络全链验收，尚未合并或发布；Conversor 仍按其 Web/User 实现范围待完整 E2E。** 原有 Race、Environment、Gavel 和 Down 状态不受本轮修改影响。 Underpass 的真实 Operator 登录、9 条 RADIUS 账户、PHP 语法、Flag 映射、服务启动及 GHCR 主分支发布已通过；已独立验证 SSH User 和 Mosh Root 两个分阶段 Flag 读取；未重走完整发现路径、未验证写表单，故完整链 E2E 仍归类为 `configured`。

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
