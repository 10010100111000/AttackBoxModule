# Pandora — Source Lock

## 当前完成状态（2026-12-24）

- 核心 Lab：原始完整验收 [CI #51603817930](https://github.com/10010100111000/AttackBoxModule/actions/runs/51603817930) 已通过。最近一次 Foundation #51611710552 的 Docker 构建、Foundation Smoke、Events -> Matt SSH -> User -> Root 与 File Manager -> Matt SSH -> User -> Root 两条独立攻击链均通过；整体 Job 仅因过时的 SNMP 空状态断言失败。后续独立浏览器专项 #51612226424 和 #51613884499 均通过。
- 上游应用包：Pandora Console、FIX_PERL2020 Server、MySQL 5.7.42 三个 `.deb` 均已入库并在构建时校验 SHA-256；Docker 不再从 SourceForge 或 MySQL APT 下载这些应用包。
- 公网入口：PLAY by Panda.TTP 页面已清理通用模板残留，静态资源、站内锚点、邮件链接与离线字体检查由 [public-site CI #51607384337](https://github.com/10010100111000/AttackBoxModule/actions/runs/51607384337) 通过。
- 正常业务验收：[浏览器专项 CI #51613884499](https://github.com/10010100111000/AttackBoxModule/actions/runs/51613884499) 已通过登录、Tactical View、Agent 列表/详情、Module 监控列表及历史详情、SNMP Console、User/Profile 管理、File Manager 页面及目录浏览、Event 列表/详情和 Report inventory。模块列表空白问题已修复（`tagente_modulo.id_modulo` 正确关联 `tmodule.id_module`）。专用 Dashboard 菜单由上游 Enterprise `dashboard_menu` hook 注入，不属于固定 Community 源码快照；本题验收默认 `Pandora FMS Overview`。
- 首次运行 / Update Manager：`initial_wizard=1`、`welcome_state=-1` 完成原版配置与欢迎向导；`autoupdate=0` 关闭在线自动检查；`pandora_uid=OFFLINE` 使用原版“Cancel registration”写入的明确离线状态；管理员 `middlename=-1` 使用原版“Cancel newsletter”选择。两项均是产品原生的明确退出状态，不伪造注册成功，并阻止首次登录时自动弹出 Update Manager 注册和 Newsletter 向导。
- 构建可复现性：PHP 基础镜像使用 digest，Pandora/MySQL 应用包已固定。`apt-packages.lock` 固定了目标镜像最终保留的 278 个 Debian Buster 包及其版本；Docker 构建在清理编译依赖后用 `dpkg-query` 生成实际清单并 `diff -u`，任何包名、架构或版本漂移都会使构建失败。编译用开发包会在生成 PHP 扩展后清理，不属于最终运行时清单。
- 原题差异：`host_check` / `pandora_backup` 是行为级重建；Debian 10 与原题 Ubuntu 20.04 系列存在系统差异；Matt profile 2 是行为级权限适配。
- 发布：GHCR 尚未发布，`catalog/lab-images.json` 继续保持 `unpublished`；没有合并 main。

> 以下 G3.5、CI #191–#200 等章节是迭代历史。历史记录中的 Pending、失败和旧测试前提不代表当前状态；当前状态以上方快照和最新有效 CI 为准。

## 目标身份

- 平台：Hack The Box
- 原题：Pandora
- 系统：Linux
- 平台难度：Easy（参考值，不直接决定 TryToPwn 难度）
- 原题公开资料：0xdf 的 Pandora 技术记录
- 单机边界：一台 Linux 目标；SNMP、SSH、HTTP、数据库和本机服务均属于同一目标，不引入第二台目标主机。

## 已确认的原版事实

| 项目 | 原版证据 | 制作约束 |
|---|---|---|
| 初始网络面 | TCP/22、TCP/80、UDP/161 | 必须从目标 IP 自行侦察；SNMP 是关键入口 |
| SNMP | SNMPv2c，community 为公开默认值；可读 system、network、process MIB | 使用真实 Net-SNMP snmpd，不能用 HTTP 假接口模拟 |
| 初始身份 | SNMP 进程参数暴露 host_check 的账户凭据；host_check 使用 Pandora FMS `api.php?op=get&op2=all_agents` 查询并将 CSV 保存到 Daniel 的 `~/.host_check`，同一凭据可用于 SSH | 必须保留真实 API 调用、API-only 用户、loopback API ACL、Daniel 文件归属及可验证的 SSH 密码登录；不得以 HTTP 首页探测代替 |
| 内部 Web | Apache 的 Pandora VHost 仅对 localhost 可达，ServerName 为原题内部域名 | 必须保持 loopback 访问边界；玩家通过真实 SSH 本地转发访问 |
| Web Console | 官方 Pandora FMS 7.0NG.742 Tarball，Build PC191218，SHA-256 `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c` | 原始发行包保存在 `labs/pandora/vendor/upstream/`；Docker 从仓库复制并校验 SHA-256，不在构建时访问 SourceForge |
| Pandora Server | 官方 7.0NG.742_FIX_PERL2020 Tarball，Build 200103，SHA-256 `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb` | 原始 FIX_PERL2020 发行包保存在 `labs/pandora/vendor/upstream/`；不使用普通 742 Server 包 |
| PHP / DB 兼容线 | Pandora FMS 官方安装资料将 7.0NG 729–758 对应 PHP 7.2；742 时代的数据库使用 MySQL 5.7 兼容线 | 优先固定 PHP 7.2 与 MySQL 5.7；任何兼容替代都必须记录证据和行为差异 |
| Web 漏洞一 | CVE-2021-32099：chart_generator.php 的 session_id 进入 PandoraFMS User session 查询，导致会话身份伪造 | 必须使用漏洞修复前的真实上游代码，不得重写一个同名 SQLi 路由 |
| Web RCE route A | CVE-2020-13851：Pandora FMS Events 响应命令执行 | 使用现有 Matt 非管理员 Session 与其 EW（Events Write）权限；保留原版 AJAX 请求、响应 ID 1 和 target 命令执行路径；HTTP 执行身份为 Matt |
| Web RCE route B | CVE-2020-7935：Pandora FMS 7.0NG.742 File Manager 的管理员 PHP 上传 | 必须保留原版 File Manager 表单、上传校验、`images` 目录与 PHP 执行行为；管理员身份由 CVE-2021-32099 会话 SQLi 获得；HTTP 执行身份为 Matt |
| Web 身份边界 | Apache mpm-itk 的 Pandora VHost 使用 AssignUserID matt matt；公开复盘中的 Matt Session 不是管理员，不能直接使用 File Manager | 必须区分已有 Matt Session 与伪造的 admin Session；File Manager 由 admin 会话访问，但 PHP 文件实际以 Matt 身份执行；并验证 Web 与 SSH 的 SUID/seccomp 行为 |
| Root 边界 | /usr/bin/pandora_backup 为 root-owned SUID，调用 tar 时没有使用绝对路径 | 必须通过 SSH 的 Matt 会话验证 SUID 与 PATH 查找；Apache 子进程不能直接获得相同结果 |

## 上游源码锁定

- 上游仓库：https://github.com/pandorafms/pandorafms
- Git 对照源码 commit：`2447514c414d873cfa398f27db76f589926b23d7`（PC200122）。它是后续 Git 快照，仅用于与官方发行包比较，不再作为 Docker 构建输入。
- 修复提交：9f9cc9beda4b77aa96636069c8bac5a63a6aadf1
- 修复提交日期：2020-01-23
- Perl 2020 Server 修复提交：`70d51413c932a00a30b4de5d1bb26cb8bc3410a3`（2020-01-02，message: `timelocal to strftime`）。它修改 `Core.pm`、`DataServer.pm`、`PluginTools.pm`、`Tools.pm` 四个 Server 文件，将受影响的 `timelocal()` 日期转换替换为 `strftime("%s", ...)`。
- 已通过 GitHub compare 确认 Perl 修复提交是当前固定源码 `2447514c414d873cfa398f27db76f589926b23d7` 的祖先（ahead_by 189，merge base 即修复提交）；四个文件中所有相关修复行与修复提交一致，且当前四文件不再含 `timelocal(` 调用。因此当前固定 Git Server 源码已经包含 Perl 2020 修复，不需要再手工补丁。
- Docker source stage 从 `labs/pandora/vendor/upstream/` 复制官方 Console 742 与 Server FIX_PERL2020 Tarball，先执行 `SHA256SUMS` 校验，再检查 Console build PC191218、Server build 200103、四个 Perl 文件使用 `strftime("%s", ...)` 且不含残留 `timelocal(`。构建阶段不访问 SourceForge。
- 首次入库流程使用 SourceForge 的 `use_mirror=netactuate`、断点续传和最多 5 次重试；下载后必须匹配固定 SHA-256 才允许提交。归档入库后，Docker 构建和常规验收只使用仓库内文件，不再依赖 SourceForge。
- 官方 FIX_PERL2020 Tarball 已下载并通过 SHA-256 复验；现作为原始发行包保存在 `labs/pandora/vendor/upstream/`，Docker 直接使用该文件，不再以 Git Server 源码推断包级一致性。
- 修复差异：pandora_console/include/lib/User.php 将 id_session 查询值改为 io_safe_input($data['phpsessionid'])。
- 官方 Console Tarball 中 `pandora_console/include/config_process.php` 标记为 v7.0NG.742 / PC191218；Docker 运行时版本检查验证该 build 标记。
- 固定源码中的 pandora_console/include/chart_generator.php 将 $_REQUEST['session_id'] 传入 PandoraFMS User；User.php 再将其用于 tsessions_php 查询。
- 固定源码中的 pandora_console/include/db/mysql.php 通过字符串拼接构造 WHERE 条件，确认该参数在修复前没有被安全处理。

官方历史发行包与 Fix Perl 2020：
- 原始 742 发行目录：https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/
- 原始 742 Tarball 目录记录 Console 84.2 MB、Server 8.2 MB，发布时间 2019-12-18；对应文件名为 `pandorafms_console-7.0NG.742.tar.gz` 与 `pandorafms_server-7.0NG.742.tar.gz`。SourceForge 公布的 SHA-256 分别为 Console `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c`、普通 Server `a988b94ada91586752d0be0207f21b0c633f2676b12a28a4ea7dec55b382571d`；这两个文件不能直接标记为 FIX_PERL2020。
- HTB 页面版本标记为 `v7.0NG.742_FIX_PERL2020`；SourceForge 确实另有官方目录：https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742_FIX_PERL2020/，目录时间为 2020-01-03，包含 Debian_Ubuntu、RHEL_CentOS、SUSE、Windows、Tarball 子目录和 1.6 GB 的 `PandoraFMS7.0NG.742_FIX_PERL2020.iso`。
- Pandora FMS 官方社区说明 Perl 2020 修复需要单独更新 Server；社区回复给出的 RPM 名为 `pandorafms_server-7.0NG.742_FIX_PERL2020-1.noarch.rpm`。SourceForge FIX_PERL2020/Tarball 目录提供 `pandorafms_server-7.0NG.742_FIX_PERL2020.tar.gz`，公开 SHA-256 为 `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb`。因此不能把 Perl 修复误认为 Console 代码变化，也不能把原始 742 Server tarball 当成修复包。
- 官方社区同时说明 Server、Console 与数据库 MR 是三个独立组件；迁移数据库时需要匹配并执行对应 MR，不能只替换 Console 或只导入旧版 SQL。
- 官方包与 Git 对照结果：Console 的 `User.php`、File Manager 页面、`load_session.php` 与 Git 快照一致；`chart_generator.php` 差异仅为前端脚本引用；Events AJAX 的 severity/SSH port 处理有差异，但 `system()` 命令执行路径保留；File Manager handler 的 MIME fallback / download link 有差异，上传逻辑保留。数据库 schema 的差异包括 Git 快照额外增加 `tserver.port`、`tgroup.id_group_map`，以及 `tevent_filter.severity` 类型不同；`pandoradb_data.sql` 有一条 `custom_module_units` 数据差异。
- 当前 Docker 构建使用官方 Console PC191218 与 Server FIX_PERL2020 PC200103 Tarball；Git commit `2447514...` 仅保留为比较参考。Server FIX 包与 Git 快照的 Perl 修复逻辑一致（Core.pm 仅空行差异，DataServer.pm / Tools.pm 相同，PluginTools.pm 有 build metadata 差异，installer 版本字段不同）；普通 Server 与 FIX_PERL2020 Server 包之间共有 14 个文件差异。不得退回普通 742 Server Tarball 冒充修复版。

## 必须保留的身份与服务边界

1. 公网 HTTP 默认站点与 Pandora FMS 内部 VHost 必须是两个真实的 Apache 虚拟主机。
2. Pandora VHost 只能通过目标本机 loopback 到达；外部直接访问该 Host 不应绕过 SSH 隧道。
3. Pandora VHost 必须以 Matt 身份运行，并保留 mpm-itk 对 SUID 提权调用的限制。
4. 从 Pandora Web RCE 得到的 Matt Shell 与通过 OpenSSH 登录的 Matt Shell 必须有可验证的行为差异。
5. Root 阶段必须从 SSH Matt 会话触发真实 SUID helper；不得通过容器 root、Docker socket、CAP_SYS_ADMIN、宿主 PID 或测试专用入口完成。

## TTP 域名适配

- 原题域名后缀不直接用于平台；公开站点改为 `panda.ttp`，内部控制台改为 `pandora.panda.ttp`。题面只给必要的初始域名，内部域名仍通过后续侦察发现。

## Events 命令路径范围

- CVE-2020-13851 是 Pandora FMS Events 功能的命令执行漏洞。厂商当前 CVE 索引把该条目标记为 7.44，但 CoreLabs 原始公告的受测包明确包含 7.0NG.742/743 Virtual Appliance ISO；Rapid7 Metasploit 模块也明确列出 742、743、744。0xdf 的 HTB Pandora 复盘实际在目标上使用该路径。因此不能仅凭厂商索引的版本字段排除 742。
- 原版数据库保留 tevent_response ID 1（Ping to host，type command），Events 页面和响应选择器属于正常业务。CVE-2020-13851 可由已有 Matt 非管理员 Session 触发，是原题的一条有效 Web RCE 路线。
- 当前 Lab 同时保留 Events RCE 与管理员 File Manager 两条路线。Events 路线必须使用 Matt Session；File Manager 路线必须先通过 CVE-2021-32099 伪造 admin Session。两条路线都应验证最终 HTTP PHP 执行身份为 Matt。

## File Manager 管理员 Web RCE 路径

- Pandora FMS 7.0NG.742 的原版 File Manager 允许管理员将 PHP 文件上传至可通过 HTTP 访问的 pandora_console/images 目录，并在 Web 上下文中执行；厂商将该版本范围的问题标记为 CVE-2020-7935。
- 该漏洞要求 Administrator 权限。原版 HTB 路径先通过 CVE-2021-32099 伪造 admin PHP Session，再访问 index.php?sec=gsetup&sec2=godmode/setup/file_manager。
- 原机公开复盘还观察到一个 id_usuario=matt 的已有 PHP Session；它与管理员 Session 不同，不能直接获得 File Manager 上传权限。当前重建保留这个 Matt Session，并将 Matt Console 账户设为非管理员。
- 当前重建选择 Pandora Operator (Write) / profile 2 作为 Matt 的非管理员权限配置：官方 profile 定义授予 Events Write（EW），但不授予 Pandora Management（PM），因此可以保留 CVE-2020-13851 Events 路线，同时拒绝 File Manager。公开证据只确认 Matt 不是管理员，没有确认原机精确 profile ID；因此 profile 2 是为复现两条路线而作的权限级别适配，不声称字节级复刻原始角色配置。
- 权限映射有代码与数据库双重依据：原版 `include/ajax/events.php` 的 `perform_event_response` 分支要求 `EW`；原版 `godmode/setup/file_manager.php` 要求 `PM`；官方 profile 数据中 profile 2 的 `event_edit=1` 且 `pandora_management=0`。`foundation_smoke.sh` 对这两个权限位作数据库断言，避免只凭 Profile 名称推断。
- 管理员 admin 账户继续保留真实 Administrator 权限，但初始化时生成实例级随机密码并持久化，避免产品默认 admin/pandora 凭据绕过原题的预认证 SQLi 考点。该随机密码仅供容器内部管理，不进入 SNMP、题面或 CI 日志。
- File Manager 上传后的 PHP 文件由 mpm-itk 以 Matt 身份执行；随后必须通过正常 SSH 登录 Matt，才能利用 SUID pandora_backup 的 PATH 查找行为。

## TTP 教学扩展

- 原 HTB 机器只有 User / Root 两枚原始 Flag。为符合 TryToPwn 综合 Challenge 的 Web / User / Root 累计目标，额外在真实 Pandora FMS `tevento.evento` 事件记录中加入一枚 Web Flag；该字段通过产品正常 Events 页面读取，不改变原漏洞利用链。
- Web Flag 属于 TryToPwn 教学扩展，不声称来自原始 HTB 镜像。

## 容器运行权限要求

- mpm-itk 2.4.7-04 使用上游默认 capability 模式（`EnableCapabilities` 默认开启），并使用默认 UID/GID seccomp 范围（1..UINT_MAX），阻止 Web 子进程通过 setuid/setgid 系统调用切换到 Root。
- 容器运行时需提供 `CAP_SETUID`、`CAP_SETGID`、`CAP_DAC_READ_SEARCH` 与 `CAP_SYS_NICE`，供 mpm-itk 在 Apache worker 切换身份时保留所需能力；不要授予 `CAP_SYS_ADMIN`。
- 容器适配：仅 Apache 主进程通过 `setpriv --no-new-privs` 启动，使 mpm-itk 能在不授予容器 `CAP_SYS_ADMIN` 的情况下安装 seccomp 过滤器。SSH daemon 在 Apache 之前独立启动，不继承该属性；验收必须同时证明 Web `NoNewPrivs=1`、SSH `NoNewPrivs=0`。
- 禁止在 Docker 运行时全局设置 `no-new-privileges`，否则 SSH 会话也无法利用原题 SUID 行为。

## 当前实现基线与原版差异

- 当前 Docker 构建基线：Debian 10 Buster、PHP 7.2.34、Apache 2.4.38、MySQL 5.7.42、OpenSSH 7.9p1、Net-SNMP 5.7.3 与 mpm-itk。
- 原题主机公开指纹为 Ubuntu 20.04 系列、Apache 2.4.41、OpenSSH 8.2p1、Net-SNMP 5.8；当前 Debian 基线不是逐字节复刻原题 OS。
- 选择 Debian 10 的原因是可固定 PHP 7.2 与 MySQL 5.7 的历史兼容栈。该选择只有在 mpm-itk 的 no-new-privileges/SUID 行为、loopback VHost 和 SSH 行为全部通过 G3.5 对照后才可保留。
- 若 Debian mpm-itk 与原题的 SUID/seccomp 行为不一致，必须改用 Ubuntu 20.04 运行基线；不得用自制 seccomp 规则伪装成 mpm-itk。

## 明确披露的重建边界

- 原题 host_check 与 pandora_backup 是目标机定制文件，不属于 Pandora FMS 上游源码。当前分别按公开 Ghidra 反编译和可观察运行行为重建，并明确标注差异；不得宣称它们是原始二进制副本。
- 若无法确认原题的精确发行包与上游 commit 完全相同，必须说明本 Lab 使用的是版本标记一致、漏洞修复前的固定上游源码快照，不冒称原始 tarball 的逐字节复刻。
- 原 HTB 机器只有 User / Root 两枚原始 Flag；TryToPwn 综合 Challenge 明确增加一枚 Web 教学 Flag，存放在真实 Pandora FMS 的 `tevento.evento` 维护记录中。该扩展已由 `flag_consistency.py` 与 `challenge_contract_check.py` 校验，不声称来自原始 HTB 镜像。

## G3.5 历史验收与修正后复盘（2026-12-24）

> 历史说明：CI #178 的旧攻击链证据不再作为当前验收依据；后续 CI #199、#200 及最新 CI #51603817930 已通过两条独立完整攻击链。

历史完整构建提交：`4dcc1209029a29a20287c55bffe941b34077e586`

历史 CI：[Pandora foundation #178](https://github.com/10010100111000/AttackBoxModule/actions/runs/51515941390)

### 历史 CI 仍可复用的证据

| 验收项 | 历史状态 | 证据 / 当前解释 |
|---|---|---|
| 官方发行包源码、版本标记、PHP/DB 兼容性 | PASS | 官方 Console PC191218 + Server FIX_PERL2020 PC200103；Dockerfile 校验包哈希；PHP 7.2.34、MySQL 5.7.42 |
| 官方 7.0NG.742 Console / Server 发行包哈希 | PASS | Provenance workflow #1：三个官方 tarball SHA-256 全部匹配；artifact 17737903403 |
| 正常 Console 页面、Agent、Event、Report 业务 | PASS | CI #195 / #197 browser acceptance：随机管理员登录、Agent inventory、Event review、Report inventory |
| Admin / File Manager 实际上传与 PHP 执行 | PASS（完整路线） | CI #195 / #197 / #199：伪造 admin Session、原版 PHP 上传、Matt UID、独立 SSH、User Flag、专属 PATH helper、SUID Root Flag |
| SNMP process MIB 暴露真实 host_check 参数 | PASS | foundation_smoke.sh |
| Daniel SSH、loopback VHost 隧道、外部访问拒绝 | PASS | foundation_smoke.sh + attack_chain_e2e.sh |
| CVE-2021-32099 SQLi | PASS | CI #195 / #197：原版 chart_generator.php 三列 UNION 伪造 Administrator Session，随后访问 File Manager |
| CVE-2020-13851 Events RCE | 有效的原版替代路线 | CoreLabs 受测包含 742/743；Rapid7 模块列出 742/743/744；0xdf 在 HTB Pandora 上实际演示 |
| mpm-itk 身份、Seccomp、NoNewPrivs 与 SUID 边界 | PASS | Web 上下文失败、普通 SSH Matt 上下文成功 |
| pandora_backup 重建差异、文件权限与 PATH 行为 | PASS（行为级） | 公开 Ghidra 反编译 + 真实 SUID E2E；不是原始二进制副本 |
| Flag Manifest、Seed、Challenge 静态一致性 | PASS | CI #195 / #197：Flag Manifest、User/Root Flag、Challenge frontmatter、Tag、独立 Web Flag 与累计 Flag Quiz 契约检查 |
| Docker 重启后的 MySQL、服务与数据持久性 | PASS | CI #172 / #178；清理失效 MySQL PID/Socket 后重新启动成功 |

### CI #191 Attempt 2 结果（2026-12-24）

- Docker 镜像重新构建成功，source/runtime component version checks 通过。
- foundation smoke 全部通过：tini、双 VHost 暴露边界、Pandora Console/数据库、SNMP、Daniel SSH、loopback VHost、mpm-itk、NoNewPrivs/Seccomp、普通 Matt SSH 和 SUID helper。
- 完整非管理员攻击链全部通过：SNMP -> Daniel SSH -> tunnel -> Matt Session -> File Manager ACL 拒绝 -> CVE-2020-13851 Events RCE（matt:matt）-> 普通 Matt SSH -> User Flag -> SUID PATH -> Root UID 0 -> Root Flag。日志明确输出 PASS。
- Browser acceptance 随后失败于默认 admin/pandora 凭据拒绝断言。测试在页面 HTML 中搜索 `logout` 字符串，但该词存在于未认证页面的脚本/资源内容中；并非证明登录成功。页面上的 `nick` 登录字段仍然可见，说明本次直接断言过宽。
- 历史状态：默认凭据拒绝与随机管理员登录已在后续 CI #199 / #200 以及最新 CI #51603817930 通过；SQLi 管理员 Session、File Manager 上传和 Matt UID 执行也已取得完整运行证据。

### CI #200 结果：镜像 ownership-layer 优化已通过（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51559947519
- Dockerfile 将 matt / daniel 账户创建提前到 Console 复制之前；Pandora Console 与 User Flag 使用 `COPY --chown=matt:matt`。
- 删除对整个 `/var/www/pandora` 和 `/home/matt` 的递归 chown，只对运行时创建的 `/home/matt/.ssh` 显式设置 matt 所有权。原有文件执行身份与 ACL 行为保持不变。
- 新镜像为 1,061,697,350 bytes（约 1,012.5 MiB），相较 CI #199 的 1,269,912,209 bytes 减少 208,214,859 bytes（约 198.6 MiB，16.4%）。
- 完整重新验收通过：官方版本与 SHA-256、foundation smoke、profile 2 AW/EW/PM、Events -> Matt SSH -> User -> Root、File Manager -> Matt SSH -> User -> 独立 PATH helper -> Root、浏览器默认凭据拒绝 / 随机管理员登录 / Agent / Event / Report。
- 稳定态资源：298.9 MiB，50 PIDs。
- 结论：优化后的镜像已取得双路线 full-chain CI 通过证据。GHCR 仍未发布；发布工作流仅在 main push 时运行，当前分支保持 lab/htb-pandora。

### CI #199 结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51556916910
- Job conclusion: success；官方 Console / Server 下载与 SHA-256、Docker 构建、版本锁定、foundation smoke、浏览器业务验收全部通过。
- Events 路线独立完整通过：Matt 非管理员 Session -> CVE-2020-13851 Events RCE -> Matt SSH -> User Flag -> Events 专属 PATH helper -> SUID Root -> Root Flag。
- File Manager 路线独立完整通过：CVE-2021-32099 伪造 admin Session -> 原版 File Manager 上传 -> PHP 以 Matt 身份执行 -> 安装本路线 SSH key -> Matt SSH -> User Flag -> 本路线专属 /home/matt/filemanager-bin/tar -> SUID Root -> Root Flag。
- File Manager 路线在安装 PATH helper 前明确断言 /home/matt/filemanager-bin/tar 不存在；随后经该路线自己的 Matt SSH 会话创建专属 helper，并使用仅包含该目录优先级的 PATH 调用 pandora_backup。该验证不再依赖 Events 路线的 /home/matt/bin/tar。
- Foundation profile 2 ACL 位检查通过：agent_edit=0（AW denied）、event_edit=1（EW allowed）、pandora_management=0（PM denied）。
- 浏览器业务验收通过：默认 admin/pandora 拒绝、随机管理员登录、登录后 Agent / Event / Report 工作流。
- `catalog/web-curriculum.json` 已登记 9 个经 CI #199 验证的技能映射；`docs/LAB_SKILL_COVERAGE.md` 与 `docs/EXISTING_WEB_LAB_INVENTORY.md` 已按当前 catalog 刷新。
- 运行资源记录：镜像 1,269,912,209 bytes；稳定态内存 297.8 MiB；PIDs 50。
- 结论：两条原版 Web RCE 路线均已独立完成 Matt SSH -> User -> Root 验收；CI #199 是当前双路线 full-chain 基线。GHCR 仍未发布，原因是 lab-images 发布工作流只在 main push 时运行；当前分支继续保持 lab/htb-pandora，不合并 main。

### CI #197 结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51551125154
- Docker build、官方版本 / SHA-256、foundation smoke、浏览器验收和 profile 2 ACL 位断言全部通过。
- Events 路线独立完整通过：Matt 非管理员 Session -> Events RCE -> Matt SSH -> User Flag -> SUID PATH -> Root Flag。
- File Manager 路线通过管理员 Session 伪造、原版上传表单、PHP 以 Matt 身份执行、独立 SSH 公钥写入、Matt SSH 登录及 User Flag。
- 复盘发现：该轮 File Manager 分支最终调用的 PATH 为 /home/matt/bin，而该目录中的 tar 已由前面的 Events 分支创建。因此 CI #197 的 File Manager SSH / User 证据有效，但 Root 阶段仍复用了 Events 路线的 helper，不能称为独立 File Manager -> Root 完整验收。
- 修正已提交：File Manager 分支改用专属 `/home/matt/filemanager-bin/tar`，通过自身 SSH 会话安装，并在安装前断言该路径不存在；cleanup 独立清理该目录。CI #199 已验证该修正并通过独立 File Manager -> SSH -> User -> Root 路线。
- 历史状态：CI #199 通过后双路线 `full_chain_e2e` 已完成；后续 CI #51603817930 又验证了 Pandora/MySQL 本地包构建。镜像仍因 main-only 发布门槛而未发布。

### CI #195 结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51550006767
- 官方 Console / Server 下载与 SHA-256、Docker 构建、组件版本检查、Foundation Smoke 全部通过。
- Matt 非管理员 Events 路线完整通过：SNMP -> Daniel SSH -> SQLi Matt Session -> File Manager PM 拒绝 -> CVE-2020-13851 Events RCE -> Matt Web -> 正常 Matt SSH -> User Flag -> SUID PATH -> Root UID 0 -> Root Flag。
- 浏览器管理员路线完整通过 Web 阶段：默认 admin/pandora 被拒绝；root-only 随机管理员密码登录成功；CVE-2021-32099 UNION 伪造管理员 Session 成功；原版 File Manager 页面与上传表单可用；上传 PHP 通过 HTTP 执行并验证为 Matt UID。
- 修正后的浏览器测试通过原始 HTML 检查隐藏上传表单，兼容 upload_file_or_zip / upload_file 字段，并等待上传导航。CI #195 Job conclusion 为 success，浏览器步骤最后输出 PASS。
- 验收边界：Events 路线已经独立跑通 SSH -> User -> Root；File Manager 路线目前已验证到 Matt Web UID，但还没有独立从这条上传路径建立 SSH、读取 User Flag 和取得 Root Flag。不能把 Events 路线的 Root PASS 作为 File Manager 路线后半段的独立证据。
- CI #197 已通过管理员 Session、File Manager 上传、Matt Web、独立 SSH 和 User Flag；随后发现 Root 阶段复用了 Events 分支创建的 `/home/matt/bin/tar`。后续修正使用专属 `/home/matt/filemanager-bin/tar`，并由 CI #199 验证通过。当前 CI #51603817930 再次验证两条路线均使用独立 PATH helper。

### CI #194 结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51549180619
- 官方 Console / Server 下载、SHA-256 校验、Docker 构建、版本检查和 foundation smoke 均通过。
- Matt 非管理员路线再次完整通过：Matt Session -> File Manager ACL 拒绝 -> CVE-2020-13851 Events RCE -> Matt Web -> 正常 SSH -> User Flag -> SUID PATH -> Root Flag。
- Browser acceptance 已通过默认 admin/pandora 凭据拒绝测试，并通过 root-only 随机管理员密码登录 Pandora Console；随后到达 File Manager 页面。
- 浏览器测试在 File Manager 断言处失败：使用 body.inner_text() 搜索 Upload Files，但原版 File Manager 将上传对话框内容放在 CSS 隐藏的 DOM 节点中，inner_text() 不包含隐藏文本。这是测试观察方式错误，不能据此认定管理员权限或 File Manager 页面失败。
- 已改为检查原始 DOM HTML，并在失败时输出 URL、标题、正文和 HTML 诊断；上传表单选择器兼容 upload_file_or_zip / upload_file 两种上游字段；上传提交改为 expect_navigation 等待。修正提交：`e022361ee7a2f8617cd8f777db718bb0e5597507`。
- CI #195 已通过 SQLi 伪造 admin Session、File Manager PHP 上传和 Matt UID 执行；下一步需要从该 Web Shell 独立建立 Matt SSH 并完成 User / Root 验收。

### CI #193 结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51543870941
- SourceForge Console / Server 下载成功，断点续传策略下两个官方压缩包均完成 SHA-256 校验；Docker 镜像构建成功，官方版本标记检查通过。
- Foundation smoke 全部通过：服务树、双 VHost、Console/数据库、SNMP、Daniel SSH、loopback VHost、mpm-itk、NoNewPrivs/Seccomp、正常 Matt SSH 与 SUID helper。
- Matt 非管理员攻击路线再次完整通过：SQLi 获取 Matt Session -> File Manager PM ACL 拒绝 -> CVE-2020-13851 Events RCE -> Matt Web 执行 -> 普通 SSH -> User Flag -> SUID PATH -> Root UID 0 -> Root Flag。
- Browser acceptance 在默认凭据测试提交前失败：Playwright 对登录按钮执行真实鼠标 click 时持续报告元素不稳定（CSS 动画期间），30 秒后超时。日志没有证明默认密码被接受，也没有进入随机管理员登录、SQLi admin Session 或 File Manager 上传测试。
- 已把两次动画敏感的按钮 click 改为 form.requestSubmit(button)，并用 expect_navigation 等待真实表单导航。此修改提交为 da7bfa84e0b448eb11aeb5a8e6a19b696f593d5e，由 CI #194 验证。
- 因此：CI #193 证明下载修复、镜像构建及 Matt Events 路线通过；管理员 File Manager 路线仍未验证。

### CI #192 结果（2026-12-24）

- 本次未进入镜像构建后的任何验收步骤。Docker source stage 从 SourceForge 下载 Console 742 时连接中途关闭，curl 报告 `curl: (18) transfer closed with 6336589 bytes remaining to read`；该失败与 CI #191 attempt 1 的 HTTP 503 属于同一外部发行包传输不稳定问题。
- CI #191 attempt 2 已经证明镜像本身、foundation smoke、Matt 非管理员 Events RCE、正常 Matt SSH、User Flag、SUID PATH 和 Root Flag 均通过；但 browser acceptance 在默认凭据拒绝断言处提前退出，管理员 File Manager 路线尚未执行。
- Dockerfile 已改用 SourceForge 官方支持的镜像选择参数 `use_mirror=netactuate`，并加入基于 `curl --continue-at -` 的断点续传与每次尝试后的 SHA-256 校验。当前官方 Console / Server 文件及其 SHA-256 未变。
- CI #193 已验证新的下载策略并成功构建镜像；File Manager 管理员路线仍待 CI #194 验证。

### CI #191 第一次尝试与重跑状态

- CI #191 attempt 1 在 Docker source stage 下载官方 Pandora Console 742 tarball 时收到 SourceForge HTTP 503，重试后仍失败；构建没有进入容器启动、foundation smoke、Events E2E 或 browser acceptance。因此这次失败不提供任何关于双路线代码正确性的结论。
- 已通过 GitHub Actions 仅重跑失败 job（attempt 2）。重跑完成后，Docker 构建、foundation smoke 与 Matt 非管理员 Events -> SSH -> User -> SUID PATH -> Root 路线全部通过；浏览器管理员路线因默认登录断言过宽而未继续执行，具体记录见上方 CI #191 Attempt 2 结果。

### 下一步：File Manager 路线的独立 SSH / Root E2E

- attack_chain_e2e.sh 已调整为 Matt 非管理员 Session 路线：确认 File Manager 因缺少 PM 权限而拒绝 Matt；再使用其 EW 权限验证 CVE-2020-13851 Events 响应执行；建立普通 Matt SSH，读取 User Flag，并通过 SUID PATH 劫持的标准输出取得 Root Flag，不再从 Docker 内部临时文件读取。
- browser_acceptance.py 已调整为独立验证管理员路线：先断言产品默认 admin/pandora 登录失败；再使用容器内 root-only 随机管理员密码验证正常 UI；随后单独使用 CVE-2021-32099 会话 SQLi 伪造管理员 Session，访问 File Manager，通过原始上传表单上传无害 PHP 标记文件，并验证该文件以 Matt UID 执行。
- File Manager 上传测试保留 .php 文件名，同时将 multipart MIME 标记为 image/png，对应原始上传处理器对客户端 MIME 类型的检查边界；PHP 文件只输出固定标记与有效 UID，不执行系统命令。
- Matt 的 profile 2 / Operator Write 授予 EW（Events Write），但不授予 PM（Pandora Management）或 AW（Agent Write）。因此 Matt 可触发 Events RCE，但 File Manager 页面因缺少 PM 被拒绝，上传处理器也不会授予 Matt AW。管理员 Session 由 `is_user_admin()` 在 `check_acl()` 中直接通过 ACL 检查，故管理员可访问页面并调用上传处理器；上传后的 PHP 仍由 mpm-itk 以 Matt 身份执行。
- 历史状态：CI #191 attempt 2 首先通过 Events 路线；CI #193–#195 逐步修复管理员 File Manager 浏览器断言；CI #199 最终通过独立 File Manager -> Matt SSH -> User -> Root 路线。当前双路线状态以 CI #51603817930 为准。

### CI #180 复核结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51534020658
- 静态镜像目录、Flag Manifest、Challenge 契约检查全部通过。
- Docker 镜像构建、服务健康、数据库连接、Matt 非管理员账户、admin 随机密码及权限、SNMP、Daniel SSH、loopback VHost、mpm-itk Seccomp/NoNewPrivs、正常 Matt SSH 和 SUID helper 检查全部通过。
- 完整攻击链测试仍停在 `[4/7] original File Manager form upload and PHP execution`。当前脚本在步骤 3 取得的是 Matt 非管理员 Session，随后错误地要求该 Session 显示管理员专属的 `Upload Files` 表单。该失败是测试前提不匹配，不是镜像启动或 File Manager 上传器自身的已证实故障。
- 因为该步骤提前退出，后续 Events RCE、Root 路径和 browser acceptance 都没有执行。
- `/usr/bin/phantomjs: not found` 出现在失败后的容器日志输出中；本次流程没有进入 browser acceptance，不能把它归为直接失败原因，也暂不为此安装 PhantomJS。
- CI #180 再次确认：基础运行栈已过 smoke；当前阻断是旧 E2E 没有区分 Matt Session 与管理员 Session。新 E2E 必须保留两条独立路线：Matt -> Events RCE，以及 forged admin -> File Manager -> Matt。

### 本轮修正后的 G3.5 复盘

| 对照项 | 原版证据 | 当前实现位置 | 实际验证方式 | 结论 |
|---|---|---|---|---|
| 初始服务与凭据 | 7Rocky / HHousen：22/tcp、80/tcp、161/udp；SNMP process table 暴露 Daniel 凭据 | Dockerfile、snmpd.conf、host_check、entrypoint.sh | foundation_smoke + 外部 snmpwalk/SSH | 一致；旧 CI #178 已验证 |
| 内部 Console | 原版 Apache localhost VHost、ServerName pandora.panda.htb、AssignUserID matt | apache-pandora.conf、apache-public.conf | Daniel SSH tunnel；外部访问返回 404 | 一致；旧 CI #178 已验证 |
| 默认凭据 | HTB 公开复盘明确默认凭据不可用；产品通用默认值为 admin/pandora | entrypoint.sh 随机化 admin 密码，root-only 持久文件 | CI #51603817930：默认凭据拒绝、随机管理员登录、重启后密码持久性 | PASS |
| Matt / admin 身份 | 7Rocky 观察到 Matt Session，但明确需另行伪造 admin Session；HHousen 同样记录 SQLi 登录管理员 | entrypoint.sh：Matt profile 2 Operator Write；admin 保留真实管理员身份 | CI #197：Matt Session 被 PM 拒绝；admin UNION Session 可访问 File Manager；AW/EW/PM 位断言通过 | 行为级适配已运行验收；原机精确 Matt profile ID 未确认 |
| SQLi 机制 | CVE-2021-32099：chart_generator.php session_id SQLi；UNION 返回三列并伪造 id_usuario|s:5:"admin"; | 官方 Console 7.0NG.742 tarball；attack_chain_e2e / browser_acceptance 使用原路由与序列化值 | CI #195 / #197：管理员 Session 成功访问 File Manager | 原版请求与身份伪造行为已通过运行验收 |
| File Manager RCE | Pandora 官方 CVE 索引：CVE-2020-7935，through 7.42，管理员上传 PHP 到可访问目录；7Rocky / HHousen 复盘实际使用该路径 | 官方 Console File Manager、images 目录、mpm-itk Matt | CI #195 / #197 / #199：原始表单上传、HTTP Matt UID、独立 SSH、User Flag、专属 PATH helper、Root Flag | 独立完整路线已通过 |
| Events RCE | CoreLabs 受测包含 742/743；Rapid7 模块明确支持 742/743/744；0xdf 实际在 HTB Pandora 上演示 | 原版 ajax.php Events 响应处理路径；Matt 的非管理员 Session | CI #191 attempt 2、#193、#195、#197：Matt 身份执行并独立 SSH -> User -> Root | 完整路线已通过重复运行验收 |
| mpm-itk / SUID | 原版 Web shell 与 SSH shell 的 SUID 行为不同；公开 Beyond Root 与 mpm-itk seccomp 源码 | itk.conf、Apache VHost、entrypoint 的 Apache NoNewPrivs 启动方式 | foundation_smoke + SSH Matt 会话 | 一致；旧 CI #178 已验证，当前复用 |
| User / Root | 原版 User 位于 /home/matt；pandora_backup root-owned SUID，调用 PATH 中 tar | flags/user.txt、flags/root.txt、pandora_backup.c、Dockerfile | CI #199：Events 与 File Manager 各自通过 Matt SSH、User Flag、独立 PATH helper、Root UID 0 与 Root Flag | 两条独立路线均已通过 |
| Flag / Challenge | 原机 User/Root；Web 为明确教学扩展 | Manifest、seed.sql、Challenge 两份正文 | flag_consistency.py、challenge_contract_check.py、玩家路径 E2E | 当前静态契约已更新；本轮 CI 重新校验 |

**G3.5 复盘结论：两条原版 Web RCE 路线均已通过独立完整 E2E。** Events 路线通过 Matt 非管理员 Session -> CVE-2020-13851 -> Matt SSH -> User -> SUID PATH -> Root；File Manager 路线通过伪造管理员 Session -> CVE-2020-7935 -> Matt Web -> 本路线 SSH key -> Matt SSH -> User -> 独立 PATH helper -> Root。CI #199 明确断言 File Manager 专属 helper 路径在安装前不存在，避免复用 Events 路线状态。profile 2 / Operator Write 是行为级适配：授予 EW，不授予 PM 或 AW；原机精确 Profile ID 尚未确认。File Manager 页面需要 PM，上传处理器需要 AW；伪造的 Administrator Session 在 `check_acl()` 中通过管理员短路检查。

### CI #179 结果（2026-12-24）

- Run: https://github.com/10010100111000/AttackBoxModule/actions/runs/51522131435
- Commit: `b75790e8df05a85a961d9651e80698a5cf37598c`
- Docker 镜像构建、服务启动、组件版本检查与 foundation smoke 已进入通过阶段；失败发生在旧版 `attack_chain_e2e.sh`。
- 日志停在 `[4/7] original File Manager form upload and PHP execution`。该脚本仍用 Matt 的 Session 访问 File Manager；本轮已把 Matt 改为非管理员，因此旧测试的身份前提已经失效。这是本次失败的直接断点。
- `/usr/bin/phantomjs: not found` 是容器日志中同时出现的 Pandora 图表/报表运行时告警；由于流程在旧 E2E 阶段已退出，浏览器验收步骤没有执行，现有证据不足以把 PhantomJS 缺失判定为 CI 的直接失败原因。
- 当前 browser_acceptance.py 仍是旧版默认登录测试；不能把它描述为已完成默认凭据拒绝和 SQLi 管理员会话验证。
- 因此 CI #179 不构成修正后验收。直接失败原因仍是旧 E2E 用 Matt Session 访问管理员专属 File Manager。下一版 E2E 必须分别验证：Matt Session 可以触发 Events RCE 但不能使用 File Manager；伪造的 admin Session 可以使用 File Manager；两者上传/执行结果均以 Matt 身份运行。之后分别建立正常 Matt SSH 并验证 SUID PATH 提权。

## 官方发行包差异与当前选择

- 已确认 HTB 使用的版本后缀 `FIX_PERL2020` 对应 SourceForge 独立官方发行目录，不是普通 `742` 目录的同一组文件。
- 官方社区将 Perl 2020 修复明确指向 Pandora Server 更新；因此 Console 漏洞代码和 Server Perl 兼容修复必须分别核对。当前 Git Server 源码已通过官方修复提交祖先关系与四个文件的逐行标记验证；仍未证明官方 RPM/Tarball 的包级同一性。
- 当前 Git commit 的 Console Build PC200122 与 2020-01-23 社区记录相符；普通 742 Tarball 则标记为 2019-12-18。当前实现的漏洞行为依据固定 commit 验证，Server Perl 修复的二进制/包级同一性仍列为待证，不以版本字符串代替包哈希。

## 公开复刻与发行包参考

- Official versioned CVE mapping: CVE-2020-7935 is the File Manager PHP upload issue through 7.42; CVE-2020-8511 is the separate File Repository upload issue through 7.42; CVE-2020-5844 is the File Repository issue specifically documented for 7.0NG.742_FIX_PERL2020; CVE-2020-13852 and CVE-2020-13855 are the later 7.44 File Manager and File Repository findings. Source: https://pandorafms.com/en/security/common-vulnerabilities-and-exposures/.
- SourceForge 原始 742 文件目录：https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/
- SourceForge 原始 742 Tarball 目录：https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742/Tarball/
- SourceForge 742_FIX_PERL2020 官方目录：https://sourceforge.net/projects/pandora/files/Pandora%20FMS%207.0NG/742_FIX_PERL2020/
- Pandora FMS 官方社区对 Perl 2020 Server 修复的说明（含 `pandorafms_server-7.0NG.742_FIX_PERL2020-1.noarch.rpm`）：https://pandorafms.com/community/t/4260/no-se-inician-nuevos-modulos-pandora-7/
- Pandora FMS 官方社区关于 Server、Console 与数据库 MR 分别更新的说明：https://pandorafms.com/community/t/4261/error-al-crear-informes/ 
- CVE-2020-5844 对应官方 Fix Perl Server tarball 的公开引用：https://www.exploit-db.com/exploits/50961
- HTB 定制二进制的公开 Ghidra 反编译：https://github.com/mi3aka/mi3aka.github.io/blob/7204a887bee6e4a01c7a6b07b4f85dc3593ad6bc/htb-pandora/index.html
- 本轮公开检索尚未找到可验证的完整 HTB Pandora Docker Compose / Dockerfile 镜像复刻。公开可复用资源包括官方 742 Console tarball、FIX_PERL2020 Server tarball、官方数据库 SQL，以及 HTB 定制程序的公开 Ghidra 反编译记录。Pandora FMS 官方旧 Docker 构建资料针对 7.0NG.740，Docker Hub 的 7.0NG.742 结果是 Agent 镜像，不是 HTB 完整目标机；不得把产品容器或 Writeup 当成完整 HTB 镜像。

## host_check 实际行为

- 上游目标机定制程序的公开反汇编/字符串记录确认：它调用 `/usr/bin/curl` 请求 `pandora_console/include/api.php?op=get&op2=all_agents&return_type=csv&other_mode=url_encode_separator_%7C&user=daniel&pass=...`，将结果重定向到执行用户的 `~/.host_check`。
- 当前重建必须由 Daniel 身份执行该请求；Linux Daniel 密码与 Pandora API-only 用户密码由同一运行时随机值派生，不在镜像、题面或 CI 日志中硬编码。
- 公开 Ghidra 反编译显示，原版 `host_check` 在 API 调用成功后执行 `sleep(0x1B186E)`，约 20.55 天后才输出成功并退出；当前实现保留该长睡眠，使 Net-SNMP process MIB 持续暴露原题所需的 `-u daniel -p ...` 参数。为支持每实例随机密码，当前重建将原二进制中硬编码的 API 凭据改为读取 argv 参数，其余 API URL、CSV 输出位置、消息和成功/失败分支按公开反编译对齐。
- API ACL 仅允许 loopback；Daniel 在 Pandora 数据库中为 `not_login=1` 的 API-only 用户，授予 Operator (Read) 的全组权限；验收必须验证真实 API 返回 Agent、`/home/daniel/.host_check` 文件归属以及相同密码的 SSH 登录。

- 目标机定制二进制没有找到可核验的原始 C 源码；已找到公开 Ghidra 反编译记录：`https://github.com/mi3aka/mi3aka.github.io/blob/7204a887bee6e4a01c7a6b07b4f85dc3593ad6bc/htb-pandora/index.html`。该记录同时包含 `host_check` 和 `pandora_backup` 的主函数反编译。`pandora_backup` 当前实现按该反编译修正为 `getuid()`、`geteuid()`、`setreuid(euid, ruid)`，不再使用此前不准确的 `setreuid(euid, euid)`。

- 容器启动适配：原版 `host_check` 在 API 调用失败时立即退出，成功后才进入约 20.55 天的长睡眠。由于本 Lab 的 Pandora Server 在容器启动时异步启动，entrypoint 必须先以 Daniel 身份等待真实 `all_agents` API 返回预期 Agent，再启动原版 host_check；不得用固定 sleep 时间替代 API readiness。SNMP 验收必须确认后台 host_check 进程持续存在，且不得将带密码的进程参数打印到 CI 日志。

- 原机启动进程树已由公开 HTB 记录确认：SNMP process MIB 同时可见 `/bin/sh -c sleep 30; /bin/bash -c '/usr/bin/host_check -u daniel -p ...'`，原始二进制路径为 `/usr/bin/host_check)。当前容器必须保留该 30 秒 Shell 包装、路径和参数层级；不能只启动一个直接的 host_check 进程。Smoke test 等待 30 秒包装完成后，再验证真实 host_check 和 Shell 包装参数都出现在 SNMP process MIB 中。


## Matt Console identity and PHP session corpus

- Public HTB writeups show one existing Matt session plus multiple Daniel and NULL session rows. Reported live table counts vary across snapshots (for example, 46, 53 and 56), so the exact row count is not an invariant and must not be represented as a fixed original database export.
- The reconstruction creates a real Pandora Console account `matt` as a non-administrator (profile 2 / Operator Write adaptation) and a per-instance random password shared with the Linux `matt` account. Public evidence confirms Matt is not an administrator but does not establish the exact original profile ID. This password is not exposed through SNMP.
- On first database initialization, the reconstruction creates representative fixture rows: 31 Daniel-shaped sessions, 21 NULL rows, and one Matt session. IDs are generated per instance. These counts are a chosen synthetic baseline, not a claim that the original database had exactly 53 rows. Pandora Console requests create runtime sessions; the upstream session handler also deletes NULL rows during initialization. The stable teaching facts are that a Matt session can be observed and that it is not equivalent to an administrator session.
- The Matt session payload uses the original PHP serialization shape: `id_usuario|s:4:"matt";alert_msg|a:0:{}new_chat|b:0;`. The real `chart_generator.php` and `PandoraFMS\\User` code must consume this row. This session is deliberately non-admin and must not expose the File Manager upload form.
- A separate UNION payload forges the serialized administrator session id_usuario|s:5:"admin";; the real chart_generator.php must consume this result and issue the PHP session cookie. No custom SQLi route or synthetic login endpoint is permitted.
- Full-chain acceptance must discover Daniel credentials from SNMP, use Daniel SSH port forwarding to reach the loopback VHost, demonstrate the Matt session lacks File Manager permission, forge an admin session through the original SQLi, upload a PHP shell through the original File Manager, prove its HTTP execution identity is Matt, establish normal Matt SSH, and obtain the Root Flag through SUID PATH lookup.


## 2026-12-24 上游发行包入库策略

- Pandora FMS 的两个实际构建输入固定为仓库内原始发行包：Console 7.0NG.742 / PC191218 与 Server 7.0NG.742_FIX_PERL2020 / Build 200103；MySQL 5.7.42 的 `mysql-community-server`、`mysql-community-client`、`mysql-client` 三个 `.deb` 也固定在仓库内。
- 文件路径、来源 URL、SHA-256 与许可说明见 `labs/pandora/vendor/README.md`；Pandora 归档清单为 `labs/pandora/vendor/upstream/SHA256SUMS`，MySQL 包清单为 `labs/pandora/vendor/mysql/SHA256SUMS`。
- `labs/pandora/vendor/licenses/` 保存 Pandora Console / Server 的 GPLv2 `COPYING` 和 MySQL Community 包内的 copyright / license notice；MySQL APT 仓库签名公钥保存在 `labs/pandora/vendor/keys/mysql-archive.gpg`，指纹为 `BCA43417C3B485DD128EC6D4B7B3B788A8D3785C`。
- `pandora-package-provenance.yml` 负责缺失时从 SourceForge / MySQL APT Repository 首次下载、验证签名元数据与 SHA-256、提取许可证并入库。常规 Docker build 只读取仓库文件；MySQL `.deb` 通过 BuildKit read-only bind mount 安装，不进入最终镜像层。
- 普通 7.0NG.742 Server 归档仅用于历史对照，不是 Docker 构建输入。MySQL 的系统依赖仍由 Debian Buster archive 提供，不把整个 Debian 依赖闭包复制进 Lab 仓库。


## 2026-12-24 完整验收与离线发行包构建结果

- 最新完整 Foundation Run：[https://github.com/10010100111000/AttackBoxModule/actions/runs/51600532788](https://github.com/10010100111000/AttackBoxModule/actions/runs/51600532788)；验收提交：`757b3cc75bf6addfc834f80ad9281d7f642547be`；Job conclusion：success。
- Docker source stage 从 `labs/pandora/vendor/upstream/` 复制两个原始官方发行包，Console SHA-256 `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c`、Server FIX_PERL2020 SHA-256 `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb` 均在构建中通过 `SHA256SUMS` 校验。Pandora Console / Server 构建输入不再从 SourceForge 下载。
- 版本检查通过：Console 7.0NG.742 / PC191218；Server 7.0NG.742_FIX_PERL2020 / Build 200103；PHP 7.2.34、Apache 2.4.38、MySQL 5.7.42、OpenSSH 7.9p1、Net-SNMP 5.7.3 与 mpm-itk。
- Foundation smoke、容器健康、真实 Pandora API、SNMP process table、Daniel SSH、loopback VHost、Matt 非管理员权限、mpm-itk seccomp / NoNewPrivs / SSH SUID 边界全部通过。
- 两条独立攻击链均通过：Matt 非管理员 Session -> CVE-2020-13851 Events RCE -> 普通 Matt SSH -> User Flag -> Events 专属 PATH helper -> SUID Root -> Root Flag；以及 CVE-2021-32099 伪造 admin Session -> 原版 CVE-2020-7935 File Manager 上传 -> Matt Web -> 本路线 SSH -> User Flag -> 独立 File Manager PATH helper -> SUID Root -> Root Flag。
- Browser acceptance 通过：默认 admin/pandora 凭据拒绝、实例随机管理员登录、Agent inventory、Event review、Report inventory；重启后数据库和密码持久性通过。
- 镜像大小 1,061,697,350 bytes；本次稳态内存 291.5 MiB；50 PIDs。上一轮 CI #200 的 298.9 MiB 是另一轮测量值，保留其历史记录，不覆盖历史证据。
- 浏览器验收截图 Artifact：`17774383187`（`pandora-console-foundation-browser`）。
- 结论：当前分支的 Lab 构建、基础运行、两条完整攻击链与浏览器正常业务验收均通过。GHCR 尚未发布，原因是仓库镜像发布工作流限定 main push；本轮没有合并 main，也没有发布镜像。Lab image catalog 应继续标记 `unpublished`，不能把 Foundation PASS 等同于已发布。

## 当前仍需保留的差异披露

- `host_check` 与 `pandora_backup` 是 HTB 目标机定制程序；当前按公开 Ghidra 反编译和可观察行为重建，不声称与原始二进制逐字节相同。
- Matt 的 profile 2 / Operator Write 是为复现 EW 可用、PM/AW 不可用的行为级适配；公开资料只确认原机 Matt 不是管理员，未确认原机精确 profile ID。
- 固定 Git commit `2447514c414d873cfa398f27db76f589926b23d7` 仅用于对照官方历史发行包，不是 Docker 构建输入。Docker 实际使用 PC191218 Console 与 PC200103 FIX_PERL2020 Server 官方 tarball。

## 2026-12-24 MySQL 本地包安装与完整验收

- 最新完整 Foundation Run：[CI #51603817930](https://github.com/10010100111000/AttackBoxModule/actions/runs/51603817930)；验收提交：`8f089f4eb7239e264b1b13b489c70f1546a579c8`；Job conclusion：success。
- Pandora Console / Server 原始官方归档继续从 labs/pandora/vendor/upstream/ 读取并通过 SHA-256、版本标记检查。
- MySQL Community 5.7.42 三个本地 .deb 包在 Docker 构建中通过 SHA-256 与版本校验：
  - mysql-client_5.7.42-1debian10_amd64.deb: cad007f8d24952ded313b7b1badc42e7e00d5747771005d05f227846c93a8907
  - mysql-community-client_5.7.42-1debian10_amd64.deb: 41a9aaa64fbedecb1effeebb857d4f16542817c1c3560110e12e5cebd07ab7a0
  - mysql-community-server_5.7.42-1debian10_amd64.deb: b10deeef3adbf59394e913adb857c83b47b919779de1cb5bb4c1db419f749ba0
- MySQL 安装通过 BuildKit read-only bind mount 读取仓库文件，未把 .deb 写入最终镜像层。Docker build 不再访问 MySQL APT Repository 或 keyserver；Debian Buster archive 仍负责普通 OS / PHP 依赖。
- Foundation smoke、真实 Pandora API、SNMP、Daniel SSH、loopback VHost、mpm-itk / seccomp / NoNewPrivs / SSH SUID 边界全部通过。
- 两条独立攻击链均通过：Matt 非管理员 Session -> Events RCE -> 普通 Matt SSH -> User -> 独立 PATH helper -> Root；伪造 admin Session -> 原版 File Manager 上传 -> Matt Web -> 独立 SSH -> User -> 独立 PATH helper -> Root。
- Browser acceptance 通过默认凭据拒绝、随机管理员登录、Agent / Event / Report 正常业务；数据库和密码重启持久性通过；Flag Manifest、Challenge 契约与 Web Flag 一致性通过。
- 最新镜像大小 1054653562 bytes；稳态内存 298.2 MiB；50 PIDs。浏览器验收 Artifact：17775860822。
- GHCR 仍未发布，因镜像发布工作流限定 main push；没有合并 main，也没有发布镜像。Catalog 继续标记 unpublished。
## 2026-12-24 Package provenance workflow

- Latest provenance workflow: https://github.com/10010100111000/AttackBoxModule/actions/runs/51605118865 — success.
- Artifact 17775459862 (`pandora-official-package-provenance`) records Pandora package comparison, SHA-256 manifests, MySQL package manifest and the MySQL APT signing key.
- The provenance workflow is idempotent: once the archives, MySQL `.deb` files, key and license text exist, a later verification run checks local hashes and the key fingerprint without downloading the packages again.
- The workflow no longer dispatches a duplicate Foundation run; committing vendored package files under `labs/pandora/` naturally triggers `pandora-foundation.yml` through its path filter.
 
## 2026-12-25 AttackBox runtime compatibility acceptance

- Foundation CI [#51801136201](https://github.com/10010100111000/AttackBoxModule/actions/runs/51801136201) passed on commit `c4b318f3edee1a71a770872b321a041242107475` under Docker-default capabilities, no `--cap-add` or `--privileged`, and an internal Docker Bridge with peer-namespace tests rather than published host ports.
- mpm-itk is configured with `EnableCapabilities off`. Apache's root initialization needs UID/GID 0 syscall arguments; after the request-time switch to Matt, Web UID/GID is 1000 with `NoNewPrivs=1` and cannot use the SUID backup helper. Ordinary Matt SSH retains the intended SUID Root path.
- Both independent attack routes, browser business checks, hash/version locks and restart persistence passed. Image: 1054709040 bytes; 301.9 MiB / 50 PIDs.
- GHCR stays unpublished; merge/publish are separate follow-up actions and were not performed.
