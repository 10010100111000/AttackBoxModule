# HTB Outbound — 单机靶机选型与制作计划

**状态：** 开发分支 `lab/htb-outbound`；Outbound Lab Acceptance #47417084981 已通过完整玩家侧链。CI 实际验证 Roundcube 远程代码执行、Jacob Session 解密、邮箱访问、SSH 凭据链、User 与 Root Flag，所有阶段逐项 PASS。镜像大小 440,599,247 bytes，启动约 7 秒，测试后内存约 127.4 MiB、42 PIDs。Lab 母稿与四份 Challenge Writeup 已生成；最终仍需通过文档同步 CI 并统一提交 PR。
**来源：** [HTB Outbound](https://www.hackthebox.com/machines/outbound) · [0xdf — HTB Outbound](https://0xdf.gitlab.io/2025/11/15/htb-outbound.html)
**目标：** 一台 Ubuntu 24.04 Linux Docker 靶机；对玩家只暴露 HTTP/80 与 SSH/22。Roundcube、MariaDB、IMAP、SMTP 和 below 在同一容器内；IMAP/SMTP/数据库只监听 loopback。

## 1. 选题理由

Outbound 是一台 Easy Linux 原题，补充 Web Security 与 Linux 提权方向。与 Strutted 的 Java 文件上传链不同，Outbound 覆盖 PHP 对象反序列化、Webmail 会话凭据、邮件协议和 Linux 文件权限。

Bamboo 因 PaperCut 商业软件再分发授权风险暂停；Outbound 使用 Roundcube、MariaDB、Postfix、Dovecot、OpenSSH 与 below 等开源组件。

## 2. 原题证据与版本锁定

| 组件 / 行为 | 原题证据 | 实现决策 |
|---|---|---|
| OS / Web | Ubuntu 24.04；Nginx 1.24.0；PHP-FPM | Ubuntu 24.04 基底；记录构建时实际包版本 |
| Roundcube | 1.6.10；上游已签名 tag commit `96903289b760026e65113a82b37f0a8ac1f62521` | 使用官方 `roundcubemail-1.6.10-complete.tar.gz` 发布包，SHA-256 `03cfac2f494dd99c25c35efb0ad4d333f248e32f25f4204fbc8f2731bfbaf0e4`，并记录已签名 tag 对应 commit `96903289b760026e65113a82b37f0a8ac1f62521` |
| CVE-2025-49113 | 1.6.x 小于 1.6.11 受影响；`program/actions/settings/upload.php` 未验证 `_from`，数据进入 session 后触发 PHP 反序列化 | 必须使用真实 Roundcube 1.6.10 上传、Session 和 `Crypt_GPG_Engine` gadget；不实现伪接口 |
| MariaDB | 原题 MariaDB 10.11.13；数据库 `roundcube` | 使用真实 MariaDB 和上游 `SQL/mysql.initial.sql` |
| Session | Roundcube 的 DB Session 保存序列化变量及加密的 IMAP 密码；`des_key` 为 24 字节 | 通过真实 Roundcube 登录创建 Jacob Session；从数据库读取后用上游 `bin/decrypt.sh` 解密 |
| Mail | 原题 Roundcube 连接 localhost IMAP/143、SMTP/587 | 原题公开复盘未确认具体 MTA/IMAP 守护进程；使用真实 Postfix + Dovecot，记录为兼容重建而非原机版本断言 |
| OpenSSH | Ubuntu 24.04 / OpenSSH 9.6p1 | 真实 sshd；保留 tyler、jacob、mel 三个本地账户 |
| below | 上游 v0.8.0，commit `717fea0ac202f9279ce5f66de2452c2db3791416`；CVE-2025-27591 修复于 0.9.0 | 从固定源码构建真实 below；验证 sudo 调用及日志权限副作用 |

参考：
- [Roundcube 1.6.10 官方 Release](https://github.com/roundcube/roundcubemail/releases/tag/1.6.10)
- [Roundcube CVE-2025-49113 / NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-49113)
- [Roundcube CVE 技术分析](https://www.offsec.com/blog/cve-2025-49113/)
- [below v0.8.0 上游源码](https://github.com/facebookincubator/below/tree/v0.8.0)
- [CVE-2025-27591 / NVD](https://nvd.nist.gov/vuln/detail/CVE-2025-27591)
- [Outbound 原题完整复盘](https://0xdf.gitlab.io/2025/11/15/htb-outbound.html)

## 3. 单容器服务布局

- TCP/80：Nginx → PHP-FPM → 官方 Roundcube Webmail。
- TCP/22：OpenSSH。
- 127.0.0.1:143：Dovecot IMAP。
- 127.0.0.1:587：Postfix SMTP submission。
- 127.0.0.1 MariaDB：Roundcube schema、users 与 session。
- below 0.8.0：真实上游二进制；默认日志目录 `/var/log/below`。

只发布 TCP/80 与 TCP/22。IMAP、SMTP、MariaDB 不对玩家网络发布。不运行第二个目标容器，不使用 privileged、host PID、Docker Socket、宿主机挂载或容器逃逸。

## 4. 攻击阶段与 Flag

按原题真实阶段拆分，并增加两个明确标注的 TryToPwn 教学 Flag；原题 User / Root 目标不变：

1. **Web Security — Roundcube authenticated RCE**
   - 题面提供原题初始 Webmail 凭据：tyler / LhKL1o9Nm3X2。该凭据不用于 SSH。
   - 通过 CVE-2025-49113 的真实上传与 PHP 反序列化机制取得 www-data。
   - Web Flag 是训练扩展，放在 Jacob 真实 Roundcube `identities.signature` 字段；通过 RCE 读取真实应用数据库取得，不新增 Flag API。

2. **Web Security / Network Services — Jacob mailbox**
   - 从真实 MariaDB `session.vars` 记录中定位 Jacob Session，使用配置中的 `des_key` 和 Roundcube 原生 `bin/decrypt.sh` 解密邮箱密码 595mO8DmwGeD。
   - 使用恢复出的邮箱密码 `595mO8DmwGeD` 登录真实 Roundcube，读取 Jacob 收件箱。
   - Mail Flag 是训练扩展，位于一封真实邮件的正文中；同一邮箱还包含原题 SSH 密码线索。不能通过直读 Maildir 或数据库冒充玩家取旗。

3. **Linux Fundamentals — SSH User**
   - 从 Jacob 邮件中恢复原题 SSH 密码，使用真实 OpenSSH 登录。
   - User Flag 位于 `/home/jacob/user.txt`。

4. **Linux Privilege Escalation — below**
   - Jacob 的 sudo 规则允许运行真实 below 0.8.0。
   - below 启动时创建 `/var/log/below` 并设置目录 0777；随后以 root 打开 `error_root.log` 并设置 0666。Jacob 首次运行后可替换该日志为指向 `/etc/passwd` 的符号链接，再次运行触发目标文件权限变化；随后在 `/etc/passwd` 中追加 UID 0 用户（使用 `openssl passwd -1` 生成密码哈希）并切换到该账户。
   - 复现原题的日志符号链接与权限修改边界取得 Root Flag。

每个阶段独立一枚 Flag，共四枚；Flag 的自然存储位置分别为真实身份签名、真实邮件、用户文件和 root-only 文件。Web 与 Mail 两枚为教学扩展，必须在 README / Writeup 中明确，不冒称原题 Flag。

## 5. 普通业务完整性

先实现并验收真实 Roundcube，不只保留漏洞请求：
- 登录、注销、会话与错误密码反馈；
- 收件箱、邮件列表、阅读、文件夹切换与搜索；
- SMTP 发送与 IMAP 收取；
- 用户偏好、个人资料和真实图片上传；
- 邮件附件及持久化；
- 合理错误状态与无死链入口。

Postfix/Dovecot 必须是真实协议服务。不能用硬编码 HTTP 响应、静态邮件 UI 或伪 IMAP/SMTP 端点。普通业务表按玩家可见入口记录实际验证结果。

## 6. 资源、构建与权限

- 多阶段构建：Roundcube 官方完整发布包；below 使用固定 Rust/Clang 构建阶段。
- PHP-FPM、Nginx、MariaDB、Postfix、Dovecot、OpenSSH 与 below 运行时依赖保留在最终镜像；移除编译工具、缓存、apt lists 和文档。
- Roundcube 源码只读；`config.inc.php` root:www-data 0640；`logs` / `temp` 仅由 www-data 写入。
- /opt/outbound/flags 为 root-only；Flag 通过初始化写入真实业务对象或自然文件位置。
- /home/jacob 私有；User Flag root:jacob 0640；Root Flag root:root 0600。
- below sudoers 规则精确复现原题，禁止额外 sudo 权限；只验证日志副作用，不添加额外 capability 来伪造漏洞成功。

## 7. 当前验收状态

- [x] Roundcube 1.6.10 官方发布包、SHA-256 与受影响版本范围已核实。
- [x] below v0.8.0 固定 commit、许可与日志权限问题已核实。
- [x] 原题数据库、Session、账户、邮件凭据链与 User / Root 边界已按公开复盘确认。
- [x] Postfix / Dovecot 兼容邮件后端的真实 Roundcube 登录、SMTP 发送、IMAP 收件箱、搜索和持久化通过业务 CI。
- [x] Roundcube 漏洞利用与 www-data 执行身份通过玩家侧回调验证。
- [x] Jacob Session 密码解密、真实邮箱登录与 Mail Flag 取得通过玩家侧验证。
- [x] 邮件中的独立 SSH 凭据可登录 Jacob，并取得 User Flag。
- [x] below 0.8.0 的玩家侧提权链与 Root Flag 取得通过验证。
- [x] Outbound Lab Acceptance #47417084981 将完整攻击链作为必需 CI 步骤，所有阶段逐项 PASS。
- [x] Lab 母稿、阶段映射和四份 Challenge Writeup 已生成。
- [x] README 与 SOURCE-LOCK 已记录完整验收结果、CI 证据和运行指标。
- [ ] 在 CI 增加 Writeup 生成同步检查并通过最终 CI。
- [ ] 所有验收完成后统一提交一个 PR；在此之前不拆分多个 PR。

CI 证据：[Outbound Lab Acceptance #47417084981](https://github.com/10010100111000/AttackBoxModule/actions/runs/47417084981)。工程检查与玩家侧攻击链分别记录，工程检查不替代玩家取旗。Worker 部署不属于本任务。
