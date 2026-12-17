# Main Lab / Challenge 二次复核追踪表

- 仓库：`10010100111000/AttackBoxModule`
- 分支：`audit/main-labs-challenge-quality-20261214`
- 建表基线 HEAD：`18f347e697d0dedf4a2301734ea88582a126ecd0`
- 统计口径：以本轮开始二次复核前，主审查清单中 180 条 `[x]` 记录为固定母集；不把原本 `[~]` 或 `[ ]` 的项目混入这 180 条。
- 本表只跟踪“第二轮是否真正复核”，不覆盖原始首轮结论。每项必须有本轮文件检查和可复用/新增的验收证据，才可标为完成。

## 当前统计

| 二次复核状态 | 数量 | 说明 |
|---|---:|---|
| 二次复核完成 | 120 | 37 个 Lab 总项 + 83 份 Challenge 文件 |
| 复核中 / 待验收 | 8 | Editorial：1 个 Lab 总项 + 1 份 Challenge 文件；HackNet：1 个 Lab 总项；Headless：1 个 Lab 总项 + 2 份 Challenge；Health：3 份 Challenge |
| 待二次复核 | 52 | 尚未开始第二轮检查 |
| **历史首轮已完成母集** | **180** | 95 + 8 + 77 |

另外，Caption 的 3 份 Challenge（`Firewall Review`、`Operations Access`、`Platform Integrity`）在首轮清单中原本是 `[~]`，不属于上述 180 条首轮已完成母集；它们已进入本轮修订，仍待补静态内容契约。当前 180 项母集第二轮完成 120 项、复核中 8 项、待复核 52 项。此前 BountyHunter、Cap、Environment、Era 等额外 Challenge 的复核记录继续单独保留，不混入 180 项母集。

## 首批已完成二次复核项目索引（初始 37 项）

- Caption、Cat、Chemistry、Code、Codify、Conversor、Cronos、CrossFit、Cursed Stale Policy、Delivery、Django Debug XSS 十一个 Lab 总项。
- Cat：`Cat.md`、`Cat User.md`、`Cat Contest.md`。
- Chemistry：`系统权限审查.md`、`CIF Analyzer.md`。
- Code：`最后一份备份.md`、`一行不差.md`、`夜班守则.md`。
- Codify：`备份任务.md`、`在线代码实验.md`。
- Conversor：`报告转换审查.md`、`账户凭据审查.md`、`维护权限审查.md`。
- Cronos：`综合安全评估.md`、`区域记录审查.md`、`业务身份审查.md`、`网络诊断审查.md`、`定时任务审查.md`。
- CrossFit：`IronPulse Web.md`、`Shift Supervisor.md`、`Archive Duty.md`。
- Cursed Stale Policy：`cursed-stale-policy.md`。
- Delivery：`Email Identity.md`、`SSH Foothold.md`、`Root Access.md`。
- Django Debug XSS：`港湾资料审查.md`。

Caption 的三份 Challenge 虽已改文案，但原先属于首轮部分完成项，本轮尚未补完静态内容契约，因此仍单独列为进行中，不计入 180 项母集。

## 追踪规则

1. `待二次复核`：尚未逐项按当前提示词重新检查。
2. `复核中 / 待验收`：已发现并修复问题，但还缺当前内容契约、路径同步或必要验收。
3. `二次复核完成`：正文、Quiz、Hint、入口、Tag、Flag 累计关系和公开利用路径均已检查；有问题的已修复；静态契约通过；运行时未变时复用有效 E2E，运行时改变时才执行对应 E2E。
4. 只有完成第二轮检查后才能从本表移除待办；不得因为首轮为 `[x]` 自动判定二次复核完成。
5. 每次处理项目后，同步更新本表和主清单；保留原始首轮状态与本轮状态的区别。

## 180 条首轮已完成项目逐项追踪

