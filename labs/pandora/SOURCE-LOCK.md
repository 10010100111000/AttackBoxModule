# Pandora — Source Lock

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
| Web Console | 官方 Pandora FMS 7.0NG.742 Tarball，Build PC191218，SHA-256 `aed9252129e153e60ec421b82d4c7d5e6eadf1b666e2471f38bd84f2cae3e79c` | Docker 构建直接使用官方发行包 |
| Pandora Server | 官方 7.0NG.742_FIX_PERL2020 Tarball，Build 200103，SHA-256 `e043ce647d2c2137b06f8a2c86bd10d4bf534b0b3269fd320f4a19bd562110fb` | 使用官方 Perl 2020 修复版，不再使用普通 742 Server 包 |
| PHP / DB 兼容线 | Pandora FMS 官方安装资料将 7.0NG 729–758 对应 PHP 7.2；742 时代的数据库使用 MySQL 5.7 兼容线 | 优先固定 PHP 7.2 与 MySQL 5.7；任何兼容替代都必须记录证据和行为差异 |
| Web 漏洞一 | CVE-2021-32099：chart_generator.php 的 session_id 进入 PandoraFMS User session 查询，导致会话身份伪造 | 必须使用漏洞修复前的真实上游代码，不得重写一个同名 SQLi 路由 |
| Web 漏洞二 | CVE-2020-13851：Events 的 `ajax.php?page=include/ajax/events` 请求把 `target` 参数传给命令执行路径 | 必须保留原版 `include/ajax/events.php` 代码和原版 `tevent_response` ID 1；不以文件上传代替事件命令执行 |
| Web 身份边界 | Apache mpm-itk 的 Pandora VHost 使用 AssignUserID matt matt | 必须验证真实 mpm-itk 身份隔离及其 SUID/seccomp 限制（重点检查 Web RCE 与 SSH 会话中的 `NoNewPrivs` / SUID 执行结果） |
| Root 边界 | /usr/bin/pandora_backup 为 root-owned SUID，调用 tar 时没有使用绝对路径 | 必须通过 SSH 的 Matt 会话验证 SUID 与 PATH 查找；Apache 子进程不能直接获得相同结果 |

## 上游源码锁定

- 上游仓库：https://github.com/pandorafms/pandorafms
- Git 对照源码 commit：`2447514c414d873cfa398f27db76f589926b23d7`（PC200122）。它是后续 Git 快照，仅用于与官方发行包比较，不再作为 Docker 构建输入。
- 修复提交：9f9cc9beda4b77aa96636069c8bac5a63a6aadf1
- 修复提交日期：2020-01-23
- Perl 2020 Server 修复提交：`70d51413c932a00a30b4de5d1bb26cb8bc3410a3`（2020-01-02，message: `timelocal to strftime`）。它修改 `Core.pm`、`DataServer.pm`、`PluginTools.pm`、`Tools.pm` 四个 Server 文件，将受影响的 `timelocal()` 日期转换替换为 `strftime("%s", ...)`。
- 已通过 GitHub compare 确认 Perl 修复提交是当前固定源码 `2447514c414d873cfa398f27db76f589926b23d7` 的祖先（ahead_by 189，merge base 即修复提交）；四个文件中所有相关修复行与修复提交一致，且当前四文件不再含 `timelocal(` 调用。因此当前固定 Git Server 源码已经包含 Perl 2020 修复，不需要再手工补丁。
- Docker source stage 直接下载并验证官方 Console 742 与 Server FIX_PERL2020 Tarball 的 SHA-256；同时检查 Console build PC191218、Server build 200103、四个 Perl 文件使用 `strftime("%s", ...)` 且不含残留 `timelocal(`。
- 官方 FIX_PERL2020 Tarball 已下载并通过 SHA-256 复验；当前 Docker 镜像直接使用该官方包，不再以 Git Server 源码推断包级一致性。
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

## Events 命令执行链锁定

