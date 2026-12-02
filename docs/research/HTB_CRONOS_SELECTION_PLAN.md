# HTB Cronos — 下一台新靶机选型与实施门槛

**状态：PR #134 已实现并通过最新四阶段加严 E2E，四 Flag、五 Challenge 共用一个目标镜像；尚未合并或发布。**  
**目标项目：** TryToPwn / AttackBoxModule。  
**来源：** [HTB Cronos](https://www.hackthebox.com/machines/cronos)，Medium / Linux，2017-03-22 发布，2017-05-26 退役。  
**依据：** [0xdf 公开完整分析](https://0xdf.gitlab.io/2020/04/14/htb-cronos.html)，[David Hamann 独立 Writeup](https://davidhamann.de/2020/02/02/htb-writeup-cronos/)，已有 [WEB_MACHINE_CANDIDATE_CATALOG.md](../WEB_MACHINE_CANDIDATE_CATALOG.md) 研究条目。

## 0. 为什么选择

- 基于**真实网络服务**的首次侦察，比仅靠 Web 路径爆破更立体。
- 单机组合 BIND DNS、Apache 多 VHost、PHP/MySQL、系统 ping/traceroute、cron/Linux 权限；无 Chromium、Windows、容器逃逸。
- 原题关键源代码片段已公开：`mysqli_query` 拼接登录 SQL、`exec($command.' '.$host,...)`、root 定时执行 `php /var/www/laravel/artisan schedule:run` 且 artisan 文件由 `www-data` 持有。
- 与现有 Trick 的 DNS 考点有重叠，但进入 Web 后的 SQLi → OS 命令执行 → Cron 写文件提权路径不同。**技能重复不构成排除条件**。
- 统一一个目标实例，按 Lab 粒度追踪服务、Flag、镜像和验收，允许多个 Challenge 复用。

## 1. 单机服务清单（必须使用真实服务）

| 服务 | 入口 | 原题事实 | 复现要求 |
|---|---|---|---|
| ISC BIND DNS | TCP/UDP 53 | 允许 AXFR；PTR 与区域传输泄露 admin VHost | 安装真实 `named`，部署真实 zone；禁止编造 DNS JSON/HTTP 假接口 |
| Apache HTTP | TCP 80 | IP 默认页、Laravel 主页、后台 VHost | 真实 Apache Host 路由。前端是独立重制，不冒充原版完整源码 |
| 后台 PHP/MySQL | admin VHost | `mysqli` 拼接查询导致认证绕过 | 使用真实 PHP `mysqli` 与 MariaDB/MySQL 单目标实例；无需假响应 |
| 网络诊断 | 后台登录后 | 真实 `ping`/`traceroute` 的命令拼接 | 保留服务器端实际工具调用和参数边界，不提供模拟命令执行 API |
| Linux Cron | 容器内部 | root 定时调用可由 `www-data` 修改的 Laravel `artisan` | 使用真实系统 `cron` 和 PHP 脚本；目标 root 是**容器内** root |
| SSH | TCP 22 | 原题侦察存在 OpenSSH | 若只用于真实服务指纹可启动，不能凭空增加 SSH 作为解题必经阶段 |

**技术边界：** 原题 Ubuntu 16.04 / Apache 2.4.18 / BIND 9.10.3-P4 / OpenSSH 7.2p2 / MySQL 5.7。16.04 已停止常规维护。原题是业务逻辑与权限配置问题，不需要故意使用无安全更新的旧包；版本差异须在 README 明示，不能宣称全版本同原题。原版 Laravel 的确切版本及部署方式在编码前查证；不以简化空壳替代必须存在的组件。

## 2. 私有实验域名

不得使用原题 `.htb` 域名。计划使用保留的 `cronos.test`、`admin.cronos.test`、`ns1.cronos.test`，DNS AXFR 和 Apache VHost 均使用相同域名集合。玩家仍从目标 IP 开始，先以反向查询/AXFR 发现子域名，**题目不提前揭示 admin 名称**。在 Challenge 中说明本环境内的 `.test` 主机名需要解析到目标容器地址，例如自行修改 `hosts` 或使用临时 DNS 配置。

**动态容器 IP：** 区域文件内 A/PTR 地址不可写死旧 HTB IP。实际实现必须按容器当前内网地址生成或绑定合适的测试区域；通过 DNS TCP 53 AXFR 和 UDP 53 查询 CI 检测。

## 3. 预案：四枚版本化 Flag / 五道 Challenge

四枚 Flag 是 **TryToPwn 新增考核节点**，不是声称 HTB 原题有四枚。要先保留原题每个步骤，再添加 Flag，不引入假的提权工具或人工解锁。

| Flag | 预期知识点 | 预期放置/验证 |
|---|---|---|
| Flag 01：DNS Discovery | 真实 DNS 侦察和 AXFR | 可放在真实 BIND 区域的 TXT 信息，允许通过 DNS 提前查询，不假称不可绕过 |
| Flag 02：Web Access | 后台 SQLi 登录绕过 | 真实后台会话授权区域的业务信息中读取，数据由 CI 固定生成 |
| Flag 03：Web Execution | 命令注入、www-data 执行身份 | 实际 `www-data` 可读文件；不能强称需要 reverse shell 才能读取 |
| Flag 04：Root | cron 配置和可写脚本权限 | `/root/root.txt`（0600，root），root cron 执行实际修改后的 PHP 脚本 |

一个 `cronos` Lab，分别建立 DNS、SQLi、命令注入、Linux 提权四道专项 Challenge，另有一份综合 Challenge 四个 quiz。若同一 UID 能提前读取多个 Flag，客观记录而不是制造假门槛。

## 4. 实施顺序及验收门槛

1. **实施事实：** Cronos 的独立单靶机代码已经在 PR #134；Conversor 与 Artificial 分别按既有 main / PR 追踪，不复制制作。
2. 从最新 main 创建独立 `lab/htb-cronos` 实现分支，先对 BIND AXFR、Apache Host 选择、真实数据库查询做技术验证；每个服务都要求正常使用。
3. 采用单个 Docker 目标，必要时多进程（BIND / Apache / DB / cron），不得将第二个攻击靶机打包为 CI 产物；保留镜像体积/内存测量。
4. 证明真实命令注入作为 `www-data` 执行；Cron 是真正以 root 运行并执行实际可写的 PHP 文件，不用虚构 SUID 或 `NOPASSWD` 捷径。
5. CI 生成四枚不同静态 Flag，写进镜像原始文件或实际服务数据，同时同步五道 Challenge 的 `quiz.answer`；不运行时随机。
6. 提供 `README.md`、`writeup.md`、健康检查、服务版本、端口和权限检查，至少验证启动、真实功能和 Flag 可取。不要因为 CI 显示镜像成功，就宣称攻击链完整 E2E 通过。
7. **合并前门槛：** 当前版本四 Flag E2E、普通镜像烟测、课程目录检查和资源证据全部通过；Worker 部署由用户自行处理。

## 5. 反面约束

- 不把 `CVE-2018-15133` 当作 Cronos 原题必经路径：0xdf 公开分析明确其不是原题主要利用。
- 不复制 HTB 原始受限镜像与素材。来自公开写法的关键漏洞逻辑可以独立重建，并标明范围与来源。
- 不预先开放不存在的管理后门或设计伪造的 DNS/SQL/命令调用接口。
- 不固定所有机器必须 2 Flag，也不以相同考点判定为重复内容。


## 2026-12-03 实施更新

PR #134 构建 Laravel 10 失败：Composer 安全公告阻止安装过期框架版本。改为 Ubuntu 24.04 / PHP 8.3 / Laravel 13（仍是真实 Laravel Artisan），未关闭 Composer 安全策略；所有漏洞属于原题中实际的 SQL 字符串拼接、命令执行及 writable-artisan 与 root cron 权限配置。最新 13.x 构建和 E2E 仍待 CI 验证。


## 兼容性修正

通用镜像烟测以无网络模式启动目标，`hostname -I` 没有非回环 IPv4。初始化真实 BIND zone 时使用 `127.0.0.1` 作为本机烟测回退；在靶场实际网络中始终使用分配到的容器 IP 并保留 DNS TCP/UDP 53 与 AXFR。没有增加伪 DNS 接口。

## 实际实现与版本差异（2026-12-03）

- PR #134: https://github.com/10010100111000/AttackBoxModule/pull/134
- 真实 Ubuntu 24.04、PHP 8.3、MariaDB、BIND9、OpenSSH，以及 Composer 安装的 Laravel 13 Artisan，不冒充原机 Ubuntu 16.04 或原版 Laravel 版本。
- 实现基于公开原题 SQL 拼接、命令拼接和 root cron 信任边界；使用 .test 实验域名，按运行 IP 生成真实 DNS 区域。
- 四个 Flag 分别位于 BIND TXT、真实 MariaDB 后台会话、/home/noulis/user.txt（由 www-data 读取）和 root 专属 /root/root.txt；没有虚构 SSH 必经阶段。
- 历史完整 E2E 已通过：https://github.com/10010100111000/AttackBoxModule/actions/runs/46963234454
- 新加严的 E2E 要求从正常 ping 工具的 host 参数触发注入，并确认 www-data 不能直接读取 root.txt；最终结论以最新提交的 CI 为准。

- 最终通过记录：https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748238；镜像构建：https://github.com/10010100111000/AttackBoxModule/actions/runs/46963748233。实测镜像 145,685,786 bytes，内存 146.3 MiB，32 PIDs。