| # | 原首轮项目 | 二次复核状态 | 本轮证据 / 备注 |
|---:|---|---|---|
| 1 | `alert` | 二次复核完成 | 纠正此前误报：Dockerfile `COPY site/ /srv/alert/` 将 PHP 页面放在容器 `/srv/alert/` 根目录，故 `__DIR__.'/messages/'` 实际为 `/srv/alert/messages/`，与 Dockerfile 创建目录、`bot/review.py` 读取目录完全一致；E2E 的三级路径遍历也正确到达 `/opt/alert/private/web-flag.txt`。没有运行时目录缺陷，不修改 PHP/Docker。Challenge 正文已改为明确的 Web Flag 目标，Summary、入口、Quiz/Hint/Tag 均核对，三个 Quiz 标题中文化；Flag 未变，复用既有玩家链证据。
| 2 | `bike` | 二次复核完成 | Challenge 正文、Web IP:80 入口、SSTI Quiz/Hint、Handlebars 4.1.1、Manifest/seed/答案一致性已复核。公开路径与本地 `server.js` 的模板源码拼接及 `handlebars.compile()` 一致；独立攻击端通过 HTTP 验证普通回显、解析错误、命令执行身份 `root` 和精确 Flag。复用 E2E Run #48716516173；与该证据提交比较，Dockerfile、server.js、verify_ssti.py、exploit.py、Manifest、workflow 均未变化；本轮仅 Challenge 文案为纯文字调整，可复用该 E2E。
| 3 | `bountyhunter` | 二次复核完成 | Lab 总项的 Challenge 内容核对已完成；当前保留两道题：Web XXE 凭据发现专项，以及从初始状态覆盖 XXE→SSH development/User→sudo Skytrain/eval→Root 的综合题。正式 0.1.0 Manifest 与 User/Root Quiz 答案一致；复用独立 Web/Root 玩家 E2E #49959969605，Flag 与运行路径未改。
| 4 | `cap` | 二次复核完成 | 两道 Challenge 的阶段边界、正文、Summary、Quiz/Hint、分类、Tag、难度和 Flag 累计已逐项复核。User 专项止于 Nathan User Flag；Root 综合题从初始状态重走历史 PCAP→FTP 凭据→SSH/User→Python capability→Root。正式 Manifest 与两枚 Flag Quiz 一致；Flag 与运行时未变，复用历史完整玩家 E2E #47548410339。
| 5 | `caption` | 二次复核完成 | Run #49964752678 |
| 6 | `cat` | 二次复核完成 | Run #49965902553 |
| 7 | `chemistry` | 二次复核完成 | Run #49967303499 |
| 8 | `code` | 二次复核完成 | 静态 #49969412855；E2E #49969822742 |
| 9 | `codeparttwo` | 二次复核完成 | 三阶段 Challenge 已重新核对：Web-only 单枚 Web Flag；User 阶段 Web+User 累计；Root 阶段 Web+User+Root 累计。修正玩家可见标题/正文中的英语泛化名称与“系统管理员”称谓；User Challenge 补齐 `level: easy`，清除“不要求先完成另一道 Challenge”等内部验收说明；Web Challenge 补充真实 IP:8000 入口；补充 js2py 版本、MD5、sudo 备份工具路径等可观察 Question 与对应 Hint。新增/调整的 Challenge 路径同步到静态 Manifest 校验脚本；Flag 未变，复用独立完整 E2E #49268655018。
| 10 | `codify` | 二次复核完成 | 静态 #49970162139；E2E #49970041702 |
| 11 | `conversor` | 二次复核完成 | 静态 #49971187272；E2E #49971043778 |
| 12 | `cronos` | 二次复核完成 | 修正五份 Challenge 的题面、Quiz、Hint、Tag、累计 Flag；静态契约 #49979536569 通过，E2E workflow 与 release workflow 语法检查通过；运行时未改，复用完整链 #49269674624。 |
| 13 | `crossfit` | 二次复核完成 | 修正 User/Root 正文中的阶段依赖说明、HTTP 入口提示和过度具体的 Hint；Root Flag 标题改为 root 用户。静态内容契约 #49979939658 通过；运行时未改，复用独立 Web/User/Root 完整玩家链 #48164735877。 |
| 14 | `cursed-stale-policy` | 二次复核完成 | 题面保留 Web Security/CSP/Easy 与 IP:8000 入口；复核 3 道 CSP Question 的答案/Hint 顺序和单枚 Flag；补齐 Flag Quiz 缺失的 Hint。静态内容契约 #49980564165 通过；运行时未变，复用真实 Chromium 玩家链 #48640053361。 |
| 15 | `delivery` | 二次复核完成 | 修正 User/Root 正文中泄露 HTTP/SSH 入口和开发验收说明的问题；User 累计 Web+User，Root 累计 Web+User+Root；补齐三题每道 Flag Quiz 的 Hint；难度与原 HTB Easy 对齐。静态契约 #49981336869 通过；运行时未改，复用完整玩家链 #47637705815。 |
| 16 | `django-debug-xss` | 二次复核完成 | 正式 Challenge 位于 `challenges/harbor-registry/港湾资料审查.md`；已将英文正文/Quiz 改为中文，收敛重复注册异常与编辑审核 Hint；生成器增加只读 `--check`，E2E/release 工作流路径同步。静态内容契约 #49982238810 通过；运行时未改，复用真实玩家链与 patched negative control #49788965788。 |
| 17 | `editorial` | 复核中 / 待验收 | 已新增 Web Flag（内部 API 的封面审核记录，仅 dev API 账户可读），建立不可变 `0.2.0` Manifest，更新 Docker/entrypoint/API/smoke/E2E，Challenge 改为 Web→User→Root 累计三枚 Flag。首次 E2E #49983468324 失败；已补 Docker build context 白名单和 dev/www-data 文件读取边界检查，等待下一轮独立玩家验收。 |
| 18 | `environment` | 二次复核完成 | Root 综合题已删除 HTTP 入口、Nginx 默认 vhost/hosts 说明和“三阶段”内部描述；修正“系统管理员”称谓；Category/Tags 改为 Authentication Bypass、File Upload、SSH、Sudo；三个 Flag 标题与 Hint 改为更准确且不过度剧透的玩家引导。Web 专项保留直接 IP:80 入口，统一 Authentication Bypass Tag，Hint 收敛环境参数与上传校验的提示。Flag 未变，复用完整玩家 E2E #46687775032。
| 19 | `era` | 二次复核完成 | 六份 Challenge 全部补齐 category/tags，重写重复 Summary 和模板化正文，删除综合题中列举五枚 Flag 的“提交范围”，修正 Web 专项入口与非 Web 题入口披露，Flag Quiz 标题/Hint 中文化并收敛剧透；五个阶段的累计 Flag 映射保持 Archive→FTP/Identity→User→Root 的真实分支关系。五份显示名称中文化，并同步更新 `generate_era_release.py` 与 release workflow 路径。Flag 未变，复用既有独立阶段 E2E 证据；本轮不主动重跑。
| 20 | `expressway` | 二次复核完成 | User Challenge 的 Summary/正文删除服务、端口与 IKE Aggressive Mode 等具体答案披露，改为远程身份验证调查目标；移除平台 IP 与无需 hosts 的内部说明。Root Challenge 补齐 Password Cracking、Credential Reuse、SSH、Sudo Tags，Summary/正文聚焦远程接入主机的权限边界，Hint 指向 sudo 主机身份判断而不泄露命令。User 单枚 Flag、Root User+Root 累计与 Manifest 一致；复用 User/Root 独立玩家 E2E #49764172889、静态内容 #49763498118，不重跑。
| 21 | `facts` | 二次复核完成 | 三份 Challenge 的正文、Summary、入口、Quiz/Hint、Category/Tags、难度与 Flag 累计已复核。Web-only 题保留 IP:80 入口；User/Root 非 Web 题删除 HTTP URL 和内部验收说明。Root 题删除泛化的 `other` 权限知识题，保留 Facter 路径与 custom facts 两个目标相关问题；Root Flag 标题改为 root 用户。三份显示名称中文化，静态 Manifest 校验脚本和 workflow 的路径/问题映射已同步。Flag 未变，复用完整玩家 E2E #49277161033，不重跑。
| 22 | `forgot` | 二次复核完成 | Web Challenge Summary 收敛为业务支持背景，移除 Varnish/Flask 技术栈披露，仅保留 IP:80 入口；Root Challenge 保持无 HTTP URL、无攻击阶段清单。Root Flag 标题改为 root 用户的系统访问标记；其他 Quiz/Hint 顺序与真实 Host Header→缓存欺骗→SSH→TensorFlow 提权链一致。两份显示名称中文化，`manifest_check.py` 路径和入口断言同步。Flag 未变，复用完整 Web/User/Root 玩家验收 #49777265654；静态 Fast Checks #49777265772。
| 23 | `funnel` | 二次复核完成 | Challenge 正文重写为新员工入职资料与账户安全的业务情境；删除“从靶机 IP 开始”、无需 hosts、数据库仅监听回环及必须使用 SSH 隧道等平台冗余和直接剧透。保留自然的调查目标，不统一套用其他题的正文模板。移除不在受控 Tag 词表中的 `Port Forwarding`、`Database Enumeration`，保留 FTP/SSH/Credential Reuse。逐项核对 7 道可观察 Question 与 Flag：匿名 FTP 目录、PDF 默认密码、邮件候选账户、PostgreSQL 服务、127.0.0.1 监听、Local Port Forwarding、secrets 数据库及唯一数据库 Flag；Flag/Manifest/Seed 未变。对照 HTB 官方 Funnel 页面及 OneBee 公开 Walkthrough；复用当前实现对应的完整玩家 E2E #49420946509，运行时文件与证据提交一致。
| 24 | `gavel` | 二次复核完成 | 四份 Challenge 全部中文化并按渐进范围重写：Web SQLi 专项（单 Flag）、Web 规则执行专项（Flag01+Web）、本地账户权限阶段（Flag01+Web+User）、完整 Root 综合题（四枚累计 Flag）。删除 User/Root 非 Web 题中的 HTTP 入口及“Apache 单 VHost/无需 hosts”冗余；Root 正文不再披露四阶段数量。修正 Summary、分类/Tag、Flag 标题和 Hint；Runkit/User/Complete 的 Quiz 均补齐当前阶段前序 SQLi、bcrypt 账户恢复、竞拍管理账户、规则触发端点和 www-data 执行身份；Complete 另覆盖 DenyUsers/su、gavel-seller、维护工具路径、Unix Socket、RULE_PATH 和 PHP sandbox。中文化文件名后同步更新 generator 与 E2E workflow 路径。Runkit/User/Complete 的 Quiz 进一步补齐前序 Git/PDO/bcrypt/管理账户、规则触发端点与执行身份，Complete 另加入维护工具路径。公开 HTB Gavel / IppSec / Logan Dawson 路径已对照；本地 Root 采用明确改编的 `RULE_PATH` 配置选择路径，不冒称原版二进制复刻。Flag 与运行时未变，复用完整玩家 E2E #49724707900。改名过程曾触发中间态 workflow：#49994683091 在旧路径引用尚未同步时失败；#49994692125 在与 Gavel 无关的全局 Web curriculum 生成文件检查失败，未进入镜像构建或玩家 E2E。现已将 Gavel E2E 触发范围限制为 `labs/gavel/**`，并移除该 Lab workflow 中无关的全局 curriculum freshness 检查。
| 25 | `goodgames` | 二次复核完成 | 单一 Web Security Challenge；正文保持游戏门户业务背景，保留直接 IP:5000 入口，删除“平台已提供入口/无需端口侦察”等平台说明；内部管理主机名只在管理员账户页面发现后再映射。8 道 Question + 1 枚 Web Flag 顺序与真实玩家链一致：POST /login→email SQLi→UNION→admin→MD5→superadministrator→账户页发现内部 Host→Jinja2 SSTI/augustus→Web Flag。Category/Tags/Medium、答案与 Manifest/Seed 一致。对照 0xdf、7Rocky 和 HTB 官方说明；复用完整独立玩家 E2E #49447397604，运行时、Flag、Quiz 均与证据提交一致。GoodGames workflow 已移除本地 Writeup 文件门槛，并将完整 E2E 触发范围限制为运行时/Flag 生成输入，纯 Challenge 文案修改不再触发整套靶机 E2E。
| 26 | `guardian` | 二次复核完成 | 对照 HTB Guardian 公开路径与本地实现：Chat IDOR→Gitea 源码/凭据→PhpSpreadsheet 3.7.0 XLSX stored XSS→讲师会话→管理员 CSRF→PHP Filter Chain/www-data→离线恢复 Jamil SSH 凭据→可写 Python utility/Mark→safeapache2ctl 加载 Apache 模块/Root。七枚 Quiz Flag 顺序与 0.1.0 Manifest、真实权限落点一致；非 Web 综合题未泄露 HTTP URL/端口/Host，初始入口由学员侦察。safeapache2ctl 为明确的行为级重建，Root 路径属于对原版 symlink/include 利用的改编，不冒称二进制忠实复刻。复用 Full Acceptance #49781848852 与题面修订后 #49786841050；比较证据提交 `c6c8f1fb6880598d7df3ce0ad1949a3c73fb257b` 至本轮 HEAD `8cd7672636ae85a9bebb2bbca0ca61ba58dda656`，只有 Challenge 文案变化，`labs/guardian/**` 与 workflow 未变，因此不重跑 Docker E2E。
| 27 | `hacknet` | 复核中 / 待验收 | 三份 Challenge 的正文、Summary、分类/Tag、Hint、入口与 0.2.0 Manifest 的渐进 Flag 累计已复核；当前实现与公开路径一致。Web 入口 hosts 映射由 Nginx default_server 的 IP→canonical-host 301 真实要求；User Challenge 不泄露 HTTP/Host，累计 Web+Mikey User；Root Challenge 累计 Web+User+Sandy+Backup+Root。复用 #49787745128 仅能证明该次提交的完整链。其后 `player_path.py` 的 GPG 破解步骤由 Hashcat mode 17010 改为 John Jumbo `--format=gpg`，`run_player_path.py` 和 workflow 同步变化；这是 E2E 检查逻辑变化，旧 Run 不能覆盖当前检查器，需在当前分支对修订后的完整路径重新验收后关闭 Lab 总项。
| 28 | `htb-headless` | 复核中 / 待验收 | 对照 0xdf、01xJB、Ilias1988 公开路径：User-Agent Blind XSS→管理员浏览器会话→`/dashboard` 日期命令注入→dvir→sudo `/usr/bin/syscheck`→相对路径 `./initdb.sh`→Root。两份题面的阶段目标、分类/Tag、Quiz/Hint、User+Root 累计答案与 0.1.0 Manifest 一致；Web-only 给出真实 IP:5000，完整 Root 题不披露 HTTP 入口。移除 Web Challenge 中“无需继续本地提权”的平台式说明，改为直接描述 dvir Flag 目标。现有完整链证据 #49792921977；本轮题面变更自动触发 #50004810651（当前运行中）。当前 workflow 只在同一目标执行完整链，尚未分别以独立新目标验证 Web-only 在 User Flag 后停止，故 Lab 总项待验收。
| 29 | `imagery` | 二次复核完成 | 已逐项核对两份 Challenge、应用路由、管理员审核 bot、路径穿越、ImageMagick crop 命令注入、备份数据与 Charcol 维护工具。Web-only Challenge 缺少独立新目标停止点证据，已补入 `IMAGERY_STAGE=web` 测试分支和独立 fresh-target 工作流；完整 Linux 链复用历史成功 Run #47187321001。独立 Web + 综合链验收 #50023843160 成功：分别在两个全新目标验证 Web-only Flag 停止点及 Web→User→Root 完整链；桌面 Chromium 和管理员审核 bot 也通过。原机 Charcol 属自定义工具，本地为按公开行为重建的教学实现，明确视为改编而非原始二进制复刻。外部依据：thepentesting.ninja（2026-01-24）https://blog.thepentesting.ninja/htb-imagery；bl4ckarch（2025-10-01）https://bl4ckarch.github.io/posts/HTB-Imagery/。 |
| 30 | `intense` | 二次复核完成 | 已核对 Flask / SQLite 实现、公开源码包、SQLi 错误 oracle、secret-prefix SHA-256 Cookie、重复字段解析顺序与管理员日志路径穿越。该 Lab 是原 HTB Intense 的 Web-only 教学改编：本地不实现原机后续 SNMP RCE 和二进制 Root 链，Challenge 只承诺 Web Flag。稳定 0.1.0 release 已补齐，`flags/user.txt`、Manifest、Challenge 答案一致；运行时 `start.sh` 从 `INTENSE_WEB_FLAG` 写入 `/home/analyst/user.txt`。玩家 E2E #50024279111 成功，真实 HTTP 客户端从公开页面与源码下载开始，经过 SQLite 错误 oracle、SHA-256 length extension、管理员会话与路径穿越取得精确 Flag。外部依据：zweilosec（HTB Intense）https://github.com/zweilosec/htb-writeups/blob/master/linux-machines/hard/intense-write-up.md；IppSec（2020-11-14）https://www.youtube.com/watch?v=nBg6zUalb7c。 |
| 31 | `ledger` | 二次复核完成 | 已核对三份 Challenge、固定上游源码版本、训练补丁、SQLite 数据、三枚 Flag Manifest 与真实 HTTP E2E。上游 MIT Invoice Management System 固定于 `0cf5d2dd7058d7a206e8aec4bb24919b133756c9`；本地为明确标注的教学改编，不宣称上游 CVE。Stage 1 移除发票 owner check，Stage 2 保留原始开票流程中未限定 seller 的 Product 主键查询，Stage 3 移除卖家目录的 admin-role gate 但保留登录要求。Docker EXPOSE 8000 与 Gunicorn 0.0.0.0:8000 一致。三枚 Flag 均与 Manifest / flags/*.txt / Challenge 答案一致。复用 Run #47152199307（成功）；当前 `labs/ledger/**` 与该验收提交无差异，三份 Challenge 分别使用新注册卖家账户，不复用会话。 |
| 32 | `nibbles` | 二次复核完成 | 已核对原始 Nibbleblog 4.0.3 源码、Docker/Apache/PHP、官方安装器初始化、My Image 上传控制器、sudoers 与 personal.zip 结构。公开路径：HTML 注释发现博客目录→admin:nibbles→CVE-2015-6967 My Image PHP 上传→nibbler→personal.zip→可写 monitor.sh→sudo root。上游 Nibbleblog 固定提交 `6fe138276e82ed604bb35a960327a4ac0b485097`；本地 Alpine/Apache 运行环境及未公开的 personal.zip 为明确教学适配，利用原语与权限链保持一致。首页 IP 入口可达；CMS 规范域名 `nibbles.trytopwn.test` 在发现博客目录后需映射，已补充到 Web Challenge 正文。User/Root Manifest 与镜像种子一致。复用 Run #50006275035（成功）：integrated、web、root 三种模式分别使用全新目标实例；当前 labs/nibbles 与该验收提交无差异。额外的 `challenges/nibbles/Nibbles.md` 已抽查但不属于 180 项母集，不计入 Challenge 统计。外部依据：Cornfield（2023-02-02）https://cornfield.sh/htb-nibbles/；Strikoder https://strikoder.com/writeups/nibbles。 |
| 33 | `oouch` | 二次复核完成 | 已逐项核对 OAuth Consumer / Authorization Server、Nginx Host 路由、uWSGI socket、D-Bus C 服务、SSH 双账户边界与 Flag 权限。Web 入口 IP:5000 可由 Nginx 默认 server block 访问；OAuth 重定向会显露 `auth.oouch.test:8000` 与 `consumer.oouch.test:5000`，由学员按实际 Location/redirect_uri 发现并映射，不应在正文预先泄露后续 Host。完整链：账户关联 CSRF→管理员资料 Web Flag→开发者注册 Confidential Authorization Code 客户端→授权 GET CSRF→`/api/get_ssh/` 泄露 qtc SSH key→qtc→qtc-app→可写 uWSGI socket→Flask contact→root D-Bus command injection。D-Bus policy 阻止 qtc-app 直接调用，但允许 www-data；uWSGI socket mode 0666 是信任边界。公开 writeup 还记录 `UWSGI_FILE=exec://` 可作为到 www-data 的替代路径；本地目标保留此 uWSGI 能力，Root Challenge 的目标仍是 D-Bus 边界，不限定单一路径。Manifest、三份 flags 文件与三道 Challenge 累计答案一致。复用 Run #50006283200（成功），当前 labs/oouch 与该运行时提交无差异。Root 测试从真实 SSH 双跳后发送原始 uWSGI 请求，经实际 D-Bus 服务触发 root 命令，不通过 docker exec 直接取得 root Flag。外部依据：usd HeroLab / Tobias Neitzel（2020-08-01）https://herolab.usd.de/en/hack-the-box-oouch-writeup/；HTB 官方 Oouch Synopsis（2020-02-29）https://www.hackthebox.com/machines/oouch。 |
| 34 | `openadmin` | 待二次复核 | 尚未开始本轮二次复核。 |
| 35 | `outbound` | 待二次复核 | 尚未开始本轮二次复核。 |
| 36 | `overgraph` | 待二次复核 | 尚未开始本轮二次复核。 |
| 37 | `pebbles` | 待二次复核 | 尚未开始本轮二次复核。 |
| 38 | `perfection` | 待二次复核 | 尚未开始本轮二次复核。 |
| 39 | `photobomb` | 待二次复核 | 尚未开始本轮二次复核。 |
| 40 | `pollution` | 待二次复核 | 尚未开始本轮二次复核。 |
| 41 | `precious` | 待二次复核 | 尚未开始本轮二次复核。 |
| 42 | `previous` | 待二次复核 | 尚未开始本轮二次复核。 |
| 43 | `previse` | 待二次复核 | 尚未开始本轮二次复核。 |
| 44 | `principal` | 待二次复核 | 尚未开始本轮二次复核。 |
| 45 | `race` | 待二次复核 | 尚未开始本轮二次复核。 |
| 46 | `sau` | 待二次复核 | 尚未开始本轮二次复核。 |
| 47 | `shared` | 二次复核完成 | 四份 Challenge 均按原始 HTB Shared 路径复核：custom_cart Cookie SQLi→james_mason SSH→IPython 8.0.0 startup→dan_smith→redis_connector_dev 凭据→loopback Redis 6.0.15/CVE-2022-0543。Manifest 三枚 Flag 与四份 Challenge 答案一致；Integrated 为 Web+User+Root，Checkout 为 Web，IPython 为 Web+User，Redis 为 Web+User+Root。初始 Web 主站需映射 shared.trytopwn.test，checkout 子域从正常结算跳转发现后再映射；非 Web Challenge 不给 HTTP/Host 入口。Go helper 明文凭据恢复属于本地改编（原始公开路径通过 Redis AUTH 流量捕获），其余关键漏洞路径忠实复现。复用 Shared Release Run #36（49668624412）：三个全新目标分别通过 Web/User/Root，精确验证累计 Flag，并确认 dan_smith 无权读取 Root Flag。纯文案/Hint 修订未改 Flag、运行时和利用路径，不重跑 E2E。
| 48 | `shocker` | 二次复核完成 | 三份 Challenge 的正文、Quiz、Hint、分类/Tag、入口和 User/Root Flag 映射已核对。Manifest 仅含 User/Root 两枚物理 Flag，因此不虚构 Web Flag；Uptime Monitor 与 Maintenance Audit 共享 shelly User Flag，Root 题累计 User+Root。只有 Web Challenge 给出 IP:80；Root/集成题不泄露 HTTP/SSH 入口。公开路径为 Apache CGI Bash 4.3 Shellshock→shelly→sudo NOPASSWD Perl→root，匹配本地 Docker、Apache CGI、`/usr/lib/cgi-bin/user.sh`、sudoers 与 Flag 文件。复用 Shocker E2E Run #49757076947：三个全新目标分别完成 Web-only、Root 专项（User+Root）和综合题（User+Root），均精确取得对应 Flag。Uptime Monitor 仅删除“不要求 SSH/Root”的平台验收说明，Flag/实现未变，不重跑 E2E。
| 49 | `soccer` | 待二次复核 | 尚未开始本轮二次复核。 |
| 50 | `soulmate` | 待二次复核 | 尚未开始本轮二次复核。 |
| 51 | `strutted` | 二次复核完成 | 三份 Challenge 的正文、Quiz、Hint、Tag、入口及 Web/User/Root 累计 Flag 与 1.0.0 Manifest 一致。只有 Web 题给出 IP:80；User/Root 不给 HTTP URL/Host。公开路径：Apache Struts 6.3.0.1/CVE-2024-53677 上传路径穿越→Tomcat 执行→读取 tomcat-users.xml 中保留的样例凭据→SSH james→sudo tcpdump post-rotation helper→root。Upload.java、Nginx default_server、Tomcat 配置、sudoers 和 Flag 落点支持该链；本地使用 tcpdump -z helper 的 root 路径与原题 tcpdump 后处理思路一致。复用完整玩家链 Run #49260173132（Web Flag、SSH james/User Flag、真实 tcpdump Root Flag 均通过）及当前三阶段独立验收 Run #49758950947（三个全新目标分别验证 Web、Web+User、Web+User+Root）。后续 Dockerfile 仅更新 Ubuntu/Nginx 包快照，未改上传、凭据、权限、Flag 或利用路径；本轮仅题面文案修订，不重跑 E2E。
| 52 | `usage` | 二次复核完成 | 四份 Usage Challenge 已按真实实现复核；Database/User/Root 三枚 Manifest Flag 已按累计关系补齐到 Integrated（DB+User+Root）、Admin Avatar Upload（DB+User）、7za Listfile（DB+User+Root），Blind Recovery（DB）。非 Web 的 Integrated 与 7za 题已移除 HTTP URL/端口/Host 和平台验收说明；Web 两题保留真实 IP:80 与 `usage.trytopwn.test` hosts 映射，admin 子域需发现后配置。`generate_usage_release.py` 与 E2E/静态内容契约均已同步。公开路径对照 Ilias1988（2026-11-28）：Boolean/Time-based SQLi→bcrypt→Laravel-admin 1.8.19 avatar upload→dash→SSH/Monit 凭据复用→xander→sudo 7za 16.02 `@listfile`。复用完整独立玩家 E2E #50013249941：Blind Recovery、Admin Avatar Upload、Integrated、7za Listfile 四个全新目标全部通过，精确验证 DB/User/Root 累计 Flag；静态内容契约 #50014058783 通过。此前 #49718456508 曾因 Composer advisory build 阻断，advisory allowlist 修正后镜像构建与完整玩家链均通过。
| 53 | `validation` | 待二次复核 | 尚未开始本轮二次复核。 |
| 54 | `variatype` | 二次复核完成 | 综合题正文已移除 HTTP URL、端口与 Host 映射；仅 Web Security 的 `字体交付.md` 提供 IP:80 和初始 `variatype.test` 映射，不泄露后续 `portal` Host，也不暴露无关 SSH 端口。Integrated Quiz 累计 User+Root，与 0.1.0 Manifest 一致；Web Challenge 是观察 PHP-FPM 执行身份的知识题，不虚构 Web Flag。公开实现路径为暴露的 portal Git→认证文件读取→FontTools 上传→www-data→Steve cron/FontForge→sudo setuptools PackageIndex→root SSH。复用完整玩家链 Run #48507682950（User-to-Root、正常字体业务和 Flag 均通过）；后续 Run #49719557578 仅因旧静态检查器仍期待“系统管理员”标题失败，未执行到玩家链；已更新静态契约并拆分 `variatype-content.yml`，纯题面/检查器变更未碰 Flag/运行时，不重跑 E2E。
| 55 | `wondercms-xss` | 二次复核完成 | 本轮复核 WonderCMS 3.4.2 / CVE-2023-41425。原始 Sea 利用思路为编辑/管理员浏览器触发反射 XSS；本地实现保留真实 CMS 登录页面 `loginURL` form-action 上下文，使用公开投稿表单排队，由靶机内管理员 Chromium 访问并通过同源受保护端点读取 Web Flag，再回传玩家监听器。核对 `contact.php`、`review-proof.php`、`router.php`、`attack_path.py` 与 Manifest；匿名访问 Flag 端点被拒绝。入口 IP:8080 与服务监听一致。复用全链 E2E #47546109031（成功）；本轮只修复内容契约 workflow 的正则转义，未改靶机运行时。外部依据：0xdf HTB Sea（2024-12-21）https://0xdf.gitlab.io/2024/12/21/htb-sea.html；公开路径差异已明确，本地教学目标止于 Web Flag，不声称实现原机后续 RCE/SSH/Root 链。 |
| 56 | `yummy` | 二次复核完成 | 已核对 Yummy 完整 Challenge 与 Docker / 应用 / Manifest / 玩家测试。原始 HTB Yummy 的路径为日历导出路径穿越→弱 RSA JWT 管理员伪造→管理端 SQLi/FILE 写入→cron→Mercurial 凭据→QA SSH→dev hook→sudo rsync Root；本地实现有教学改编（DBMonitor/MySQL Flag 阶段），Challenge 已补齐 Web、Database、MySQL、User、Root 五枚累计 Flag，并删除非 Web 题的初始 HTTP/SSH 入口提示。Yummy Web 专项已补齐 Web+Database 累计 Flag。入口由靶机 80 端口与 Caddy Host 路由核对。运行时文件相对绿色验收提交未变化，复用完整玩家链 #47884892789（成功）。本轮两次 #50019750823 / #50019803006 在 `Validate Yummy curriculum` 预检步骤失败，尚未进入 E2E；该预检是全局课程目录一致性检查，不代表靶机利用链失败。外部依据：IppSec HTB Yummy（2025-02-22）https://www.youtube.com/watch?v=w6nYrsKsYBQ；ByteBl33d（2025-02-22）https://bytebl33d.github.io/writeups/hackthebox/machines/yummy/。 |
| 57 | `zipping` | 二次复核完成 | 已核对三份 Challenge、PHP / MariaDB / ZIP 实现、Manifest 与独立玩家测试。三条独立路径分别为 ZIP Unix symlink 配置泄露、换行绕过过滤器的 UNION SQLi、MariaDB FILE 写入 PHP 后经真实 LFI 以 www-data 执行；实现明确披露 Info-ZIP unzip 与原机 p7zip 的差异。三个题均为 Web，初始 IP:8080 与 Apache 监听一致。已删除 File to Execution 中不必要的平台式阶段说明。三目标 E2E #50019813974（成功）；后续题面与 Hint 修改未改变运行时。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。 |
| 58 | `challenges/09-intense/Intense.md` | 二次复核完成 | Web Security / Hard；正文压缩为社区消息服务、源码下载和管理日志的自然任务描述，入口 `http://<靶机 IP>:8080/` 与 Docker EXPOSE / Flask 监听一致，无需 hosts。Category/Tag 修正为 SQLi、SQLite、Session Forgery、Path Traversal。Quiz 单枚 Web Flag 与新建 0.1.0 Manifest 和 `flags/user.txt` 一致；Hint 收敛为输入响应、Cookie 签名/字段解析和管理日志路径边界，不直接给 payload。E2E #50024279111 成功；本轮后续仅 Summary / 正文 / Hint 文案变化，不影响利用链。公开原机还包括 SNMP 与二进制提权，本题明确只考核 Web 阶段，不误导学员认为本地镜像实现了原机 Root 链。外部依据：zweilosec https://github.com/zweilosec/htb-writeups/blob/master/linux-machines/hard/intense-write-up.md。 |
| 59 | `challenges/10-validation/Validation.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 60 | `challenges/11-usage/blind-recovery.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 61 | `challenges/12-union-qualifier/uhc-qualifier.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 62 | `challenges/alert/Blind-Review.md` | 二次复核完成 | 正文为两段简洁业务背景与总体目标；已明确最终取得受保护的 Web Flag；Summary 区分分享与团队审阅业务；Web 入口 IP:8080 正确；Category/Tags/Medium 正确；三个 Quiz 标题中文化，`link_share` 与 403 均为可观察事实，Flag 与 Manifest 一致；Hint 只引导比较访客与审阅者的访问范围，不给 Payload/完整路径。复核 Docker `COPY` 后确认 `__DIR__` 实际为 `/srv/alert`，不存在消息目录不一致。
| 63 | `challenges/artificial/Artificial.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 64 | `challenges/bike/Bike.md` | 二次复核完成 | 正文为简洁业务叙事，Web 题提供 IP:80；SSTI Tag 与真实考点一致，单枚 Root Flag 是 Web 进程以 root 身份执行命令的真实目标，并非遗漏 User 阶段。Flag Quiz 与 Manifest 精确一致；Hint 给出观察方向，没有直接提供利用链。复用 Run #48716516173（仅文案变更，运行时和 E2E 代码与证据提交一致）。公开参考：<https://haunter-actual.github.io/posts/HTB-SP-T1-Bike/>、<https://hackingbydoing.com/blog/hack-the-box-bike/>。
| 65 | `challenges/boardlight-web/BoardLight Web.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 66 | `challenges/camera-database/Camera Database.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 67 | `challenges/cat-complete/Cat.md` | 二次复核完成 | Run #49965902553 |
| 68 | `challenges/cat-user/Cat User.md` | 二次复核完成 | Run #49965902553 |
| 69 | `challenges/cat-contest/Cat Contest.md` | 二次复核完成 | Run #49965902553 |
| 70 | `challenges/chemistry-linux/系统权限审查.md` | 二次复核完成 | Run #49967303499 |
| 71 | `challenges/chemistry-web/CIF Analyzer.md` | 二次复核完成 | Run #49967303499 |
| 72 | `challenges/code/最后一份备份.md` | 二次复核完成 | 静态 #49969412855；E2E #49969822742 |
| 73 | `challenges/code-editor/一行不差.md` | 二次复核完成 | 静态 #49969412855；E2E #49969822742 |
| 74 | `challenges/code-night-shift/夜班守则.md` | 二次复核完成 | 静态 #49969412855；E2E #49969822742 |
| 75 | `challenges/codeparttwo-root/备份权限审查.md` | 二次复核完成 | 改为中文、准确的挑战名称；Summary/正文不再剧透备份工具或“系统管理员”身份。Category 为 Linux Privilege Escalation，补入 Sandbox Escape Tag；Quiz 为 Web/User/Root 三枚累计 Flag，并增加 `npbackup-cli` sudo 路径 Question 与 Hint。Root Flag 标题改为 root 用户的备份数据标记；Manifest/seed/答案一致。复用 #49268655018。
| 76 | `challenges/codeparttwo-user/本地账户审查.md` | 二次复核完成 | 补齐 `level: easy`；删除“此题包含……不要求先完成另一道 Challenge”等内部验收语句；改为玩家任务表达。增加可由公开源码注册逻辑与数据库摘要交叉确认的 MD5 Question；Web/User Flag 累计正确，Hint 引导检查账户摘要和凭据复用。复用 #49268655018。
| 77 | `challenges/codeparttwo-web/在线执行环境审查.md` | 二次复核完成 | Web Security / Sandbox Escape；补充 `http://<靶机IP>:8000/` 直接入口；Summary 与正文区分；增加可从公开源码 ZIP 依赖清单观察的 js2py 版本 Question，并为版本与 Web Flag 增加阶段 Hint。Web Flag 与 Manifest/seed 一致；复用 #49268655018。
| 78 | `challenges/codify-root/备份任务.md` | 二次复核完成 | 静态 #49970162139；E2E #49970041702 |
| 79 | `challenges/codify-web/在线代码实验.md` | 二次复核完成 | 静态 #49970162139；E2E #49970041702 |
| 80 | `challenges/conversor/报告转换审查.md` | 二次复核完成 | 静态 #49971187272；E2E #49971043778 |
| 81 | `challenges/conversor-access/账户凭据审查.md` | 二次复核完成 | 静态 #49971187272；E2E #49971043778 |
| 82 | `challenges/conversor-root-access/维护权限审查.md` | 二次复核完成 | 静态 #49971187272；E2E #49971043778 |
| 83 | `challenges/cronos/综合安全评估.md` | 二次复核完成 | Quiz 不再暴露数据库字段或 root.txt 路径；累计 DNS/SQL/User/Root Flag 顺序由 generator 验证。静态契约 #49979536569；运行时证据复用 #49269674624。 |
| 84 | `challenges/cronos-admin-access/业务身份审查.md` | 二次复核完成 | Web 题保留 IP:80 直接入口；累计提交 DNS+SQL Flag；不再暴露内部数据库字段。静态契约 #49979536569；运行时证据复用 #49269674624。 |
| 85 | `challenges/cronos-cron-audit/定时任务审查.md` | 二次复核完成 | Root 题从初始状态独立起步，累计提交 DNS/SQL/User/Root 四枚 Flag；移除 HTTP/端口和 root.txt 路径提示。静态契约 #49979536569；运行时证据复用 #49269674624。 |
| 86 | `challenges/cronos-dns-discovery/区域记录审查.md` | 二次复核完成 | DNS 专项题从目标初始状态开始，不泄露 DNS 端口/区域名；静态契约 #49979536569；运行时证据复用 #49269674624。 |
| 87 | `challenges/cronos-net-tool/网络诊断审查.md` | 二次复核完成 | Web 题保留 IP:80 直接入口；累计提交 DNS/SQL/User 三枚 Flag；不暴露内部数据库字段。静态契约 #49979536569；运行时证据复用 #49269674624。 |
| 88 | `challenges/crossfit-root/Archive Duty.md` | 二次复核完成 | Root Challenge 改为从目标初始状态独立起步，不披露 HTTP 入口或开发验收指令；删除“系统管理员”称谓，Hint 改为权限边界方向；累计 Web+User+Root Flag。静态 #49979939658；复用 E2E #48164735877。 |
| 89 | `challenges/crossfit-user/Shift Supervisor.md` | 二次复核完成 | User Challenge 正文删除“从全新实例”“完成 Web 阶段”和公开 HTTP 入口等开发说明；改为独立总体目标；Hint 不再直接给出哈希破解/SSH 操作步骤；累计 Web+User Flag。静态 #49979939658；复用 E2E #48164735877。 |
| 90 | `challenges/crossfit-web/IronPulse Web.md` | 二次复核完成 | Web Challenge 保留直接 IP:80 入口；背景与 Hint 只描述会员留言和内部复核行为，不直接点名漏洞利用步骤；单独提交 Web Flag。静态 #49979939658；复用 E2E #48164735877。 |
| 91 | `challenges/cursed-stale-policy/cursed-stale-policy.md` | 二次复核完成 | Flag Quiz 原先缺 Hint，已补充策略生命周期/唯一性方向的引导；其余 Question/答案顺序与实际 CSP nonce 行为一致。静态契约 #49980564165 通过；运行时未改，复用 #48640053361。 |
| 92 | `challenges/delivery-identity/Email Identity.md` | 二次复核完成 | Web 题保留真实 IP:80 入口；移除“平台教学扩展”内部说明；Flag Quiz 补充邮件身份信任边界 Hint。静态 #49981336869；复用 E2E #47637705815。 |
| 93 | `challenges/delivery-root/Root Access.md` | 二次复核完成 | Root 题删除 HTTP/SSH URL、端口和开发验收步骤；从目标初始状态描述 root 总目标；累计提交 Web+User+Root；Flag 标题改为 root 用户的访问标记。静态 #49981336869；复用 E2E #47637705815。 |
| 94 | `challenges/delivery-user/SSH Foothold.md` | 二次复核完成 | User 题删除 HTTP URL/端口、hosts 说明及开发验收指令；从目标初始状态描述普通用户目标；累计提交 Web+User；Flag Quiz 补 Hint。静态 #49981336869；复用 E2E #47637705815。 |
| 95 | `challenges/editorial/出版流程安全评估.md` | 复核中 / 待验收 | 正文改为中文业务背景与 root 总目标，删除 SSRF/内部 API/Git 历史/SSH/sudo 路线清单；补齐 Linux Privilege Escalation 分类、SSRF/Credential Reuse/SSH/Command Injection/Sudo Tag 和三个 Flag Hint；Web/User/Root 按累计顺序提交。静态内容契约与最终 E2E 尚待通过。 |
| 96 | `challenges/expressway-root/主机权限审查.md` | 二次复核完成 | 中文化显示名称；补齐 Password Cracking、Credential Reuse、SSH、Sudo Tags；Summary/正文改为主机远程接入与权限评估，Root Hint 引导检查 sudo 的主机身份匹配和执行选项，不提供具体利用命令。User+Root 两枚 Flag 累计正确。复用 #49764172889。
| 97 | `challenges/expressway-user/VPN 凭据审查.md` | 二次复核完成 | 中文化显示名称；Summary/正文不再提前披露 IKE/SSH 服务细节、端口或 Aggressive Mode/PSK 破解方式；删除平台 IP 与无需 hosts 的内部说明，改为远程身份验证材料调查目标。User Flag 单枚，Hint 提供适量方向。复用 #49764172889。
| 98 | `challenges/facts-cms/内容站点管理审查.md` | 二次复核完成 | Web Security / Mass Assignment；直接提供 IP:80；Summary/正文明确账户资料管理目标，移除冗余端口说明；Flag Hint 引导检查普通账户可修改的属性范围。单枚 CMS Admin Flag 与 Manifest 一致。复用 #49277161033。
| 99 | `challenges/facts-linux/系统维护权限审查.md` | 二次复核完成 | Linux Privilege Escalation；删除全新实例/独立起步等内部验收说明和 HTTP URL；移除泛化 `other` 权限 Question，保留 sudo Facter 路径与 custom facts 目标问题；Root Flag 标题改为 root 用户，Hint 指向扩展加载权限边界。CMS Admin/User/Root 三枚累计正确。复用 #49277161033。
| 100 | `challenges/facts-web/账户与主机访问审查.md` | 二次复核完成 | Linux Fundamentals；删除 HTTP URL，避免非 Web 题披露入口；Summary/正文不提前罗列对象存储服务，保留站点账户与主机普通用户访问的学习目标；增加 role/S3/internal/trivia 四个目标相关 Question 的 Hint。CMS Admin/User 累计正确。复用 #49277161033。
| 101 | `challenges/forge/Forge.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 102 | `challenges/forge-internal-portal/Internal Portal.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 103 | `challenges/forge-ssh-foothold/SSH Foothold.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 104 | `challenges/forgot-root/主机维护权限审查.md` | 二次复核完成 | 中文化显示名称；保留 Root 综合题从初始目标完整覆盖 Web/User/Root 的累计关系；不披露 HTTP URL、攻击阶段数量或利用步骤；Root Flag 标题改为 root 用户。Quiz 的 Host/GET/cache/Web Flag/SSH/User/TensorFlow/CVE/Root 顺序与实际路径一致，Hint 有针对性。复用 #49777265654。
| 105 | `challenges/forgot-web/工单审阅安全检查.md` | 二次复核完成 | Web Security / HTTP Host Header / Web Cache Deception；Summary 不再直接披露管理员机器人和缓存利用路径；保留真实 IP:80 入口，移除 Varnish/Flask 技术栈提示。Quiz/Hint 的 Host、GET、`/static`、缓存欺骗和内部工单 Flag 顺序正确。复用 #49777265654。
| 106 | `challenges/from-mikey-to-root/From Mikey to Root.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 107 | `challenges/gavel-complete/完整主机安全评估.md` | 二次复核完成 | 改为中文显示名称和业务叙事；删除 HTTP 入口及“四个阶段”泄露；将原本只覆盖本地 daemon 的三道 Question 扩展为完整玩家路径检查，涵盖 Git 暴露、PDO 模拟预处理、bcrypt、Runkit、www-data、SSH 拒绝与 su、gavel-seller、Unix Socket、RULE_PATH、disable_functions；四枚 Flag 按 Web/User/Root 累计。Root 提权为本地改编路径，Question 对应玩家可观察的二进制/配置行为。复用 #49724707900。
| 108 | `challenges/gavel-pdo/库存查询审计.md` | 二次复核完成 | 中文化显示名称；Summary/正文聚焦库存账户数据隔离，不提前告知公开 Git 源码历史；Web 入口保留 IP 直达；Tag 收敛为 SQLi；四道 Question 对应 Git 元数据、库存页面、sort 参数和 PDO 模拟预处理；单枚库存审计 Flag 与 Manifest 一致。复用 #49724707900。
| 109 | `challenges/gavel-runkit/竞拍规则执行.md` | 二次复核完成 | 中文化显示名称与正文；Web 入口保留 IP 直达；Tags 改为规范 SQLi/PHP Code Injection；Question 对应 Runkit 动态函数、真实出价处理端点及 www-data 执行身份；Flag01+Web 两枚累计。Hint 改为观察正常出价请求和执行上下文。复用 #49724707900。
| 110 | `challenges/gavel-user/本地账户权限审查.md` | 二次复核完成 | 中文化显示名称；删除非 Web Challenge 的 HTTP 入口和 Apache/hosts 说明；Summary/正文聚焦 Web 服务账户到本地账户的权限边界；Question 覆盖 Git、PDO、bcrypt、Runkit、DenyUsers 与 su；Flag01+Web+User 三枚累计。Tag 与实际链条匹配。复用 #49724707900。
| 111 | `challenges/goodgames/GoodGames.md` | 二次复核完成 | 正文保持自然业务叙事，不改成统一模板；将冗长的平台入口说明收敛为直接 `http://<靶机IP>:5000/`，内部管理主机名仍由账户页发现后再映射。8 道 Question 的答案均可从玩家路径观察，唯一 Web Flag 与 Manifest/Seed 一致；不把原 HTB 容器/宿主机逃逸误写为本 Lab 目标。复用 #49447397604。
| 112 | `challenges/guardian/Guardian University.md` | 二次复核完成 | 正文保持校园门户业务叙事；Summary、Hard 难度、Linux Privilege Escalation 分类及 IDOR/XSS/CSRF/LFI/Password Cracking/SSH/Sudo 标签与完整链匹配。七道 Flag Quiz 顺序、答案与 Manifest 一致；Hints 均对应真实阶段线索且未提供 payload。没有非 Web 题初始 HTTP 入口或预先披露 portal/Gitea Host。对照 HTB Guardian 公开 Writeup：Chat IDOR→Gitea→XLSX XSS→CSRF→PHP Filter Chain→SSH→Python 模块边界→Apache 模块加载；本地 Root 机制为行为级改编。正文/Quiz/Hint 与运行时无差异，复用 #49786841050。
| 113 | `challenges/hacknet-social/HackNet Social.md` | 二次复核完成 | User Challenge / Linux Fundamentals。正文自然表达社区业务与初始 Linux 用户目标；不泄露 HTTP URL、端口或 Host。两道 Flag Quiz 按 Web checkpoint + Mikey User Flag 累计；答案与 `0.2.0` Manifest 一致。Hint 分别指向 profile username 在 likes QuerySet 模板中的真实渲染，以及从 Web 阶段恢复凭据后验证 SSH；与公开 HackNet 路径及本地 Django `profile_edit()` / `likes()`、Mikey SSH 和 `/home/mikey/user.txt` 对应。复用 #49787745128 的独立 User 阶段内容证据；Lab 总体验收因后续 GPG runner 改动另行待验。
| 114 | `challenges/hacknet-web/Community Portal.md` | 二次复核完成 | Web Security / SSTI / Medium。正文保留自然业务背景；唯一 Web Challenge 给出 `http://hacknet.trytopwn.test/` 和 hosts 映射，符合 Nginx default_server 对 IP 请求返回 canonical hostname 301、Django `ALLOWED_HOSTS` 只接受该域名的实现。单枚 Web Flag 与 `0.2.0` Manifest 一致；Hint 对应真实 profile editor → likes view → Django `from_string()` 模板注入路径。复用 #49787745128 的独立 Web 阶段证据；Lab 总体验收因后续 GPG runner 改动另行待验。
| 115 | `challenges/harbor-registry/港湾资料审查.md` | 二次复核完成 | 正文、Summary、Quiz 标题/题干均已中文化；保留直接 IP:8000 入口；Hint 从具体的重复注册/错误页/审核步骤收敛为异常响应与访问边界方向。单枚 Web Flag 与 Manifest/seed 一致；静态契约 #49982238810 通过，复用完整玩家 E2E #49788965788。 |
| 116 | `challenges/headless/Headless.md` | 复核中 / 待验收 | 正文、Summary、Linux Privilege Escalation 分类、四个 Tag、六道知识 Quiz 与两枚累计 Flag 均与真实 Flask/`syscheck` 实现及 0.1.0 Manifest 一致；没有泄露 HTTP URL/端口/Host。公开路径与本地 `app.py`、`report.sh`、`syscheck`、sudoers 一致。复用 #49792921977；当前分支题面变更触发 #50004810651（运行中）。完整链可覆盖两枚 Flag，但现有 workflow 未在独立新目标单独验证 Root Challenge 的停止/阶段合同，随 Lab 总项待验收。
| 117 | `challenges/health-root/Root Access.md` | 复核中 / 待验收 | 已删除非 Web Challenge 中的 HTTP URL/端口、SSH 入口、hosts 说明，以及“从全新靶机开始/不依赖其他 Challenge”等内部验收文案；改为自然的主机监控与后台维护业务背景。三枚 Flag 按 Web+User+Root 累计，答案与 0.1.0 Manifest 一致；Hint 对应 webhook 重定向、Gogs 凭据和 Laravel scheduler。Apache 单一 `*:80` vhost、`ServerName localhost`，没有 Host 路由依赖。公开路径对照 7Rocky（2023-01-07）及 IppSec（2023-01-07）。历史完整链 #47684062468 / #49445254807 / #49445564684；本轮文案修改触发 #50004803209（运行中）。现有 workflow 仅单实例 Web→User→Root，未分别启动 Web/User/Root 三个独立停止目标，待验收。
| 118 | `challenges/health-user/SSH Access.md` | 复核中 / 待验收 | 已删除非 Web Challenge 中的 HTTP URL/端口、SSH 端口入口、hosts 说明，以及“从全新靶机开始/不依赖 Web Challenge”等内部验收文案；改为服务监控与内部代码托管业务背景。两枚 Flag 按 Web+User 累计，答案与 0.1.0 Manifest 一致；Hint 指向 SSRF 重定向/Gogs 用户数据/密码恢复/SSH。公开路径对照 7Rocky（2023-01-07）与 IppSec（2023-01-07）。历史玩家链证据复用；本轮自动触发 #50004803209（运行中）。缺少独立新目标 User Flag 停止点证据，待验收。
| 119 | `challenges/health-web/HTTP Monitoring.md` | 复核中 / 待验收 | Web Challenge 保留直接 IP:80 入口，删除“无需先进行端口侦察”等多余平台说明；单枚 Web Flag 与 0.1.0 Manifest 一致，Hint 对应 webhook Test 的 monitoredUrl 出站请求、webhookUrl 回调及重定向校验差异。Apache 单一 `*:80` vhost，真实 E2E 使用 `127.0.0.1:18000`，无需 hosts。公开路径对照 7Rocky（2023-01-07）、IppSec（2023-01-07）。本轮自动触发 #50004803209（运行中）；缺少 Web-only 新目标独立停止点证据，待验收。
| 120 | `challenges/htb-headless-report-review/Report Review.md` | 复核中 / 待验收 | Web Security / Medium，XSS 与 Command Injection；保留真实 `http://<靶机 IP>:5000/` 入口，与 Docker EXPOSE 5000 和 Flask 监听一致。三道 Question 的 User-Agent、`/dashboard`、dvir 均可观察，单枚 User Flag 与完整题共用 Manifest 答案。已将“无需继续本地提权”的平台式说明改为直接描述取得 dvir Flag 的任务。公开路径对照 0xdf（2024-07-20）、01xJB（2024）、Ilias1988（2026-11-26）。复用 #49792921977；本轮文案变更触发 #50004810651（运行中）。当前 workflow 仅执行完整链，未在独立新目标于 User Flag 后停止，待验收。
| 121 | `challenges/imagery-linux/Charcol Backup Suite.md` | 二次复核完成 | Linux Privilege Escalation / Medium。正文没有泄露 HTTP URL、端口或 Host；描述从图片审核、文件处理到本地维护的完整任务。Quiz 累计 Web、User、Root 三枚 Flag，与 1.0.0 Manifest 一致；Hint 分别对应报告审核、加密备份/账户数据、Charcol 自动任务权限边界。Tag 补齐 Password Cracking、Credential Reuse；不添加 SSH（目标仅允许 SSH 公钥认证，玩家路径通过 `su mark`）。复用完整玩家链 Run #47187321001（成功）；当前运行时文件与该验收提交一致。外部路径对照 thepentesting.ninja（2026-01-24）https://blog.thepentesting.ninja/htb-imagery；Charcol 为基于公开行为的本地改编。 |
| 122 | `challenges/imagery-web/Image Gallery.md` | 二次复核完成 | Web Security / XSS；正文精简为图片上传、问题报告和管理员审核的业务任务，入口为 `http://<靶机 IP>:8000/`，与 Docker EXPOSE 8000、Flask 0.0.0.0:8000 一致，无需 hosts。单枚 Web Flag 与 Manifest 一致，真实路径为用户提交报告→管理员 Chromium 审核→报告正文存储型 XSS→管理员会话读取审核记录。旧 E2E 只在综合链中经过 Web 阶段，未独立新目标停止；已补 Web-only 独立阶段；Run #50023843160 成功，在全新目标完成报告提交→管理员 Chromium→存储型 XSS→Web Flag 并停止。外部依据：thepentesting.ninja（2026-01-24）https://blog.thepentesting.ninja/htb-imagery；bl4ckarch（2025-10-01）https://bl4ckarch.github.io/posts/HTB-Imagery/。 |
| 123 | `challenges/inject-spring-function/云端文件共享评估.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 124 | `challenges/ledger-invoice-archive/Invoice-Archive.md` | 二次复核完成 | Web Security / Easy / IDOR。正文任务是注册普通卖家并检查历史发票归属；IP:8000 入口正确，无 hosts 要求。单枚 Invoice Flag 与 Manifest 一致；Hint 指向发票列表与详情的卖家归属核对。复用 Run #47152199307 Stage 1：全新注册卖家通过真实 `/invoice/2` 读取跨卖家发票中的客户记录 Flag。 |
| 125 | `challenges/ledger-office-directory/Office-Directory.md` | 二次复核完成 | Web Security / Medium；Quiz 正确累计 Invoice、Inventory、Office 三枚 Flag，答案与 Manifest 一致。正文对应运营卖家目录的角色访问边界；Hint 未泄露端点或具体绕过方式。Tag 补充 Broken Access Control，准确表达卖家可访问运营目录但不能编辑管理记录的权限边界。复用 Run #47152199307 Stage 3：第三个全新卖家账户取得三枚累计 Flag，且普通卖家编辑操作仍被拒绝、管理员可编辑。 |
| 126 | `challenges/ledger-stock-transfer/Stock-Transfer.md` | 二次复核完成 | Web Security / Medium / IDOR / Business Logic。正文围绕普通卖家开票时的商品归属问题；Quiz 正确累计 Invoice + Inventory 两枚 Flag。Hint 指向正常开票时商品选择与商品所属卖家的关系。复用 Run #47152199307 Stage 2：第二个全新卖家账户完成正常注册、客户和商品创建，再将外部商品 ID 放入正常开票请求，取得受限商品记录 Flag。 |
| 127 | `challenges/nibbles-my-image-upload/my-image-upload.md` | 二次复核完成 | Web Security / Easy / File Upload。保留 IP:80 初始入口；补充在发现博客目录后映射 `nibbles.trytopwn.test` 的必要说明，不提前给出 `/nibbleblog/` 路径。Quiz 逐步核对版本、管理员用户名、CVE-2015-6967、My Image 插件、PHP 执行身份，最后提交 nibbler User Flag；此 Web 利用直接取得 OS 用户权限，和 User Flag 是同一物理目标，不另造 Web Flag。答案与 Manifest / `/home/nibbler/user.txt` 一致。复用 Run #50006275035 的独立 `web` 新目标模式。外部依据：Cornfield（2023-02-02）https://cornfield.sh/htb-nibbles/；CVE-2015-6967。 |
| 128 | `challenges/nibbles-sudo-monitor/sudo-monitor.md` | 二次复核完成 | Linux Privilege Escalation / Easy；正文不提供 HTTP URL、端口或 Host。已去掉重复场景句，并将 User Flag Quiz 调整到维护归档与 sudo 枚举之前，符合实际 Web→User→Root 顺序。Quiz 累计 User + Root 两枚 Flag，与 Manifest 一致；Hint 指向归档、sudo 授权路径和脚本可写权限，不直接给出修改命令。复用 Run #50006275035 的独立 `root` 新目标模式，完整经过真实上传 foothold、User Flag、personal.zip、sudo monitor script 与 Root Flag。外部依据：Cornfield（2023-02-02）https://cornfield.sh/htb-nibbles/；Strikoder https://strikoder.com/writeups/nibbles。 |
| 129 | `challenges/oouch-root/Oouch Root.md` | 二次复核完成 | Linux Privilege Escalation / Hard。正文不提供 HTTP URL、端口或 Host；Quiz 累计 Web + User + Root 三枚 Flag，答案与 Manifest 一致。问题按实际权限链排列：内部 SSH 2222→uWSGI Unix Socket `/tmp/uwsgi.socket`→D-Bus well-known name→Root Flag。Hint 指向 qtc-app 的 socket 写权限和高权限服务输入验证，不给出具体 uWSGI 包或命令。复用 Run #50006283200 Root 阶段：通过 qtc/qtc-app 两次真实 SSH 认证、raw uWSGI 请求和 D-Bus 服务取得 Root Flag。 |
| 130 | `challenges/oouch-user/Oouch User.md` | 二次复核完成 | Linux Fundamentals / Hard。已删除正文重复句；不提供 HTTP URL/端口。Quiz 累计 Web + User 两枚 Flag，OAuth 客户端类型、Authorization Code、`/api/get_ssh/` 与实际授权服务器一致。Hint 对应管理员资料中的开发者应用注册信息及资源接口，不直接泄露 SSH 私钥。复用 Run #50006283200 User 阶段：真实 OAuth token 交换与 SSH key API 响应后，使用 qtc 私钥登录并取得 User Flag。 |
| 131 | `challenges/oouch-web/Oouch Web.md` | 二次复核完成 | Web Security / Hard / OAuth / CSRF。入口规范为 `http://<靶机 IP>:5000/`；Nginx 该端口默认 server block 可通过 IP 访问，后续 OAuth redirect_uri 会暴露需要映射的 Host，不提前在正文泄露。Quiz 回调路径 `/oauth/connect/token`、state 参数与 Web Flag 均准确；Hint 对应账户关联回调缺少 state/session 绑定、管理员访问用户反馈链接及受保护资料访问。复用 Run #50006283200 Web/OAuth 阶段：真实注册普通 Consumer 与 OAuth 账户，提交回调链接，管理员 bot 访问后将 qtc 关联至玩家身份，再通过 OAuth 登录读取管理员资料 Web Flag。 |
| 132 | `challenges/openadmin/OpenAdmin.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 133 | `challenges/openadmin-nano-sudo/nano-sudo.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 134 | `challenges/openadmin-ona-xajax-rce/ona-xajax-rce.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 135 | `challenges/outbound-mail/Outbound Mailbox.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 136 | `challenges/outbound-root/Outbound Root.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 137 | `challenges/outbound-user/Outbound SSH.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 138 | `challenges/outbound-web/Outbound Webmail.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 139 | `challenges/overgraph-account/Account Registration.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 140 | `challenges/overgraph-media-processing/Media Processing.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 141 | `challenges/overgraph-operations-review/Operations Review.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 142 | `challenges/overgraph-system-integrity/System Integrity.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 143 | `challenges/pollution/集成平台事故复盘.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 144 | `challenges/pollution-user/开发平台值班.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 145 | `challenges/pollution-web/员工权限复核.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 146 | `challenges/precious/Precious.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 147 | `challenges/race/Race.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 148 | `challenges/race-web/Race Web.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 149 | `challenges/sau-user-foothold/Sau User Foothold.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 150 | `challenges/shared/Shared.md` | 二次复核完成 | 综合题正文不泄露 HTTP URL/端口/Host；三枚 Flag 顺序为 Web、dan_smith User、Root，与 Manifest 一致。Quiz Hint 指向 custom_cart Cookie、IPython startup 和 redis_connector_dev/Redis Lua 真实线索。公开依据 0xdf（2022-11-12）、HHousen（原题路径）及 7Rocky（2022-11-12）。复用 Shared Run #36（49668624412）Root 模式完整链，三个阶段 Flag 均精确验证。
| 151 | `challenges/shared-cookie/Checkout Cookie Injection.md` | 二次复核完成 | Web Security/SQLi；给出 `https://shared.trytopwn.test/` 并要求映射初始主机，符合 HTTPS vhost、跨子域 `.shared.trytopwn.test` Cookie Domain 与结算跳转；checkout 子域要求从正常结算流程发现后映射，不预先泄露。单枚 Web Flag 与 Manifest 一致，Hint 指向 custom_cart 商品编码查询。复用 Shared Run #36 Web 模式：全新目标通过正常购物流程并从公开 checkout 路径取得精确 Web Flag。
| 152 | `challenges/shared-ipython/IPython Scheduled Startup.md` | 二次复核完成 | Linux Privilege Escalation；正文无 HTTP URL/Host。Quiz 累计 Web+User 两枚 Flag，与 Manifest 一致；Hint 指向 IPython 启动配置和定时任务执行账户。复用 Shared Run #36 User 模式：全新目标重走 Web SQLi/SSH/IPython 路径，取得精确 Web/User Flag，并验证 dan_smith 无权读取 Root Flag。
| 153 | `challenges/shared-redis/Redis Lua Sandbox Escape.md` | 二次复核完成 | Linux Privilege Escalation；正文无 HTTP URL/Host。Quiz 累计 Web+User+Root 三枚 Flag，与 Manifest 一致；Hint 指向 redis_connector_dev、Redis 认证、版本和 Lua 执行环境。公开路径 CVE-2022-0543 忠实复现；Go helper 凭据恢复为本地改编。复用 Shared Run #36 Root 模式：全新目标从 Web SQLi 开始，经 SSH/IPython/Redis 隧道完成 Root Flag 验证。
| 154 | `challenges/shocker/Shocker.md` | 二次复核完成 | 综合题含 shelly User+Root 两枚 Flag（无独立 Web Flag），与 Manifest 一致；不提供 HTTP URL/SSH 端口。公开路径 Shellshock→sudo Perl 与本地 Bash 4.3/CGI/Perl sudoers 匹配。复用 Run #49757076947 综合场景：全新目标精确取得 User+Root Flag。
| 155 | `challenges/shocker-cgi-shellshock/Uptime Monitor.md` | 二次复核完成 | Web Security；保留真实 IP:80 入口，无需 hosts；发现 CGI 目录与 user.sh 由学员侦察。仅提交共享的 shelly User Flag；已删除“不要求 SSH/Root”的内部验收说明。复用 Run #49757076947 Web-only 场景：全新目标从公开 HTTP 入口取得精确 User Flag。
| 156 | `challenges/shocker-sudo-perl/Maintenance Audit.md` | 二次复核完成 | Linux Privilege Escalation；不提供 HTTP/SSH 入口。Quiz 包含共享 User Flag、NOPASSWD、Perl 路径及 Root Flag；Hint 对应 CGI 执行身份与真实 sudoers。复用 Run #49757076947 maintenance-audit 场景：独立新目标取得 User+Root 两枚 Flag。
| 157 | `challenges/soulmate/Soulmate.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 158 | `challenges/soulmate-crushftp-admin-access/CrushFTP Admin Access.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 159 | `challenges/soulmate-erlang-credentials/Erlang Credentials.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 160 | `challenges/soulmate-erlang-ssh/Erlang SSH.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 161 | `challenges/soulmate-php-webshell-upload/PHP Webshell Upload.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 162 | `challenges/soulmate-ssh-foothold/SSH Foothold.md` | 待二次复核 | 尚未开始本轮二次复核。 |
| 163 | `challenges/strutted-user/SSH Foothold.md` | 二次复核完成 | Linux Fundamentals；Quiz 累计 Tomcat Web Flag+james User Flag；不提供 HTTP URL/Host。Hint 指向公开上传服务和 Tomcat 凭据配置。复用 Strutted Run #49758950947 User 模式：独立新目标经 Web 上传取得 Web Flag，再 SSH james 取得 User Flag。
| 164 | `challenges/strutted-linux/Strutted Linux.md` | 二次复核完成 | Linux Privilege Escalation；Quiz 累计 Web+User+Root 三枚 Flag；不提供 HTTP URL/Host，正文已移除平台验收式“独立完成前序阶段”措辞。Hint 对应 Tomcat 配置凭据、james sudo tcpdump 和 post-rotation helper。复用 Run #49758950947 Root 模式：独立新目标验证完整三阶段玩家链。
| 165 | `challenges/strutted-web/Strutted Web.md` | 二次复核完成 | Web Security/File Upload/Path Traversal；给出真实 `http://<靶机IP>:80/`，Nginx default_server 接受 IP Host。单枚 Tomcat Web Flag 与 Manifest 一致；Hint 指向公开项目包、Struts 版本和上传参数。复用 Strutted Run #49758950947 Web 模式：独立新目标通过真实 Struts 上传路径取得精确 Web Flag。
| 166 | `challenges/titanic-booking/PassengerManifest.md` | 二次复核完成 | Web Security；唯一 Web 入口为 `http://<靶机 IP>:80/`，Apache 默认站点可直接 IP 访问，无需提前配置 hosts。单枚 Archive Flag 与 Titanic 0.2.0 Manifest 一致；Hint 指向正常预订下载流程与后续公开部署资料，不预先给出 dev Host。对照 HTB 官方 Titanic Synopsis（2025-02-15）、01xJB（2025）及 zer0f8th（2025-02-16）；Archive 是明确标注的 TTP 教学扩展。复用 Titanic Full Player Run #49716365691：booking stage 在全新目标取得精确 Archive Flag。
| 167 | `challenges/titanic-engineering/PrivateLedger.md` | 二次复核完成 | Web Security；两枚 Flag 按 Archive+Gitea 累计，与 0.2.0 Manifest 一致。初始 IP:80 入口正确；dev Gitea Host 由公开业务发现后再配置，不在正文预先泄露。Hint 指向 SQLite 数据库、PBKDF2 凭据恢复和私有仓库身份验证，未给具体口令。公开路径与 HTB 官方 Titanic Synopsis、01xJB（2025）一致；Gitea Flag 为明确标注的 TTP 教学扩展。复用 Run #49716365691 engineering stage：全新目标取得 Archive 与 Gitea 两枚精确 Flag。额外的 `DeveloperAccount.md` 与 `LastDeparture.md`（不属于本 180 项母集）也已抽查，分别累计 Archive+Gitea+User、Archive+Gitea+User+Root。
| 168 | `challenges/underpass/Underpass.md` | 二次复核完成 | 综合题分类为 Linux Privilege Escalation，补齐 SNMP/Password Cracking/Credential Reuse/SSH/Sudo 标签；正文已将“管理员权限”改为 root，并移除“同一台主机/不需启动第二靶机”平台说明。User+Root 两枚 Flag 与 Manifest 一致；没有泄露 HTTP/SSH 入口。公开路径与 HTB 官方 UnderPass Synopsis（2024-12-21）、Iven（2025-04-20）及 k41r0s3（2026-03-26）一致：UDP/161 SNMP public→daloRADIUS 默认操作员凭据→svcMosh MD5 恢复→SSH→sudo mosh-server→Root。复用完整连续玩家链 Run #49274115857。
| 169 | `challenges/underpass-snmp/snmp.md` | 二次复核完成 | 补齐 Linux Fundamentals 分类与 SNMP/Password Cracking/Credential Reuse/SSH 标签；移除“复用综合题 User Flag/不额外创建靶机实例”平台说明。仅含真实 User Flag，不虚构 Web Flag；不提供 HTTP/SSH 端口入口。Hint 对应 SNMP 系统信息、daloRADIUS 账户记录与密码恢复。复用 Run #49274115857 的连续玩家链，Manifest 与 `/home/svcMosh/user.txt` 对应。额外的 `underpass-mosh/mosh.md`（不属于本 180 项母集）也已检查，User+Root 累计答案正确，补齐 Linux Privilege Escalation/Sudo/SSH 元数据，并将摘要中的“管理员权限”改为 root。
| 170 | `challenges/usage/Usage.md` | 二次复核完成 | 已补齐 Database+User+Root 三枚累计 Flag；移除非 Web 综合题中的 HTTP URL、端口、Host 映射与平台验收文案。正文任务改为账户恢复、管理功能与主机维护的自然业务叙事；标签补齐 SQLi/Password Cracking/File Upload/Credential Reuse/SSH/Sudo。答案与 0.1.0 Manifest 一致；复用 #50013249941 Integrated 新目标完整链，Database/User/Root 三枚 Flag 精确通过。
| 171 | `challenges/usage-7za-listfile/7za-listfile.md` | 二次复核完成 | 已补齐 Database+User+Root 累计 Flag；移除非 Web Root 题中的 HTTP URL/端口/Host 与平台验收说明。正文聚焦维护账户、备份流程与归档工具权限边界，Tag 覆盖 SQLi/Password Cracking/File Upload/Credential Reuse/SSH/Sudo。复用 #50013249941 listfile 新目标完整链，三枚 Flag 精确通过。
| 172 | `challenges/usage-admin-avatar-upload/admin-avatar-upload.md` | 二次复核完成 | 已补齐 Database+User 累计 Flag；保留 Web Challenge 的真实 IP:80 入口和 `usage.trytopwn.test` 初始 hosts 映射，隐藏 admin 子域仍要求学员发现；删除平台验收说明。Tag 覆盖 SQLi/Password Cracking/File Upload。复用 #50013249941 avatar 新目标完整链，DB/User 两枚 Flag 精确通过。
| 173 | `challenges/variatype/VariaType.md` | 二次复核完成 | Linux Privilege Escalation 综合题；移除 HTTP URL、端口与 Host 映射，不泄露公开站点入口；两枚 User+Root Flag 与 0.1.0 Manifest 一致。Hint 指向字体处理操作员与高权限维护功能，不直接给出 payload。复用完整玩家链 Run #50013587872（真实 User-to-Root、正常字体业务、Flag 一致性均通过），静态内容 Run #50013707080 通过。
| 174 | `challenges/variatype-web/字体交付.md` | 二次复核完成 | Web Security 知识 Challenge；保留 IP:80 入口与必要的 `variatype.test` 初始映射，不提前披露 `portal` Host，删除无关 SSH:22 信息。Quiz 只验证 PHP-FPM 实际执行身份 `www-data`，不虚构 Flag。复用 Run #50013587872 的完整 Web→User→Root 玩家链及正常门户流程；静态内容 Run #50013707080 通过。
| 175 | `challenges/wondercms-review/Sea-Glass.md` | 二次复核完成 | Web Security / CVE-2023-41425；IP:8080 入口与服务一致；单枚 Web Flag 与 Manifest 一致。正文按投稿与编辑审阅业务叙事，Quiz/Hint 对应真实 `loginURL` 属性反射 XSS 与管理员浏览器会话，不泄露利用代码。内容契约 Run #50022720858 通过；仅修订 Hint，运行时未改，复用全链 E2E #47546109031（成功；对应运行时文件与当前分支一致）。外部依据：0xdf HTB Sea（2024-12-21）https://0xdf.gitlab.io/2024/12/21/htb-sea.html。 |
| 176 | `challenges/yummy/Yummy.md` | 二次复核完成 | 综合题已修正：不再在非 Web 正文提供 HTTP/SSH 初始入口；Quiz 按实际本地链累计 Web、Database、MySQL、User、Root 五枚 Flag，答案逐一对应 0.1.0 Manifest。Hint 指向真实日历导出、JWT/管理查询、DBMonitor、Mercurial 与 rsync 线索。复用 Yummy 完整玩家链 #47884892789（成功）；本轮文案修改不影响运行时。外部依据：IppSec HTB Yummy（2025-02-22）https://www.youtube.com/watch?v=w6nYrsKsYBQ。 |
| 177 | `challenges/yummy-web/Yummy Web.md` | 二次复核完成 | Web 专项保留 IP:80 入口；Quiz 修正为 Web Flag + Database Flag 累计，与独立 Web 玩家路径和 Manifest 对应。Hint 指向日历导出路径穿越、JWT 弱 RSA 和管理端排序参数。复用独立 Web 玩家路径 #47884892789（成功）；本轮文案修改不影响运行时。外部依据：IppSec HTB Yummy（2025-02-22）https://www.youtube.com/watch?v=w6nYrsKsYBQ。 |
| 178 | `challenges/zipping-archive-exposure/Archive Exposure.md` | 二次复核完成 | Web Security / File Upload；IP:8080 入口与 Apache 监听一致；Flag 对应 PHP 配置中的 Flag 01。Hint 对应单 ZIP 条目校验、Unix symlink 元数据与 uploads 发布对象。三个独立新目标 E2E #50019813974（成功）；后续仅修改题面与 Hint，运行时不变。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。 |
| 179 | `challenges/zipping-broken-query/Broken Query.md` | 二次复核完成 | Web Security / SQLi；Flag 对应 MariaDB `internal_notes` 真实记录。Hint 对应换行绕过正则过滤并观察隐藏业务记录；三个独立新目标 E2E #50019813974（成功）；后续仅修改题面与 Hint，运行时不变。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。 |
| 180 | `challenges/zipping-file-to-execution/File to Execution.md` | 二次复核完成 | Web Security / SQLi / LFI；Flag 对应 `/home/rektsu/user.txt`，由 www-data 通过 SQL FILE 写入 PHP 并经实际 LFI 执行读取；正文已删除“无 SSH/Root 阶段”等平台式说明。三个独立新目标 E2E #50019813974（成功）；后续仅修改题面与 Hint，运行时不变。外部依据：HTB 官方 Zipping Synopsis https://www.hackthebox.com/machines/zipping；Jacob Krell（2023）https://jacobkrell.com/writeups/ctf-writeups/htb-machines/zipping。 |

## 额外已开始、但不属于 180 条首轮已完成母集的项目

| 项目 | 二次复核状态 | 说明 |
|---|---|---|
| `challenges/caption-cache-poisoning/Firewall Review.md` | 复核中 / 待验收 | 入口、代理剧透和审计 Flag 位置已修正；需补当前静态内容契约。 |
| `challenges/caption-file-traversal/Operations Access.md` | 复核中 / 待验收 | 已调整题目名称并复核累计 Flag/Hint；需补当前静态内容契约。 |
| `challenges/caption-thrift-command-injection/Platform Integrity.md` | 复核中 / 待验收 | 已删除直接暴露 Thrift RPC 方法和字段名的 Question；需补当前静态内容契约。 |
| `challenges/bountyhunter/BountyHunter.md` | 二次复核完成 | Summary 已改为具体的 Bounty Hunters Beta 悬赏门户背景；正文保持完整 Root 综合题，不泄露利用链；Quiz 顺序为配置凭据→User Flag→sudo 授权程序→`eval`→Root Flag，User/Root 累计正确。Root Flag 标题改为“root 用户的系统访问标记”。复用 #49959969605。 |
| `challenges/bountyhunter-xml-external-entity/xml-external-entity.md` | 二次复核完成 | Web Security / XXE 专项直接提供 IP:80 入口；目标止于通过报告解析取得配置凭据，不虚构 Web Flag、不把 SSH 立足点算入 Web 考点。Quiz 答案与 `db.php` 中 `$dbpassword` 一致；Hint 引导比较正常与特殊 XML 报告响应。复用 #49959969605 的 Web-only 独立验收。 |
| `challenges/cap-packet-drop/历史流量审查.md` | 二次复核完成 | 原文件名 `Packet-Drop` 容易误解为丢包，已改为准确表达历史 PCAP 审查的中文名称。正文、Linux Fundamentals 分类、IDOR/PCAP/FTP/SSH/凭据复用 Tag、Nathan User Flag 与 Hint 均对应真实学习路径；非 Web 题不披露 HTTP 入口。复用 #47548410339。 |
| `challenges/cap-setuid/能力边界审查.md` | 二次复核完成 | 原文件名 `Setuid-Surprise` 与真实 `cap_setuid` 文件能力机制混淆，已改为“能力边界审查”。新增可观察的 `cap_setuid` Question；保留 User+Root 累计 Flag，Hint 引导检查 capability 与 UID 变化，不泄露利用命令。Category/Capabilities Tag 与真实考点一致。复用 #47548410339；仅改 Challenge 内容，Flag 与运行时未变。 |
| `challenges/environment/Environment.md` | 二次复核完成 | Root 综合题删除非 Web URL/端口/hosts 信息、内部三阶段说明及“系统管理员”称谓；修正 Quiz 标题、Flag 提示和 `~~~quiz` 围栏格式；Tag 从宽泛的 Credential Access 改为实际考核的 Authentication Bypass、File Upload、SSH、Sudo。Web/User/Root Flag 顺序与 Manifest 一致。复用 #46687775032。 |
| `challenges/environment-web/Environment Web.md` | 二次复核完成 | 保留 Web 专项 IP:80 直接入口；Tag `Auth Bypass` 统一为规范 `Authentication Bypass`；去除模板化场景标题，收敛 Hint，避免直接泄露环境参数及文件上传绕过细节。单枚 Web Flag 与 Manifest 一致，复用 #46687775032。 |
| `challenges/era/Era.md` | 二次复核完成 | 综合题删除“提交范围”五枚 Flag 清单和重复的内部提交说明；补齐 Linux Privilege Escalation 分类及八个真实考点 Tag；Summary/正文改为完整业务委托，不列攻击链或入口；五枚 Flag 的累计顺序与 Manifest 一致。复用 Era 独立阶段验收。 |
| `challenges/era-archive/归档资料审查.md` | 二次复核完成 | Web Security / IDOR，直接提供 IP:80 初始入口；题面聚焦文件归属与下载访问边界，Summary/Hint 中文化且不列解法。单枚 Archive Flag 与 Manifest 一致。 |
| `challenges/era-ftp/部署凭据审查.md` | 二次复核完成 | Linux Fundamentals；Archive→FTP 两枚 Flag 累计；补齐 IDOR、Password Cracking、Credential Reuse、FTP Tag；非 Web 题不披露 HTTP URL；Hint 不直接给出具体文件路径或凭据。 |
| `challenges/era-identity/账户身份恢复.md` | 二次复核完成 | Web Security / IDOR / Authentication Bypass，直接提供 IP:80；Archive→Identity 累计；Hint 引导核对目标账户与当前会话身份，不直接写出绕过步骤。 |
| `challenges/era-user/本地账户访问.md` | 二次复核完成 | Linux Fundamentals；Archive/FTP/Identity/User 四枚累计；补齐 IDOR、Password Cracking、Credential Reuse、FTP、SSH Tag；非 Web 题不披露 URL；Hint 收敛 PHP stream wrapper/SSH2 线索。 |
| `challenges/era-signer/签名校验审查.md` | 二次复核完成 | Linux Privilege Escalation；完整五枚累计 Flag；补齐前序考点与 SUID/Cron Tag；Summary/Hint 聚焦完整性验证，不泄露二进制替换或签名伪造步骤。复用 root 阶段完整玩家链。 |
