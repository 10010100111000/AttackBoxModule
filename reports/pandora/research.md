# Pandora 原版研究与实现映射

## 1. 来源证据

| 结论 | 证据 |
|---|---|
| SNMPv2c 暴露主机、网络、进程及参数 | [0xdf Pandora：SNMP 章节](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| SNMP 进程参数形成 Daniel SSH 初始凭据 | [0xdf Pandora：Daniel SSH 章节](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| Pandora FMS 仅 localhost VHost，运行身份为 Matt | [0xdf Pandora：Apache VHost 章节](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| 目标版本 v7.0NG.742_FIX_PERL2020 | [0xdf Pandora：版本识别](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| CVE-2021-32099 的真实 SQL 注入与会话解码机制 | [SonarSource 原始代码分析](https://www.sonarsource.com/blog/pandora-fms-742-critical-code-vulnerabilities-explained/)；[7Rocky：Matt Session 与伪造 admin Session 的区别](https://7rocky.github.io/en/htb/pandora/) |
| SQL 注入修复的单行上游差异 | [上游修复提交](https://github.com/pandorafms/pandorafms/commit/9f9cc9beda4b77aa96636069c8bac5a63a6aadf1) |
| mpm-itk 使用 seccomp 限制 Web 子进程的 UID/GID 变更；SSH 会话保留正常 SUID 行为 | [0xdf Pandora：Beyond Root](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html)；[mpm-itk `LimitUIDRange` / `LimitGIDRange` 源码说明](https://sources.debian.org/src/mpm-itk/2.4.7-04-1/mpm_itk.c/)；[seccomp UID/GID 系统调用过滤](https://sources.debian.org/src/mpm-itk/2.4.7-04-1/seccomp.c/) |
| Matt profile 2 同时允许 Events 路线并拒绝 File Manager | `events.php` 响应执行要求 EW；File Manager 页面要求 PM；`upload_file()` 处理器要求 AW；profile 2 为 event_edit=1、pandora_management=0、agent_edit=0；管理员由 `check_acl()` 的 `is_user_admin()` 短路放行 | [Events ACL](https://github.com/pandorafms/pandorafms/blob/51606144ad9d7537ec7db08f90d35356821947be/pandora_console/include/ajax/events.php)；[File Manager page ACL](https://github.com/pandorafms/pandorafms/blob/51606144ad9d7537ec7db08f90d35356821947be/pandora_console/godmode/setup/file_manager.php)；[Upload handler ACL](https://github.com/pandorafms/pandorafms/blob/51606144ad9d7537ec7db08f90d35356821947be/pandora_console/include/functions_filemanager.php)；[check_acl](https://github.com/pandorafms/pandorafms/blob/51606144ad9d7537ec7db08f90d35356821947be/pandora_console/include/functions.php)；[Profile schema](https://github.com/pandorafms/pandorafms/blob/51606144ad9d7537ec7db08f90d35356821947be/pandora_console/pandoradb.sql) |
| CVE-2020-13851 Events RCE（742/743 路线） | [CoreLabs CORE-2020-0010 公告](https://www.coresecurity.com/core-labs/advisories/pandora-fms-community-multiple-vulnerabilities)；[Rapid7 Metasploit 模块的版本范围](https://github.com/rapid7/metasploit-framework/blob/master/modules/exploits/linux/http/pandora_fms_events_exec.rb)；[0xdf 在 HTB Pandora 上实际演示](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| CVE-2020-7935 File Manager PHP 上传 | [Pandora FMS 官方 CVE 索引](https://pandorafms.com/en/security/common-vulnerabilities-and-exposures/)；[7Rocky 原版 HTB 攻击链](https://7rocky.github.io/en/htb/pandora/)；[HHousen 原版 HTB 攻击链](https://htb.haydenhousen.com/machines/pandora) |
| Pandora 742 官方历史源码发行目录 | [SourceForge Pandora 742](https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/) |

## 2. 上游源码验证

已读取固定上游 Git 对照 commit `2447514c414d873cfa398f27db76f589926b23d7` 中以下文件（未读取任何 README）。该 commit 是后续源码快照 PC200122，仅用于与官方历史发行包比较，不是 Docker 构建输入：

- Git 对照快照 `pandora_console/include/config_process.php`：v7.0NG.742，Build PC200122；Docker 实际使用的官方 Console tarball 标记为 PC191218。
- `pandora_console/include/chart_generator.php`：读取 `$_REQUEST['session_id']` 并创建 PandoraFMS User。
- `pandora_console/include/lib/User.php`：将外部 session id 用作 `tsessions_php.id_session` 查询值，再将数据库 session data 交给 `session_decode()`。
- `pandora_console/include/db/mysql.php`：`mysql_db_format_array_where_clause_sql()` 对字符串值直接构造 SQL 条件。
- Git 对照快照中的 `pandoradb.sql` 与 `pandoradb_data.sql` 用于比较数据库差异；Docker 以官方 PC191218 Console tarball 内的 schema / seed 为准。

上游修复 commit `9f9cc9b` 在 2020-01-23 将 User.php 的查询值改为 `io_safe_input()`。固定 Git 对照快照保留漏洞代码；官方 PC191218 tarball 的版本标记与漏洞路径也已在 Docker 构建及运行验收中验证。

## 3. 预期攻击与权限链

1. 目标 IP 侦察发现 UDP/161、TCP/22、TCP/80。
2. SNMPv2c process table 泄露 host_check 的运行参数；凭据用于 Daniel 的 OpenSSH 登录。
3. 通过 SSH 本地转发访问只监听 loopback 的 Pandora FMS Apache VHost。
4. 在真实 Pandora FMS 7.0NG.742 Console 中利用 CVE-2021-32099 的 chart_generator.php?session_id SQL 注入。已有 Matt Session 与管理员 Session 必须区分：Matt Session 不是管理员；使用 UNION 返回 id_usuario|s:5:"admin"; 伪造管理员会话。
5. 使用管理员会话访问原版 File Manager（CVE-2020-7935），通过真实上传表单将 PHP 文件写入 pandora_console/images，再由 HTTP 访问执行。该 Web 执行上下文由 Apache mpm-itk 以 Matt 身份运行。
6. 从 Matt Web Shell 建立正常 SSH 会话。mpm-itk 的 UID/GID seccomp 与 Apache 主进程 NoNewPrivs 限制 Web 子进程使用 SUID；SSH daemon 不继承该属性，因此正常 SSH Matt 会话可使用 SUID helper。
7. 在 SSH Matt 会话中调用 root-owned pandora_backup，其 system() 使用 PATH 中的 tar，形成 Root 提权.

## 4. 正常业务还原范围

- 公网入口：PLAY by Panda.TTP 静态业务页已完成模板清理，保留品牌关系、监控服务介绍、联系方式和营业时间；导航、站内锚点、邮件链接均有实际去向。没有后端提交接口，因此不展示伪造的联系表单；无效价格、客户评价、合作商 Logo 和空链接已移除。静态资源与离线字体检查由 public-site CI #51607384337 通过。
- Pandora FMS：使用真实上游 Console、原版数据库 schema 和默认 seed，不以自制登录页或静态截图替代。产品默认 admin/pandora 凭据必须在 HTB 风格实例中失效，管理员身份由真实 SQLi 会话伪造取得。
- 首次登录注册向导：7.0NG.742 的 `general/register.php` 将空 `pandora_uid` 视为待注册，并在管理员首次登录时自动打开注册窗口；原版 Cancel registration AJAX 动作将该 token 写为 `OFFLINE`。Lab seed 采用相同的显式离线状态，并将 `autoupdate` 设为 0。原版 Newsletter 向导以管理员 `tusuario.middlename` 为空或 `0` 为待处理状态，Cancel newsletter 动作将其写为 `-1`；Lab seed 同样采用该原生退出值。这样关闭不适用的在线注册与订阅提示，同时保留“未注册”的真实状态，不伪造 Pandora FMS 注册成功。
- 已有浏览器验收：登录、默认凭据拒绝、随机管理员登录、Agent inventory、Event 列表与 Web Flag、Report inventory、管理员 File Manager 原版上传和 PHP 以 Matt 身份执行；两条 RCE 路线的 SSH / User / Root 由独立 E2E 验证。
- DB seed：至少包含多台 Agent、不同状态 Module、历史数据、Event、Report、用户与权限关系；所有导航项必须有真实页面或明确权限状态，不能出现意外 404/500/空白页。
- 专用 Dashboard 菜单由固定上游 Community 源码中的 `enterprise_hook('dashboard_menu')` 注入，Dashboard 属于 Enterprise 扩展；Community 目标验收默认 `Pandora FMS Overview`，不把缺失的 Enterprise 页面记为靶机故障。
- 最新浏览器证据：Tactical View、Agent inventory、Agent detail、Module monitoring inventory 均通过。Module 列表此前为空白，是七个种子模块的 `id_modulo` 全部误设为 0；原版 `status_monitor.php` 将其 INNER JOIN 到 `tmodule.id_module`，故记录被排除。现修正为六个 Agent module (`id_modulo=1`) 和一个 Network module (`id_modulo=2`)，并由 `challenge_contract_check.py` 静态验证七条映射。
- SNMP Console 的 Community 路由返回 HTTP 200 并显示 `SNMP Console` 标题；页面正文未稳定暴露预期的空 trap 提示，因此浏览器契约只验证页面可达和标题，不强制空状态文案。浏览器专项 CI #51613884499 已通过 Module 历史详情、Event 详情、File Manager 目录浏览，以及 SNMP Console、User/Profile 管理、Event 列表和 Report inventory。
- 不运行多目标主机；所有服务和数据库都在单一容器边界内。

## 5. Challenge 设计与实现

- `challenges/pandora-web/Pandora FMS 内部控制台.md`：Web Security，独立从初始目标开始；服务发现与内部 VHost 发现是本题入口的一部分。完成 SNMP/SSH 隧道后，验证 Pandora FMS SQLi 会话身份边界并取得 Web Flag。
- `challenges/pandora/Pandora 从监控服务到 Root.md`：Linux Privilege Escalation，独立从全新目标开始，包含前置 SNMP/SSH、会话身份边界、原版 File Manager 上传与 Matt SSH 路径，随后利用真实 SUID/PATH 边界取得 Root Flag。
- 原机 User/Root 两枚 Flag 保持不变；TTP 在真实 `tevento.evento` 维护记录中增加一枚明确披露的 Web 教学 Flag。综合 Challenge 累计验证 Web、User、Root 三枚 Flag。
- 两份 Challenge 的 Flag、Frontmatter、受控 Tags、独立 Web Flag 与累计 Flag Quiz 契约已由 `challenge_contract_check.py` 验证，并随 Foundation CI #51600532788 通过。
- 不创建 Writeup，除非用户后续明确要求。

## 6. 当前实现状态与验收结论

- 当前唯一制作分支：lab/htb-pandora。原始完整 Foundation Run：[CI #51603817930](https://github.com/10010100111000/AttackBoxModule/actions/runs/51603817930)；验收提交：8f089f4eb7239e264b1b13b489c70f1546a579c8；Job conclusion：success。
- 公网入口已完成第一轮清理：[public-site CI #51607384337](https://github.com/10010100111000/AttackBoxModule/actions/runs/51607384337) 通过站内锚点、资源路径、无模板残留、无伪造表单和离线字体检查。它是静态页面验收，不替代 Pandora Console 浏览器验收。
- 工作流隔离修正：第一版 public-site 测试脚本位于 `labs/pandora/tests/`，未被原 Foundation path filter 排除，因此误触发 Foundation #51607383923。该次失败来自 `healthcheck.sh` 仍断言旧首页标题 `Play | Landing`，不是攻击链失败；已更新为新标题，并将 public assets、public/browser-only test scripts、healthcheck 与 catalog-only 状态更新从 Foundation 触发路径排除。静态页面由 `pandora-public.yml` 检查，额外 Console 页面由 `pandora-browser.yml` 单独检查。
- Foundation #51610904470 曾因模块映射静态检查的正则过度转义失败；#51611036164 已通过该静态检查与镜像构建，但 `foundation_smoke.sh` 仍要求旧页面标题和已移除的 `fullName` 表单。该 smoke 断言已在 #73587e1 修正。最新 #51611710552 的 Foundation smoke 和两条独立攻击链均通过；其整体 Job 仍因旧浏览器断言要求 SNMP Console 必须显示特定 no-traps 文案而失败。#51612226424 使用修正后的页面可达性断言重新执行浏览器专项。
- Pandora Console / Server 两个官方发行包已直接提交到 labs/pandora/vendor/upstream/；Docker source stage 通过 COPY vendor/upstream/ 使用仓库内归档，解包前验证 SHA-256 和 PC191218 / Build 200103 标记，不再访问 SourceForge。
- MySQL Community 5.7.42 的 mysql-client、mysql-community-client、mysql-community-server 三个 .deb 及 SHA-256 清单、签名公钥和 GPLv2 许可文本也已入库。Docker 使用 BuildKit read-only bind mount 校验并安装本地包，不再访问 MySQL APT Repository 或 keyserver；普通 Debian Buster OS / PHP 依赖仍来自 Debian archive。
- 真实 Docker build、Pandora / MySQL 包哈希和版本检查、健康检查、Foundation smoke、SNMP/Daniel SSH/loopback Console、MySQL/Pandora API、mpm-itk/seccomp/NoNewPrivs 与 SSH SUID 边界均通过。
- 两条完整攻击链分别通过：Matt 非管理员 Session -> CVE-2020-13851 Events RCE -> Matt SSH -> User -> Events 独立 PATH helper -> Root；伪造 admin Session -> CVE-2020-7935 File Manager 上传 -> Matt Web -> 本路线 SSH -> User -> File Manager 独立 PATH helper -> Root。两条路线没有共享 PATH helper。
- Browser acceptance CI #51613884499 通过默认凭据拒绝、随机管理员登录、Tactical View、Agent inventory/detail、Module monitoring inventory/history detail、SNMP Console、User/Profile 管理、原版 File Manager 页面及目录浏览、Event list/detail 与 Report inventory。File Manager PHP 上传执行和 Matt 身份也由现有攻击链验收覆盖。
- 最新镜像大小 1054653562 bytes；CI #51603817930 稳态内存 298.2 MiB、50 PIDs。浏览器验收 Artifact：17775860822。
- 原题定制 host_check 与 pandora_backup 仍是按公开 Ghidra 反编译及行为重建的程序，不声称为原始二进制副本；Matt profile 2 是行为级权限适配，原机精确 Profile ID 未确认。
- Lab 运行与双路线 E2E 已通过。GHCR 仍未发布，因为镜像发布工作流限定 main push；本轮未合并 main。故 catalog/lab-images.json 继续标记 pandora.status=unpublished，不能将 Foundation PASS 当成镜像已发布。
## 7. Public original-source and Docker comparison (2026-12-24)

- SourceForge's original 7.0NG.742 directory is dated 2019-12-18 and contains the Console tarball (84.2 MB), Server tarball (8.2 MB), and a 1.6 GB ISO.
- Original Console tarball SHA-256: `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c`.
- Original non-fixed Server tarball SHA-256: `a988b94ada91586752d0be0207f21b0c633f2676b12a28a4ea7dec55b382571d`.
- Separate `742_FIX_PERL2020` Server tarball SHA-256: `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb`. The Perl fix is a Server artifact, not a different Console vulnerability version.
- The Docker build copies the official Console 7.0NG.742 PC191218 and Server 7.0NG.742_FIX_PERL2020 PC200103 tarballs from `labs/pandora/vendor/upstream/`, verifies both SHA-256 values before extraction, and records them in `/opt/pandora-source/source-versions.txt`. It does not download Pandora packages from SourceForge during image builds. The standard 742 Server tarball remains comparison-only and is not vendored as a build input.
- Public GitHub/Docker Hub searches did not find a verifiable full HTB Pandora machine image or complete original HTB Docker Compose/Dockerfile. Official Pandora FMS Docker build material found during the search targets an older 7.0NG.740 product stack. The 7.0NG.742 Docker Hub result is an Agent image; neither reproduces HTB-specific Daniel/SNMP, loopback VHost, Matt identity boundary, or custom SUID helper.
- Public `0x7377/Hack-The-Box-Machines` Pandora directory contains machine notes and extracted information, not a complete runnable target image. Original `host_check` and `pandora_backup` remain HTB-specific binaries; public Ghidra decompilation is behavioral evidence, not original C source.
- Public HTB session-table snapshots differ by capture time and writeup (46, 53 and 56 rows have been reported); they consistently show many Daniel/NULL rows and one Matt session. The exact live count is not a stable invariant. SonarSource documents the vulnerable chart_generator.php?session_id -> PandoraFMS\\User -> tsessions_php -> session_decode() path.
- First initialization creates representative fixtures (31 Daniel, 21 NULL, one Matt) with per-instance IDs; this is a synthetic starting sample, not a claim to copy the original table exactly. The upstream load_session.php deletes rows with data IS NULL when initializing the session handler, and normal Console/API requests create runtime sessions. Post-startup tests therefore assert the persistent Matt and Daniel fixtures, not an exact total or NULL-row count.

## 8. Pandora FMS Web RCE paths: Events and File Manager

Public evidence confirms that the 7.0NG.742 console exposes more than the Events command-response route:

- Versioned vendor references: the official Pandora FMS CVE index lists CVE-2020-7935 (File Manager through 7.42), CVE-2020-8511 (File Repository through 7.42), CVE-2020-5844 (File Repository in 7.0NG.742_FIX_PERL2020), and the later 7.44 findings CVE-2020-13852 (File Manager) / CVE-2020-13855 (File Repository). The CoreLabs 2020-06 advisory covers Events and upload findings and lists 742/743 Virtual Appliance ISOs plus 744 Docker/ISO in its tested package set; do not infer every 7.44 CVE is present in the HTB 742 build from that aggregate list alone.
- Version nuance for Events: CVE-2020-13851 is the CoreLabs Events RCE identifier. Pandora FMS's current vendor CVE index labels that finding as 7.44, while the CoreLabs advisory's tested-package list includes 742/743 Virtual Appliance ISOs as well as 744 Docker/ISO builds; Rapid7's module explicitly lists 742, 743 and 744. 0xdf's HTB Pandora writeup demonstrates the Events RCE against the retired HTB target. Therefore the 7.44 vendor index entry is not sufficient to exclude the Events route from the 742 HTB reconstruction.
- CoreLabs CORE-2020-0010 describes CVE-2020-13851 in the Events feature. The vulnerable request uses `ajax.php`, `page=include/ajax/events`, `perform_event_response=10000000`, `target`, and `response_id=1`. The original HTB route uses the existing Matt Session, which is not a Console administrator; the command executes in the mpm-itk Matt context. Historical CI #169 tested command execution as Matt, but the then-current account seed incorrectly gave Matt Administrator privileges, so it does not prove the corrected non-admin authorization boundary.
- Server package comparison: the official FIX_PERL2020 `pandora_server_installer` differs from the Git reference in version/build metadata (official 7.0NG.742_FIX_PERL2020 / 200103 versus Git PC200122); `Core.pm` differs only by whitespace around the fix, `DataServer.pm` and `Tools.pm` match, and `PluginTools.pm` has build metadata/spacing differences. The ordinary 742 Server and FIX_PERL2020 Server tarballs differ in 14 files; the four Perl date-conversion modules use `strftime` in the FIX package. The Docker build now consumes the official FIX_PERL2020 tarball directly.
- Official tarball vs Git reference comparison (commit `2447514c414d873cfa398f27db76f589926b23d7`, PC200122): `User.php`, File Manager page, and `load_session.php` are byte-identical; `chart_generator.php` differs only in a frontend script include; `events.php` differs in severity handling and optional SSH port construction but retains the vulnerable `system()` command path; `functions_filemanager.php` differs in MIME fallback and download-link handling while its upload path remains. The official database schema lacks Git-added `tserver.port` and `tgroup.id_group_map`, and uses integer `tevent_filter.severity`; its data seed differs by one `custom_module_units` row. The build now uses the official tarballs, not this later Git snapshot.
- The original 7.0NG.742 File Manager issue is CVE-2020-7935: Pandora FMS lists it for versions through 7.42 and describes administrator-only PHP upload into an externally reachable directory. CVE-2020-13852 is the later File Manager finding for Pandora FMS 7.44; the CoreLabs advisory lists 742/743 Virtual Appliance ISOs among its tested packages, but that package list alone does not establish that the 7.44 CVE identifier applies to the exact HTB 742 image. Use CVE-2020-7935 as the version-matched identifier for this File Manager path.
- The official 742 Console tarball file list contains no `pandora_console/images/.htaccess`; it does contain the separate attachment access-control file. The current official community deployment script also removes `php_flag engine off` from images and attachment `.htaccess` files if present. CI #178 confirms PHP executes in the reconstructed `images` path.
- The File Manager workflow is the original index.php?sec=gsetup&sec2=godmode/setup/file_manager route. It uploads a PHP file into pandora_console/images; the file is then directly reachable below /pandora_console/images/. The upstream upload handler requires AW and the File Manager page requires PM. CI #195 / #197 prove the forged admin Session, original upload form, PHP execution as Matt, route-specific SSH key installation, Matt SSH and User Flag. CI #197's PATH helper was shared with the Events route; CI #199 installs it under a distinct File Manager-specific PATH and checks that the destination does not already exist.
- File Repository is a separate feature and upload handler. Pandora FMS lists CVE-2020-8511 for File Repository PHP uploads through 7.42, and separately lists CVE-2020-5844 for the exact 7.0NG.742_FIX_PERL2020 path at `index.php?sec=godmode/extensions&sec2=extensions/files_repo`. CVE-2020-13855 is the later File Repository finding for 7.44. Do not collapse these issues or apply the 7.44 identifier to the HTB 742 image.
- HTB writeups for Pandora confirm the practical File Manager route: obtain an administrator session, upload a PHP file through Admin Tools -> File Manager, then access it in `pandora_console/images/` to obtain the Matt web execution context.

### Current lab coverage

- Correct shared path: SNMP -> Daniel SSH -> loopback Console -> CVE-2021-32099 SQLi. From there, preserve two alternatives: (A) existing Matt non-admin Session -> CVE-2020-13851 Events RCE -> Matt Web execution; (B) forged administrator Session -> CVE-2020-7935 File Manager PHP upload -> Matt Web execution. Both converge on normal Matt SSH -> SUID pandora_backup PATH hijack -> Root.
- Existing Matt Session is a non-admin identity: it must be denied File Manager upload but remain capable of the original Events response path. The separate forged administrator Session must be able to access File Manager.
- The administrator password is randomized per instance and stored root-only in /etc/pandora/admin-password; product default admin/pandora must fail. The admin account remains an actual Administrator for the SQLi session-forgery path.
- Matt's Console account is configured as non-admin (profile 2 / Operator Write adaptation). The upstream profile grants Events Write (EW), but denies Pandora Management (PM) and Agent Write (AW). The Events response path requires EW; the File Manager page requires PM and its upload handler requires AW. A forged Administrator Session passes the original check_acl() admin short-circuit for both checks. Public evidence confirms Matt is non-admin but does not establish the exact original profile ID.
- File Manager upload uses the original hidden form fields, checks the uploaded file owner is matt:matt, executes the PHP file over HTTP as Matt, installs a test SSH key through that shell, and verifies the User Flag through a normal SSH session. CI #197 also attempted Root through SUID PATH but reused the Events route's /home/matt/bin/tar; CI #199 tests a fresh /home/matt/filemanager-bin/tar installed through this route's own SSH session.
- The Root Flag must be returned through the fake tar invoked by the normal Matt SSH session; E2E must not read the Root Flag through docker exec or the database.
- File Repository upload is a separate upstream feature (742_FIX_PERL2020 vendor identifier CVE-2020-5844) and remains outside the intended TryToPwn chain.

### CI #191 attempt 2 result

- Docker image build and source/runtime version checks passed.
- Foundation smoke passed: service tree, public/internal VHosts, Pandora Console/database, SNMP, Daniel SSH, loopback VHost, mpm-itk, NoNewPrivs/Seccomp, normal Matt SSH and SUID helper.
- The complete non-admin route passed: SNMP -> Daniel SSH -> tunnel -> Matt Session -> File Manager ACL denial -> CVE-2020-13851 Events RCE as matt:matt -> normal Matt SSH -> User Flag -> SUID PATH -> Root UID 0 -> Root Flag. The job log contains the explicit PASS line.
- Browser acceptance then failed at the default admin/pandora rejection assertion. The test searched the full HTML source for the word logout, which also occurs in unauthenticated page scripts/resources; this was an over-broad assertion, not evidence that default credentials authenticated. The visible login field remained present.
- The assertion has been narrowed to require the login field to remain visible and the rendered body not to contain Pandora FMS Overview. CI #192 did not reach this browser step because the SourceForge archive transfer failed before the image was built. CI #193 built successfully after the download strategy change, but browser acceptance stopped on an animation-sensitive login click. CI #194 validates the form.requestSubmit() correction.

### CI #200 result: Docker ownership-layer optimization passed

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51559947519
- Dockerfile now creates matt/daniel before copying the Console; the Console and User Flag use COPY --chown=matt:matt. Recursive chown over the full Console and Matt home trees was removed; only the runtime-created SSH directory receives explicit ownership.
- New image size: 1,061,697,350 bytes (about 1,012.5 MiB), down 208,214,859 bytes (about 198.6 MiB / 16.4%) from CI #199's 1,269,912,209-byte baseline.
- Full revalidation passed: pinned source versions and SHA-256, foundation smoke, profile 2 AW/EW/PM ACLs, Events -> Matt SSH -> User -> Root, File Manager -> Matt SSH -> User -> its own PATH helper -> Root, and browser default-credential rejection / randomized administrator login / Agent / Event / Report workflows.
- Steady-state resource snapshot: 298.9 MiB and 50 PIDs.
- The optimized image now has independent full-chain CI evidence for both original Web RCE routes. GHCR remains unpublished because the publishing workflow runs only on main pushes; this branch remains lab/htb-pandora.

### CI #199 result

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51556916910
- Job conclusion: success. Official Console/Server archive downloads and SHA-256, Docker build, pinned version checks, foundation smoke and browser acceptance all passed.
- Events route independently passed: non-admin Matt Session -> CVE-2020-13851 Events RCE -> Matt SSH -> User Flag -> Events-specific PATH helper -> SUID Root -> Root Flag.
- File Manager route independently passed: CVE-2021-32099 forged admin Session -> original File Manager upload -> PHP as Matt -> route-specific SSH key -> Matt SSH -> User Flag -> route-specific /home/matt/filemanager-bin/tar -> SUID Root -> Root Flag.
- Before installing the File Manager PATH helper, the test asserted /home/matt/filemanager-bin/tar did not exist. It then created the helper through the File Manager route's own Matt SSH session and invoked pandora_backup with that dedicated directory first in PATH. This no longer depends on the Events route's /home/matt/bin/tar.
- Profile 2 ACL assertions passed: agent_edit=0 (AW denied), event_edit=1 (EW allowed), pandora_management=0 (PM denied).
- Browser acceptance passed: default admin/pandora rejected, randomized administrator login, Agent inventory, Event review and Report inventory workflows.
- Skill mapping: `catalog/web-curriculum.json` now records nine validated skill IDs spanning SQLi auth bypass/UNION, Events command execution, PATH environment manipulation, File Manager Content-Type bypass, credential disclosure, SNMP enumeration and SSH pivot/tunneling. The generated `docs/LAB_SKILL_COVERAGE.md` and `docs/EXISTING_WEB_LAB_INVENTORY.md` were refreshed from the updated catalog.
- Resource snapshot: image 1,269,912,209 bytes; steady-state memory 297.8 MiB; 50 PIDs.
- Both original Web RCE routes now have independent Matt SSH -> User -> Root evidence. The lab image remains unpublished because the lab-images workflow publishes only on a push to main; this work remains on lab/htb-pandora and main was not changed.

### CI #197 result

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51551125154
- Docker build, official version/SHA-256 checks, foundation smoke, browser acceptance and profile 2 ACL-bit assertions all passed.
- The Events route independently passed end-to-end: non-admin Matt Session -> Events RCE -> Matt SSH -> User Flag -> SUID PATH -> Root Flag.
- The File Manager route passed forged admin Session, original upload form, PHP execution as Matt, route-specific SSH-key installation, Matt SSH and User Flag.
- Audit found that the File Manager branch then invoked /home/matt/bin/tar, which had already been installed by the Events branch. Therefore CI #197's File Manager SSH/User evidence is valid, but its Root stage reused the Events route's PATH helper and does not prove an independent File Manager -> Root chain.
- CI #198 was cancelled when the next commit superseded it. CI #199 added a fresh `/home/matt/filemanager-bin/tar`, asserted it did not exist before installation, installed it through the File Manager-derived Matt SSH session, and ran the SUID helper with only that dedicated PATH directory. CI #199 subsequently passed; CI #51603817930 later revalidated both independent routes.

### CI #195 result

- Official Console/Server downloads and SHA-256 checks, Docker build, pinned component checks and foundation smoke all passed.
- The non-admin Matt Events route passed fully: SNMP -> Daniel SSH -> SQLi Matt Session -> File Manager PM denial -> CVE-2020-13851 Events RCE -> Matt Web -> normal Matt SSH -> User Flag -> SUID PATH -> Root UID 0 -> Root Flag.
- The browser administrator route passed its Web phase: product default admin/pandora rejected; root-only random administrator password login succeeded; CVE-2021-32099 UNION forged admin Session succeeded; original File Manager page and upload form were accessible; uploaded PHP executed over HTTP and returned Matt UID.
- The browser test now inspects raw HTML for the CSS-hidden upload form, accepts either upload_file_or_zip or upload_file, and waits for the upload navigation. CI #195 job conclusion is success and the browser step emitted PASS.
- Historical evidence boundary at CI #195: the Events route independently proved SSH -> User -> Root, while the File Manager route had only proved admin SQLi -> original upload -> PHP execution as Matt. This gap was closed by CI #199, which independently established File Manager -> Matt SSH -> User -> Root; CI #51603817930 revalidated the result.
- CI #197 ran the separate File Manager -> Matt SSH -> User branch and passed it, but audit found its Root stage reused the Events branch's `/home/matt/bin/tar`. CI #199 corrected this by installing the inert verifier fixture through the File Manager-derived SSH session into a dedicated `/home/matt/filemanager-bin/tar` path and asserting the path was absent first. CI #199 passed this isolation; profile 2 AW/EW/PM bit assertions passed in CI #197.

### CI #194 result

- Official Console/Server archive downloads, SHA-256 verification, Docker image build, pinned version checks and foundation smoke passed.
- The non-admin Matt route passed again end-to-end: Matt Session -> File Manager ACL denial -> CVE-2020-13851 Events RCE -> Matt Web -> normal SSH -> User Flag -> SUID PATH -> Root Flag.
- Browser acceptance passed rejection of product-default admin/pandora and successfully logged in with the root-only randomized administrator password. It then reached the File Manager page.
- The browser test failed at its File Manager assertion because it searched body.inner_text() for Upload Files. The original File Manager places its upload dialog in CSS-hidden DOM; inner_text() omits that hidden text. This is an observation/assertion bug, not evidence that the administrator was denied access.
- The test now checks the raw DOM HTML and prints URL/title/body/HTML on failure. Its upload-form selector accepts either upstream field name (upload_file_or_zip or upload_file), and upload submission waits for navigation. Commit: e022361ee7a2f8617cd8f777db718bb0e5597507.
- CI #195 passed the corrected DOM assertion, forged admin Session, original File Manager PHP upload and Matt UID execution. CI #197 passed File Manager-derived Matt SSH and User Flag, but its Root step reused the Events PATH helper. CI #199 later passed the route-specific PATH helper.

### CI #193 result

- SourceForge Console and Server archives downloaded successfully using the revised mirror/resume strategy; both expected SHA-256 checks passed. Docker image build and pinned source/runtime version checks passed.
- Foundation smoke passed: service tree, public/internal VHosts, Console/database, SNMP, Daniel SSH, loopback VHost, mpm-itk, NoNewPrivs/Seccomp, normal Matt SSH and SUID helper.
- The non-admin Matt route passed again end-to-end: SQLi Matt Session -> File Manager PM denial -> CVE-2020-13851 Events RCE -> Matt Web execution -> ordinary SSH -> User Flag -> SUID PATH -> Root UID 0 -> Root Flag.
- Browser acceptance failed before submitting the default credentials. Playwright's real mouse click on the login submit control timed out after 30 seconds because the animated element never became stable. The log does not show that default credentials were accepted, and randomized admin login / SQLi admin forgery / File Manager upload were not reached.
- The two animation-sensitive submit clicks were replaced with form.requestSubmit(button) wrapped in expect_navigation. Commit: da7bfa84e0b448eb11aeb5a8e6a19b696f593d5e. CI #194 confirmed the form submission correction, rejected the default password and logged in with the random administrator secret; it then hit an incorrect hidden-DOM File Manager assertion. CI #195 subsequently passed raw HTML detection and PHP upload.
- Historical conclusion at CI #193: the download strategy and Matt Events route were proven again; the administrator File Manager route was still unverified at that point. It was subsequently completed in CI #199.

### CI #192 result

- This run did not reach image startup or any acceptance test. During the Docker source stage, the SourceForge Console 742 download was interrupted; curl reported `curl: (18) transfer closed with 6336589 bytes remaining to read`. This is the same external archive-transfer reliability class as CI #191 attempt 1's HTTP 503.
- CI #191 attempt 2 already proved the image build, foundation smoke, non-admin Matt Events RCE, normal Matt SSH, User Flag, SUID PATH and Root Flag. Its browser acceptance stopped at an over-broad default-login assertion, so the administrator File Manager route remains unverified.
- Dockerfile now uses SourceForge's documented mirror-selection query `use_mirror=netactuate` plus curl resumable downloads (`--continue-at -`), with SHA-256 verification after every successful transfer. The pinned official archives and expected hashes are unchanged.
- CI #193 confirmed the download strategy and image build. At that point the administrator File Manager route remained pending; later CI #199 completed the independent route.

### CI #191 first attempt / retry

- Attempt 1 failed during the Docker source stage because SourceForge returned HTTP 503 while serving the official Pandora Console 7.0NG.742 tarball. The configured retries were exhausted; the image was not built and neither foundation smoke nor the dual-route tests ran.
- Only the failed GitHub Actions job was re-run as attempt 2. The Docker image and foundation tests passed; the Events route passed end-to-end. Browser acceptance failed at an over-broad default-login assertion, so the admin File Manager route remained pending at that historical point; CI #199 later completed it.

### Independent File Manager-to-Root verification (CI #199 passed)

- attack_chain_e2e.sh now exercises the non-admin Matt path first: it asserts Matt is denied the administrator-only File Manager, uses Matt's Events Write permission for CVE-2020-13851, establishes a normal Matt SSH session, reads User Flag, and captures Root Flag from the SUID PATH-hijack output instead of Docker-side temporary files.
- browser_acceptance.py now separately tests the admin path: product default admin/pandora must fail; the random root-only administrator secret must log in; the original CVE-2021-32099 session SQLi must forge a second administrator session; the original File Manager form uploads a harmless PHP marker file and the browser verifies execution as Matt.
- The upload test keeps a .php filename while declaring the multipart MIME type as image/png, matching the vulnerable upload handler's client-provided MIME check. The PHP marker only prints a fixed marker and UID; it does not spawn a shell or execute an OS command.
- The Matt Events route was validated in CI #191 attempt 2, #193, #195 and #197. CI #195 / #197 also validated the administrator SQLi -> File Manager -> Matt PHP -> Matt SSH -> User path. CI #197's File Manager Root stage reused the Events PATH helper; CI #199 then validated a fresh route-specific helper and completed the independent Root stage.

### Latest CI status

- CI #197 completed successfully. It passed Docker build, source SHA-256, foundation smoke, profile 2 AW/EW/PM checks, the complete Events route, and the File Manager route through Matt SSH and User Flag.
- CI #197's File Manager Root step reused /home/matt/bin/tar created by the Events branch, so that run alone did not prove the second Root path. CI #199 corrected this by asserting /home/matt/filemanager-bin/tar was absent, installing it through the File Manager-derived Matt SSH session, and completing the second SUID PATH -> Root Flag check. CI #199 passed; both routes now have independent full-chain evidence.
- CI #198 was cancelled by the newer commit. GHCR remains unpublished because publishing is restricted to the main-branch lab-images workflow; no merge to main was performed.
- CVE-2020-13851 remains a valid supported route alongside the administrator Session + File Manager path. Do not collapse one into the other.
- Root Flag assertions use the SUID helper's normal Matt SSH output, not Docker-side reads.


## 9. Latest vendored-package and full-chain revalidation (2026-12-24)

- Latest run: [Pandora foundation #51603817930](https://github.com/10010100111000/AttackBoxModule/actions/runs/51603817930), commit 8f089f4eb7239e264b1b13b489c70f1546a579c8, conclusion success.
- The official Console 7.0NG.742 PC191218 and Server 7.0NG.742_FIX_PERL2020 Build 200103 archives are committed under labs/pandora/vendor/upstream/; their SHA-256 values are checked before extraction.
- MySQL Community 5.7.42 mysql-client, mysql-community-client and mysql-community-server packages are committed under labs/pandora/vendor/mysql/. Docker verifies their SHA-256 and package versions, then installs them from a BuildKit read-only bind mount. No MySQL APT repository or public keyserver access is required during Docker build.
- The build passed runtime version checks, MySQL readiness, Pandora API, SNMP process table, Daniel SSH, loopback VHost, mpm-itk / seccomp / NoNewPrivs and SSH SUID boundaries.
- Both independent player paths passed from a fresh network client: (1) Matt non-admin Session -> Events RCE -> Matt SSH -> User -> its own PATH helper -> Root; (2) forged admin Session -> original File Manager upload -> Matt Web -> its own SSH key -> Matt SSH -> User -> its own PATH helper -> Root.
- Browser workflows passed default-credential rejection, randomized administrator login, Agent inventory, Event review and Report inventory. Database/password persistence after restart and Flag/Challenge consistency checks passed.
- Image size: 1054653562 bytes; steady-state memory: 298.2 MiB; PIDs: 50. Browser artifact: 17775860822.
- Lab runtime and dual-route full-chain verification are complete on lab/htb-pandora; GHCR publication remains pending because publishing is main-only. No merge or publication was performed.

## 10. Latest branch verification (2026-12-25)

- Runtime acceptance baseline: `lab/htb-pandora` commit `5f0767ed7d7a036d30fdaca784a2798556635df6`. The follow-up documentation-only sync commit is `f0d9d2af65c4d05d8cdb39204e528ad5e97b46f6`; it updates only the Pandora catalog records and this research log, so no new build or E2E run was triggered.
- Latest Foundation run: [CI #51750298269](https://github.com/10010100111000/AttackBoxModule/actions/runs/51750298269), conclusion `success`. The validation step passed release-manifest generation/check, Web/User/Root Flag consistency, both Challenge contracts, shell syntax checks, and the Docker image catalog check.
- Docker build passed the pinned Console 7.0NG.742 PC191218 and Server 7.0NG.742_FIX_PERL2020 Build 200103 checks, MySQL Community 5.7.42 local package SHA-256/version checks, and the 278-package Debian Buster runtime closure comparison.
- Both independent player routes passed from the network-side E2E client: (1) existing non-admin Matt Session -> Events RCE -> normal Matt SSH -> User Flag -> route-specific PATH helper -> SUID Root Flag; (2) forged administrator Session -> original File Manager upload -> PHP as Matt -> route-specific SSH -> User Flag -> independent PATH helper -> SUID Root Flag.
- The same Foundation run passed the browser business suite: product-default admin/pandora rejected; randomized administrator login; Tactical View; Agent inventory/detail; Module inventory/history; SNMP Console; User/Profile management; File Manager browsing and PHP upload; Event list/detail; Report inventory. Database seed, generated credentials, administrator password hash, and the Web Flag event persisted across container restart.
- Dedicated Browser CI [#51750208878](https://github.com/10010100111000/AttackBoxModule/actions/runs/51750208878) also passed on parent commit `7bdc40a6643fc86be69895c03373ce78c517285f`; the subsequent `5f0767e` commit only clarified the Foundation smoke assertion, and the latest Foundation run reran the browser suite on the current head.
- Latest image size: 1,054,653,235 bytes; steady-state memory: 301.3 MiB; PIDs: 51.
- The current head has no `workflow_dispatch` run recorded for the separate `pandora-package-provenance.yml` source-comparison workflow. Runtime build verification already checks the vendored archive/package hashes and versions; the separate package-to-upstream-Git comparison artifact remains an additional provenance check, not a runtime acceptance blocker.
- GHCR remains unpublished by design: image publication is main-only, and this branch has not been merged or published.


## 11. AttackBox runtime compatibility acceptance (2026-12-25)

- Full Foundation CI: [#51801136201](https://github.com/10010100111000/AttackBoxModule/actions/runs/51801136201), conclusion `success`, source commit `c4b318f3edee1a71a770872b321a041242107475`. No subsequent runtime source changes were made.
- Compared against `10010100111000/attackbox` target runtime: Docker creates the target on a dedicated internal Bridge network with resource limits, without `CapAdd`, privileged mode or custom security options. The CI no longer publishes target ports to the host; a separate client network namespace uses private-bridge connections for HTTP, SSH and SNMP.
- Apache `mpm-itk` non-capability mode is enabled. The bootstrap `setuid(0)`/`setgid(0)` calls are permitted before the permanent per-request Matt identity switch. The Web request executes with UID/GID 1000, `NoNewPrivs=1`, seccomp filtering, and cannot execute the SUID backup helper. Ordinary Matt SSH has `NoNewPrivs=0` and can use the expected SUID helper to obtain the Root Flag. This is a process-identity distinction, not a grant of additional container capabilities.
- Both independent player routes passed unchanged: Events response RCE and forged administrator File Manager upload each yield Matt SSH, User Flag and Root Flag. The loopback Console remains unreachable via the public target IP without the intended SSH tunnel.
- Browser acceptance ran inside the isolated target network with Python package dependencies preinstalled at test-image build time. Agent/module inventory and history, tactical view, SNMP Console, user/profile management, File Manager, event details and reports passed. Database, generated password material and Web Flag event survived container restart.
- Pinned 278-package Debian runtime closure, official Pandora/MySQL archive hashes and component version checks passed. Image: 1054709040 bytes; steady-state memory 301.9 MiB; 50 PIDs. Browser evidence artifact: `17854627271`.
- Status: `e2e_passed_pending_merge`. `main` and GHCR are unchanged; this is release-candidate evidence, not a claim that an image has been published.
