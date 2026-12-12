# Shocker 后审查报告

## 审查范围与实现核查

- Lab：`shocker`
- 首次引入实际实现：commit `034a49ca5f5a3fea8fb439891dfe3bff42c35d32`（2026-11-21 22:02:23 UTC）。
- 当前复审 PR：[#284](https://github.com/10010100111000/AttackBoxModule/pull/284)；复审分支已同步最新 main。
- 目标为真实 Linux Docker 环境，不是用字符串匹配模拟漏洞：
  - Dockerfile 从 GNU 官方站点下载 Bash 4.3 源码，校验固定 SHA-256，并在构建阶段执行 Shellshock 原生行为探针。
  - Apache 加载原生 `mod_cgi`，通过 `ScriptAlias /cgi-bin/` 和 `.sh` handler 执行 `user.sh`。
  - `user.sh` 的 shebang 指向真实的 `/usr/local/bin/bash43`。Apache 以 UID 1001 的 `shelly` 账户运行，CGI 的 `HTTP_USER_AGENT` 由 Apache 按 CGI 规范传递给脚本进程。
  - sudoers 真实规则为 `shelly ALL=(root) NOPASSWD: /usr/bin/perl`。
  - User Flag 位于 `/home/shelly/user.txt`；Root Flag 位于 `/root/root.txt`。0.1.0 Manifest、镜像种子与 Challenge Flag Quiz 答案保持一致；启动脚本验证 Flag 格式、所有者和权限，不在运行时生成或轮换 Flag。
- SSH 服务保留在 TCP/2222，禁用密码认证、键盘交互认证和 root 登录；它不是这三道 Challenge 的利用路径。
- 当前 Lab 版本与原 HTB 机器并非逐字节复制。首页是独立重建；漏洞组件、CGI 行为和 sudo 授权均以当前镜像源码为准。

## Challenge 与玩家 Writeup

| Challenge | 分类 / Tag | 难度 | Guided Questions | Flag 目标 |
|---|---|---:|---:|---|
| Uptime Monitor | Web Security / Command Injection | Easy | 3 | User |
| Maintenance Audit | Linux Privilege Escalation / Sudo、Command Injection | Easy | 5 | Root |
| Shocker | Linux Privilege Escalation / Sudo、Command Injection | Medium | 5 | User + Root |

- 三道 Challenge 都从靶机初始状态开始，均有独立的中文 `writeup.md`。题面没有预先给出目标 IP 之外的枚举结果；服务和 CGI 资源发现仍是学习目标。
- Uptime Monitor 的题解覆盖端口与网站侦察、未链接 CGI 资源发现、正常脚本响应、Shellshock 的 HTTP Header 触发、执行身份确认及 User Flag。
- Maintenance Audit 的题解从初始侦察重新开始，先取得 `shelly` 执行上下文，再解释 sudo 授权规则与 Perl 的实际调用，直接读取 Root Flag；不要求玩家先完成或提交 User Flag。
- Shocker 综合题解在自身文档内覆盖完整 User → Root 路径。已修正 User Flag 后误写“本题到此结束”的矛盾，明确继续执行 sudo 枚举与 Root Flag 阶段。
- Question 均采用可从玩家可见响应或命令结果中发现的精确答案。Maintenance Audit 新增 `/usr/bin/perl` 授权程序路径问题；Uptime Monitor 难度调整为 Easy，与其基础 CGI/Shellshock 路径及目录中的 beginner 难度一致。
- Flag Quiz 标题采用中性且能区分目标的名称，不在题面泄露具体利用 Payload 或 Flag 文件路径。Writeup 中的扫描和命令输出已标明为关键结果摘录，避免把摘录误读为完整终端输出。

## 本轮修订

1. Uptime Monitor 的难度由 Hard 调整为 Easy；Flag Quiz 标题改为 `CGI User Access`。
2. Maintenance Audit 增加客观 Question，要求识别 sudo 授权输出中的程序绝对路径 `/usr/bin/perl`；Flag Quiz 标题改为 `Maintenance Access`。
3. 修正综合 Shocker Writeup 在 User Flag 后错误结束的问题。
4. 三份 Writeup 统一说明关键扫描输出是摘录，删除 User-only Writeup 中与本题无关的 sudoers 手册引用。
5. 扩展独立攻击端：从 HTTP 响应枚举 CGI 目录及候选脚本，发现 `/cgi-bin/user.sh` 后再通过该发现结果触发 Shellshock，不再把 CGI 路径作为攻击脚本的预设输入。
6. 扩展专用 E2E：每道 Challenge 单独启动一个全新目标容器，分别验收 User-only、Root-only 和综合 User + Root 路径。攻击端独立运行，使用非特权 UID。

## 自动化验收

- **Flag / 内容一致性：PASS** — [#48996166745](https://github.com/10010100111000/AttackBoxModule/actions/runs/48996166745)。运行生成器回归测试，检查 0.1.0 Manifest、User/Root 镜像种子及三道 Challenge 的 Flag Quiz 映射。
- **三道 Challenge 独立 E2E：PASS** — [#48996166806](https://github.com/10010100111000/AttackBoxModule/actions/runs/48996166806)，提交 `a0c0a130161b29a408710cffe332421374fb85ce`。
  - Uptime Monitor：在全新实例中通过 HTTP 候选枚举发现 CGI 目录和 `user.sh`，验证正常脚本行为，利用真实 Bash 4.3 Shellshock 以 `shelly` 身份执行，并取回当前实例的精确 User Flag。
  - Maintenance Audit：在另一台全新实例中重复从初始状态发现 CGI，验证 `shelly` 身份及真实 `NOPASSWD: /usr/bin/perl` 规则，不读取或依赖 User Flag，直接取回当前实例的精确 Root Flag。
  - Shocker：在第三台全新实例中完成相同发现和利用，分别取回 User 与 Root 两枚精确 Flag。
- 目标镜像大小：17,181,488 bytes。三次目标运行的内存观测约为 3.68–3.72 MiB、7 PIDs（目标限制 96 MiB）；这些是测试时的瞬时观测值，不代表峰值。
- 三个场景都通过真实 HTTP/CGI 路径触发漏洞，没有通过 `docker exec`、目标文件挂载、数据库直读或目标端 Flag 回显接口取旗。

## 结论

**Shocker 后审查与本轮自动化验收通过。** 三道 Challenge 均有独立初始状态路径、独立玩家 Writeup 和相应的全新实例 E2E；Flag、Manifest、镜像种子与题面答案一致。本轮未修改靶机服务实现、漏洞行为、Flag 值或初始化机制；修改集中在测试、工作流、Challenge、Writeup 和审查记录。

## 参考资料

- 0xdf， [HTB: Shocker](https://0xdf.gitlab.io/2021/05/25/htb-shocker.html)，用于原题路径参考；当前实现细节以本仓库源码为准。
- [GNU Bash 4.3 官方源码归档](https://ftp.gnu.org/gnu/bash/bash-4.3.tar.gz)
- [RFC 3875 §4.1.18 — HTTP_* CGI Meta-Variables](https://datatracker.ietf.org/doc/html/rfc3875#section-4.1.18)
- [NVD — CVE-2014-6271](https://nvd.nist.gov/vuln/detail/CVE-2014-6271)
- [sudoers(5)](https://man7.org/linux/man-pages/man5/sudoers.5.html)