- 上游文件：`pandora_console/include/ajax/events.php`，固定 commit `2447514c414d873cfa398f27db76f589926b23d7`。
- `perform_event_response=10000000` 分支读取 `target`，读取 `tevent_response` 的 `response_id`，并在 Community 版本路径中将命令交给 `system()`。原版 Metasploit 模块同样使用该请求标记。
- 原版 `pandoradb_data.sql` 提供 `tevent_response` ID `1`（Ping to host，type `command`）；保留该默认数据，不另造一个假的 command handler。
- 正常 Events 页面用于发现/触发事件响应请求；命令执行入口由原版 `ajax.php` 路由处理。
- 这是 TTP 主链的真实第二个漏洞，Web Challenge 只需验证会话登录与 Web Flag；综合 Challenge 继续验证事件命令执行到 Matt。

## 原版 File Manager 替代路径

- Pandora FMS 7.0NG.742 自带管理员 File Manager；管理员可通过原版文件管理工作流上传 PHP 文件并在 Web 上下文中执行。
- 该路径与 Events CVE-2020-13851 一样，最终应落到 mpm-itk 指定的 Matt 用户；保留原版页面、上传校验、目录和执行行为，不新增 TTP 自制上传路由。
- 课程综合 Challenge 以 Events 命令注入作为主路径，File Manager 是原版可行的替代路径，不视为兔子洞。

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

- 原题 host_check 与 pandora_backup 是目标机定制文件，不属于 Pandora FMS 上游源码。若无法取得原始文件，将分别按公开运行行为重建，并在实现记录中标注；不得宣称它们是原始二进制副本。
- 若无法确认原题的精确发行包与上游 commit 完全相同，必须说明本 Lab 使用的是版本标记一致、漏洞修复前的固定上游源码快照，不冒称原始 tarball 的逐字节复刻。
- 原 HTB 机器只有 User / Root 两枚原始 Flag；TryToPwn 综合 Challenge 明确增加一枚 Web 教学 Flag，存放在真实 Pandora FMS 的 `tevento.evento` 维护记录中。该扩展已由 `flag_consistency.py` 与 `challenge_contract_check.py` 校验，不声称来自原始 HTB 镜像。

## G3.5 验收状态（2026-12-24）

<badge>CI #178 PASS</badge>

最新完整验收提交：`4dcc1209029a29a20287c55bffe941b34077e586`

