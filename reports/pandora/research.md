# Pandora 原版研究与实现映射

## 1. 来源证据

| 结论 | 证据 |
|---|---|
| SNMPv2c 暴露主机、网络、进程及参数 | [0xdf Pandora：SNMP 章节](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| SNMP 进程参数形成 Daniel SSH 初始凭据 | [0xdf Pandora：Daniel SSH 章节](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| Pandora FMS 仅 localhost VHost，运行身份为 Matt | [0xdf Pandora：Apache VHost 章节](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| 目标版本 v7.0NG.742_FIX_PERL2020 | [0xdf Pandora：版本识别](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html) |
| CVE-2021-32099 的真实 SQL 注入与会话解码机制 | [SonarSource 原始代码分析](https://www.sonarsource.com/blog/pandora-fms-742-critical-code-vulnerabilities-explained/) |
| SQL 注入修复的单行上游差异 | [上游修复提交](https://github.com/pandorafms/pandorafms/commit/9f9cc9beda4b77aa96636069c8bac5a63a6aadf1) |
| mpm-itk 使用 seccomp 限制 Web 子进程的 UID/GID 变更；SSH 会话保留正常 SUID 行为 | [0xdf Pandora：Beyond Root](https://0xdf.gitlab.io/2022/05/21/htb-pandora.html)；[mpm-itk `LimitUIDRange` / `LimitGIDRange` 源码说明](https://sources.debian.org/src/mpm-itk/2.4.7-04-1/mpm_itk.c/)；[seccomp UID/GID 系统调用过滤](https://sources.debian.org/src/mpm-itk/2.4.7-04-1/seccomp.c/) |
| CVE-2020-13851 Events `target` 命令注入 | [CoreSecurity 原始漏洞公告](https://www.coresecurity.com/core-labs/advisories/pandora-fms-community-multiple-vulnerabilities)；[Rapid7 Metasploit 模块](https://github.com/rapid7/metasploit-framework/blob/master/modules/exploits/linux/http/pandora_fms_events_exec.rb) |
| Pandora 742 官方历史源码发行目录 | [SourceForge Pandora 742](https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/) |

## 2. 上游源码验证

已读取固定上游 commit 2447514c414d873cfa398f27db76f589926b23d7 中以下文件（未读取任何 README）：

- pandora_console/include/config_process.php：v7.0NG.742，Build PC200122。
- pandora_console/include/chart_generator.php：读取 $_REQUEST['session_id'] 并创建 PandoraFMS User。
- pandora_console/include/lib/User.php：将外部 session id 用作 tsessions_php.id_session 查询值，再将数据库 session data 交给 session_decode()。
- pandora_console/include/db/mysql.php：mysql_db_format_array_where_clause_sql() 对字符串值直接构造 SQL 条件。
- pandora_console/pandoradb.sql 与 pandoradb_data.sql：原版数据库 schema 与默认数据，分别约 160 KB / 1.17 MB。

上游修复 commit 9f9cc9b 在 2020-01-23 将 User.php 的查询值改为 io_safe_input()。固定父 commit 保留漏洞代码，且版本文件标记为 7.0NG.742 / PC200122。

## 3. 预期攻击与权限链

1. 目标 IP 侦察发现 UDP/161、TCP/22、TCP/80。
2. SNMPv2c process table 泄露 host_check 的运行参数；凭据用于 Daniel 的 OpenSSH 登录。
3. 通过 SSH 本地转发访问只监听 loopback 的 Pandora FMS Apache VHost。
4. 使用 CVE-2021-32099 影响的会话查询逻辑取得 Pandora FMS 管理身份。
5. 主路径：在正常 Events 页面发起事件响应请求，保留原版 CVE-2020-13851：`ajax.php` 的 `page=include/ajax/events`、`perform_event_response=10000000`、`response_id=1` 与 `target` 命令字段，取得以 Matt 运行的 Web 执行上下文。原版管理员 File Manager 上传 PHP 是另一条真实可行的 Matt Web 执行路径。
6. Matt Web Shell 中 mpm-itk 采用上游默认 UID/GID 范围（1..UINT_MAX）的 seccomp 过滤，阻止子进程切换到 Root；容器适配使用 mpm-itk 上游 capability 模式，提供 `CAP_SETUID`、`CAP_SETGID`、`CAP_DAC_READ_SEARCH`、`CAP_SYS_NICE`；仅 Apache 主进程设置 `no_new_privs` 以安装 seccomp 过滤器，SSH daemon 不继承该属性。公开 VHost 使用 Apache 默认 www-data，内部 VHost 运行于 Matt。
7. 在 SSH Matt 会话中调用 root-owned pandora_backup，其 system() 使用 PATH 中的 tar，形成 Root 提权。

## 4. 正常业务还原范围

- 公网默认站点：保留原题业务入口、页面导航、正常链接与表单行为。
- Pandora FMS：使用真实上游 Console、原版数据库 schema 和默认 seed，不以自制登录页或静态截图替代。
- 正常页面抽查范围：登录、Dashboard、Agent 列表/详情、Module 数据、Event 列表/详情、Report 列表/查看、SNMP Console、用户/角色管理、File Manager。File Manager 既是正常产品功能，也是原题真实的替代 Web 立足路径；主路径验收仍以 Events CVE-2020-13851 为准。
- DB seed：至少包含多台 Agent、不同状态 Module、历史数据、Event、Report、用户与权限关系；所有导航项必须有真实页面或明确权限状态，不能出现意外 404/500/空白页。
- 不运行多目标主机；所有服务和数据库都在单一容器边界内。

## 5. Challenge 设计草案

- pandora-web：Web Security。独立从初始目标开始；服务发现与内部 VHost 发现是本题入口的一部分。完成 SNMP/SSH 隧道后，验证 Pandora FMS SQLi 会话身份边界并取得 Web Flag。
- pandora：Linux Privilege Escalation。独立从全新目标开始，包含前置 SNMP/SSH/Web 路径，随后从 Matt SSH 会话利用真实 SUID/PATH 边界取得 Root Flag。
- 原机 User/Root 两枚 Flag 保持不变；TTP 在真实 `tevento.evento` 维护记录中增加一枚明确披露的 Web 教学 Flag。综合 Challenge 累计验证 Web、User、Root 三枚 Flag。
- 不创建 Writeup，除非用户后续明确要求。

## 6. 当前实现状态与阻断项

- Package provenance evidence: [hash verification workflow #1](https://github.com/10010100111000/AttackBoxModule/actions/runs/51514376123), artifact `17737903403`; [source comparison workflow #4](https://github.com/10010100111000/AttackBoxModule/actions/runs/51515460520), artifact `17738473724`. The latter contains selected unified diffs and the ordinary-vs-FIX Server file list.
- SourceForge 官方 Console、普通 Server 与 FIX_PERL2020 Server tarball 已由独立 GitHub Actions provenance workflow #1 实际下载并重新计算 SHA-256，三份均匹配官方公布值。artifact 17737903403 保存了校验清单与包内文件列表。当前镜像仍使用固定上游 Git commit 构建；官方包完整性已验证，但 tarball 与 Git 源码树的逐文件一致性仍待比较。
- PHP 7.2.34 / MySQL 5.7.42 运行栈、Apache prefork + mpm-itk、官方 Pandora Console 7.0NG.742 PC191218、官方 Server 7.0NG.742_FIX_PERL2020 PC200103 和 SNMP hrSWRunParameters 已在 CI #178 的真实 Docker 构建与运行中验收；镜像约 1.269 GB，运行内存约 295 MiB。
- 原题定制 host_check 与 pandora_backup 的原始二进制源码未确认；若按公开行为重建，必须显式披露差异。
- 已纳入同一上游 commit 的 Pandora Server 源码，并在镜像构建阶段执行官方 installer；运行时使用真实 server daemon。CI #172 已验证服务启动、数据库注册、服务状态、业务 API 与资源占用。
- 当前 Pandora foundation workflow 已包含镜像构建、服务健康、正常业务、服务边界、SQLi 会话身份证明、Events RCE、File Manager 上传与 PHP 执行、Matt SSH、SUID Root、浏览器业务和容器重启持久性验收。CI #169 首次完整攻击链通过；CI #172 在修复 MySQL 重启残留 PID/Socket 后再次全部通过；CI #174 通过 Session 清理行为修正；CI #175 再次通过主链并独立验证 File Manager 原版上传与 PHP 执行。

## 7. Public original-source and Docker comparison (2026-12-24)

- SourceForge's original 7.0NG.742 directory is dated 2019-12-18 and contains the Console tarball (84.2 MB), Server tarball (8.2 MB), and a 1.6 GB ISO.
- Original Console tarball SHA-256: `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c`.
- Original non-fixed Server tarball SHA-256: `a988b94ada91586752d0be0207f21b0c633f2676b12a28a4ea7dec55b382571d`.
- Separate `742_FIX_PERL2020` Server tarball SHA-256: `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb`. The Perl fix is a Server artifact, not a different Console vulnerability version.
- The Docker build now downloads the official Console 7.0NG.742 PC191218 tarball and Server 7.0NG.742_FIX_PERL2020 PC200103 tarball, verifies both SHA-256 values, and records them in `/opt/pandora-source/source-versions.txt`. Provenance workflow #1 also verified the standard Server tarball as a comparator. CI #178 passed the complete build and attack-chain suite using these official package inputs.
- Public GitHub/Docker Hub searches did not find a verifiable full HTB Pandora machine image or complete original HTB Docker Compose/Dockerfile. Official Pandora FMS Docker build material found during the search targets an older 7.0NG.740 product stack. The 7.0NG.742 Docker Hub result is an Agent image; neither reproduces HTB-specific Daniel/SNMP, loopback VHost, Matt identity boundary, or custom SUID helper.
- Public `0x7377/Hack-The-Box-Machines` Pandora directory contains machine notes and extracted information, not a complete runnable target image. Original `host_check` and `pandora_backup` remain HTB-specific binaries; public Ghidra decompilation is behavioral evidence, not original C source.
- Idan.Lab's public HTB research records 53 rows in `tsessions_php`, including one live Matt session. SonarSource documents the vulnerable `chart_generator.php?session_id` -> `PandoraFMS\\User` -> `tsessions_php` -> `session_decode()` path. CoreLabs' advisory documents CVE-2020-13851 through the original Events AJAX command path.
- First initialization reconstructs the observed 53-row snapshot with per-instance IDs (31 Daniel, 21 NULL, one Matt). The real upstream `load_session.php` deletes all rows with `data IS NULL` when initializing the session handler; ordinary Console requests and Daniel API calls also create runtime sessions. Therefore post-startup tests assert one Matt fixture, at least 31 Daniel fixtures and a total lower bound of 32, not preservation of the original 53-row snapshot or any NULL-row count. This is deliberate original-application behavior, not a byte-for-byte copy of the HTB database.


## 8. File Manager and File Repository alternate RCE paths

Public evidence confirms that the 7.0NG.742 console exposes more than the Events command-response route:

- Versioned vendor references: the official Pandora FMS CVE index lists CVE-2020-7935 (File Manager through 7.42), CVE-2020-8511 (File Repository through 7.42), CVE-2020-5844 (File Repository in 7.0NG.742_FIX_PERL2020), and the later 7.44 findings CVE-2020-13852 (File Manager) / CVE-2020-13855 (File Repository). The CoreLabs 2020-06 advisory covers Events and upload findings and lists 742/743 Virtual Appliance ISOs plus 744 Docker/ISO in its tested package set; do not infer every 7.44 CVE is present in the HTB 742 build from that aggregate list alone.
- Version nuance for Events: CVE-2020-13851 is the CoreLabs Events RCE identifier. Pandora FMS's current vendor CVE index labels that finding as 7.44, while the CoreLabs advisory's tested-package list includes 742/743 Virtual Appliance ISOs as well as the 744 Docker/ISO builds. The HTB 742 reconstruction therefore records the advisory identifier but separately verifies the vulnerable original AJAX handler in its pinned 742 source; the CVE number alone is not used as proof of package identity.
- CoreLabs CORE-2020-0010 describes CVE-2020-13851 in the Events feature. The vulnerable request uses `ajax.php`, `page=include/ajax/events`, `perform_event_response=10000000`, `target`, and `response_id=1`. The advisory's default Apache execution identity is adapted to Matt by this lab's mpm-itk VHost; CI #169 verifies the actual file owner is `matt:matt`.
- Server package comparison: the official FIX_PERL2020 `pandora_server_installer` differs from the Git reference in version/build metadata (official 7.0NG.742_FIX_PERL2020 / 200103 versus Git PC200122); `Core.pm` differs only by whitespace around the fix, `DataServer.pm` and `Tools.pm` match, and `PluginTools.pm` has build metadata/spacing differences. The ordinary 742 Server and FIX_PERL2020 Server tarballs differ in 14 files; the four Perl date-conversion modules use `strftime` in the FIX package. The Docker build now consumes the official FIX_PERL2020 tarball directly.
- Official tarball vs Git reference comparison (commit `2447514c414d873cfa398f27db76f589926b23d7`, PC200122): `User.php`, File Manager page, and `load_session.php` are byte-identical; `chart_generator.php` differs only in a frontend script include; `events.php` differs in severity handling and optional SSH port construction but retains the vulnerable `system()` command path; `functions_filemanager.php` differs in MIME fallback and download-link handling while its upload path remains. The official database schema lacks Git-added `tserver.port` and `tgroup.id_group_map`, and uses integer `tevent_filter.severity`; its data seed differs by one `custom_module_units` row. The build now uses the official tarballs, not this later Git snapshot.
- The original 7.0NG.742 File Manager issue is CVE-2020-7935: Pandora FMS lists it for versions through 7.42 and describes administrator-only PHP upload into an externally reachable directory. CVE-2020-13852 is the later File Manager finding for Pandora FMS 7.44; the CoreLabs advisory lists 742/743 Virtual Appliance ISOs among its tested packages, but that package list alone does not establish that the 7.44 CVE identifier applies to the exact HTB 742 image. Use CVE-2020-7935 as the version-matched identifier for this File Manager path.
- The official 742 Console tarball file list contains no `pandora_console/images/.htaccess`; it does contain the separate attachment access-control file. The current official community deployment script also removes `php_flag engine off` from images and attachment `.htaccess` files if present. CI #178 confirms PHP executes in the reconstructed `images` path.
- The File Manager workflow is the original `index.php?sec=gsetup&sec2=godmode/setup/file_manager` route. It uploads a PHP file into `pandora_console/images`; the file is then directly reachable below `/pandora_console/images/`. The upstream upload handler requires the logged-in user to pass the `AW` ACL check, and the File Manager page requires `PM`; Matt's Administrator profile satisfies both. Public HTB writeups confirm this practical alternative route to the Matt web execution context.
- File Repository is a separate feature and upload handler. Pandora FMS lists CVE-2020-8511 for File Repository PHP uploads through 7.42, and separately lists CVE-2020-5844 for the exact 7.0NG.742_FIX_PERL2020 path at `index.php?sec=godmode/extensions&sec2=extensions/files_repo`. CVE-2020-13855 is the later File Repository finding for 7.44. Do not collapse these issues or apply the 7.44 identifier to the HTB 742 image.
- HTB writeups for Pandora confirm the practical File Manager route: obtain an administrator session, upload a PHP file through Admin Tools -> File Manager, then access it in `pandora_console/images/` to obtain the Matt web execution context.

### Current lab coverage

- Main chain: CVE-2021-32099 session SQLi -> CVE-2020-13851 Events RCE -> normal Matt SSH -> SUID `pandora_backup` PATH hijack. This passed in CI #169 and #172, then passed again in CI #178 after switching to the official Console 742 and Server FIX_PERL2020 tarballs.
- Exact SQLi identity proof: the E2E test verifies that the PHP session cookie returned by `chart_generator.php` maps to a database row whose serialized session data contains `id_usuario=matt`; the cookie row is required to exist exactly once. This proof passed in CI #172, #175 and #178 using the official 742 Console package.
- Container restart: CI #171 exposed a stale MySQL PID/socket startup failure after `docker restart`. Entrypoint now checks whether the PID belongs to a live mysqld process and removes only stale runtime artifacts; CI #172 and #178 passed the full restart/persistence checks.
- File Manager upload is a documented original alternative path (742 vendor identifier CVE-2020-7935; later 7.44 CoreLabs identifier CVE-2020-13852). CI #175 first exercised the real Matt File Manager form; CI #178 revalidated the same upload and PHP execution path using the official Console 742 package. The test submits the original hidden fields, checks `matt:matt` ownership, and verifies PHP execution over HTTP.
- File Repository upload is a separate upstream feature (742_FIX_PERL2020 vendor identifier CVE-2020-5844) and is not currently part of the intended TryToPwn chain or acceptance scope.