CI：[Pandora foundation #172](https://github.com/10010100111000/AttackBoxModule/actions/runs/51515941390)

| 验收项 | 状态 | 证据 / 限制 |
|---|---|---|
| 官方发行包源码、版本标记、PHP/DB 兼容性 | PASS | 官方 Console PC191218 + Server FIX_PERL2020 PC200103；Dockerfile 校验包哈希，component_versions.sh 校验来源清单；PHP 7.2.34、MySQL 5.7.42 |
| 官方 7.0NG.742 Console / Server 发行包哈希 | PASS | Provenance workflow #1：三个官方 tarball SHA-256 全部匹配；artifact 17737903403 |
| Console 登录、Agent、Event、Report 业务流程 | PASS | browser_acceptance.py |
| Admin / File Manager 实际上传与 PHP 执行 | PASS | CI #175：Matt 会话访问原版页面、解析实际表单隐藏字段、上传 PHP 探针、验证 images 路径与 matt:matt 属主，并通过 HTTP 执行 |
| SNMP process MIB 暴露真实 host_check 参数 | PASS | foundation_smoke.sh |
| Daniel SSH、loopback VHost 隧道、外部访问拒绝 | PASS | foundation_smoke.sh + attack_chain_e2e.sh |
| CVE-2021-32099 SQLi 与 Matt Session 身份 | PASS | E2E 检查返回 PHPSESSID 对应的数据库行，并验证序列化身份为 Matt |
| CVE-2020-13851 Events RCE | PASS | 原版 AJAX 路径执行，产物属主为 matt:matt |
| mpm-itk 身份、Seccomp、NoNewPrivs 与 SUID 边界 | PASS | Web 上下文失败、普通 SSH Matt 上下文成功 |
| pandora_backup 重建差异、文件权限与 PATH 行为 | PASS（行为级） | 公开 Ghidra 反编译 + 真实 SUID E2E；不是原始二进制副本 |
| User / Root Flag、Manifest、Seed、Challenge 一致性 | PASS | flag_consistency.py、challenge_contract_check.py、foundation_smoke.sh |
| Docker 重启后的 MySQL、服务与数据持久性 | PASS | CI #172 / #178；清理失效 MySQL PID/Socket 后重新启动成功 |
| PHP Session 空记录清理行为 | PASS | CI #174：遵循上游 `load_session.php` 删除 `data IS NULL` 的行为，验证 Matt 与 Daniel 持久基准记录 |

### G3.5 结论

- 主攻击链已具备完整 E2E 证据：SNMP → Daniel SSH → loopback Console → CVE-2021-32099 → Matt Session → CVE-2020-13851 → Matt SSH → SUID PATH → Root Flag。
- CI #169 首次跑通主链；CI #171 发现容器重启后的 MySQL 残留 PID/Socket 问题；CI #172 修复后重新通过主链、浏览器业务与重启持久性验收；CI #178 切换官方 Console / FIX_PERL2020 Server Tarball 后再次通过。
- CI #173 没有进入攻击链阶段：基础 Smoke Test 把初始 53 条 Session 快照错误地当成应用启动后的持久行数。上游 `load_session.php` 会主动删除 `data IS NULL` 的空会话；当前测试已改为检查持久的 Matt / Daniel 基准记录，不再要求空会话保留。CI #174 已通过修正后的 Session 验收。
- File Manager 是原版可用的替代 Web RCE 路径；CI #175 已独立验证原版表单上传、文件属主 matt:matt 与 PHP HTTP 执行。它是替代路径，不替代 Events 主链。
- File Repository 是另一个独立功能；当前不属于 TryToPwn 主链验收范围。
- 官方 SourceForge Console、普通 Server 与 FIX_PERL2020 Server 三个 tarball 已由独立 provenance workflow 实际下载并重新计算 SHA-256，三份均匹配官方公布值；Dockerfile 现直接使用 Console PC191218 与 Server FIX_PERL2020 PC200103，并在构建时再次校验哈希。
- 因此：CI #178 证明基础镜像、官方发行包构建、主攻击链、File Manager 替代路径、浏览器业务与 Docker 重启持久性验收通过。Git 快照与官方 tarball 的差异已分类；HTB 定制 host_check / pandora_backup 的原始二进制字节级一致性仍未证明。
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

- Public HTB research reports 53 rows in `tsessions_php`, including one live Matt session; the remaining observed rows are Daniel sessions or NULL session data. This is an observation of the original target, not an export of its database.
- The reconstruction creates a real Pandora Console account `matt` with administrator privileges (profile 5) and a per-instance random password shared with the Linux `matt` account. This password is not exposed through SNMP.
- On first database initialization, the reconstruction creates 53 fixture rows: 31 Daniel-shaped sessions, 21 NULL rows, and one live Matt session. IDs are generated per instance. Pandora Console health checks and unauthenticated page visits create runtime PHP sessions, while Daniel API calls create additional Daniel-shaped sessions. The live table is expected to contain at least 53 rows; Daniel and NULL counts may exceed their fixture baselines. This is an explicit behavioral reconstruction, not a claim that original IDs or stale-row distribution were copied.
- The Matt session payload uses the original PHP serialization shape: `id_usuario|s:4:"matt";alert_msg|a:0:{}new_chat|b:0;`. The real `chart_generator.php` and `PandoraFMS\\User` code must consume this row; no custom SQLi route or synthetic login endpoint is permitted.
- Full-chain acceptance must discover Daniel's password from the SNMP process table, use Daniel SSH port forwarding to reach the loopback VHost, exercise the vulnerable `session_id` lookup to assume Matt, invoke the original Events AJAX command path as Matt, establish a normal Matt SSH session, and prove SUID PATH lookup reads the Root Flag.
