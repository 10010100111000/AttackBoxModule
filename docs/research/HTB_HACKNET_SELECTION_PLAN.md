# HTB HackNet — 选型与单机复现计划

**状态：** 已选为 Perfection 之后的下一台 Lab；工程 Smoke、正常业务、权限边界和重启 CI 已通过；玩家侧完整链路仍待人工逐阶段验证。开发分支 `lab/htb-hacknet`。  
**目标：** 一台 Debian 12 Linux Docker 目标；容器内运行真实 Nginx、Django/Gunicorn、MySQL-compatible 数据库、OpenSSH、cron 与 GPG。  
**主要来源：** [0xdf — HTB HackNet](https://0xdf.gitlab.io/2026/01/17/htb-hacknet.html) · [HTB HackNet](https://www.hackthebox.com/machines/hacknet)

## 1. 选题结论

HackNet 是值得制作的 Medium Linux 单机靶机。它把 Web 模板处理、数据库数据泄露、Linux SSH 凭据、文件缓存反序列化、GPG 私钥口令恢复和历史数据库备份分析串成一条真实攻击链。

它不依赖容器逃逸，也不需要第二台目标主机。各服务可放在同一个 Linux 容器内，数据库仅在 loopback 监听。与现有的 PHP/Ruby/Next.js 靶机相比，Python/Django 与 Pickle 缓存路径提供了不同的学习增量。

## 2. 原题证据与版本边界

| 组件 / 行为 | 公开证据 | 复现决策 |
|---|---|---|
| OS | Debian 12 主机 banner | 使用 Debian 12 base |
| Nginx | 1.22.1 | 使用 Debian 12 Nginx 包并记录实际完整包版本 |
| OpenSSH | 9.2p1 Debian-2+deb12u7 | 使用 Debian 12 OpenSSH；记录实际安装版本与原题观察版本的差异 |
| Gunicorn | 22.0.0 | 固定 Gunicorn 22.0.0 |
| Django | Writeup 未报告精确版本 | 选择一个支持 Python 3.11 与 FileBasedCache 的固定版本；标记为复现兼容性选择，不冒称原题版本 |
| Python | Writeup 未报告精确版本 | Debian 12 Python 3.11 系列；记录实际版本 |
| Database | Django `django.db.backends.mysql`，database `hacknet`，localhost:3306 | 使用真实 MySQL-compatible server；精确原题 Server 版本未知。若使用 MariaDB，明确披露而非声称原题 MariaDB |
| SQLite | `db.sqlite3` 被观察为 0 字节 | 不作为活跃数据库，不用 SQLite 替代 MySQL |
| Cache | Django FileBasedCache，TTL 60 秒，MAX_ENTRIES 1000 | 使用 Django 原生后端与 Python Pickle |
| GPG | RSA 1024 私钥，三个加密 SQL 备份 | 使用真实 GPG keyring、加密和解密，不模拟输出 |

### 源码可用性

截至本轮检索，未找到原始 HackNet Django 项目的完整公开源码仓库。0xdf 的公开分析提供了关键 `likes()` 函数、Django 数据库与缓存配置、服务身份、文件权限及运行结果，但不是完整上游项目。

因此：
- 正常社交网站页面和业务代码按公开行为重建；
- 漏洞机制必须由实际 Django Template Engine、QuerySet、FileBasedCache 和 Python Pickle 实现；
- 自编业务代码不冒充原始上游源码；
- `source-lock.json` 明确区分原题观察值、固定依赖和兼容性偏差。

## 3. 原题攻击链与真实边界

### Web：Django 模板注入与用户数据读取

原题的用户资料编辑允许修改 username。点赞列表处理函数将用户的 username 拼入 HTML 字符串，并将整段字符串交给 Django `engine.from_string()` 编译。模板语法因此被当作模板源码解析；上下文中的 `users` 是 Django QuerySet，可访问 `users.values` 并读取用户记录字段，包括邮箱、用户名和应用密码。

关键事实：
- 这是 Django Template SSTI，不是 Jinja2。
- 模板输入首先是数据库中的 username，执行点在 likes 列表渲染。
- 需要玩家正常注册/登录、编辑资料并让自己的账户出现在目标文章的 likes 列表中。
- 通过账号记录中的邮件地址与用户名关联，识别 Linux SSH 用户 mikey。

### SSH：mikey 初始立足点

通过真实 OpenSSH 以 mikey 身份登录，读取 User Flag。该阶段不需要伪造 Web shell，也不应把 SSTI 直接改造成系统命令执行。

### Linux：FileBasedCache Pickle 反序列化到 sandy

Gunicorn 以 sandy 用户、www-data 主组运行。Sandy 的登录密码按实例随机生成；`.ssh` 为 sandy:www-data 0755，玩家通过缓存反序列化写入自己的 SSH 公钥后使用 OpenSSH 登录。Django `explore` 路由使用 60 秒页面缓存，FileBasedCache 路径为 `/var/tmp/django_cache`。缓存文件权限为 0600，但父目录权限为 0777，且没有 sticky bit。mikey 虽不能直接读写已有缓存文件内容，仍可通过目录权限重命名/替换目录项。应用源码与 settings.py 为 0755/0644，Mikey 可读取原始数据库凭据并连接本机 hacknet 数据库；加密 SQL 备份文件为 0644 且可由 mikey 读取；Sandy 的 home 和 .gnupg 保持私有。随后 Gunicorn 读取缓存文件时，Django 原生 FileBasedCache 会反序列化 Pickle 对象，代码在 sandy 身份执行。

复现必须保留：
- 真正的 Django FileBasedCache；
- 真正的 Python Pickle 序列化/反序列化；
- 目录 0777、缓存文件 0600 的权限组合；
- Gunicorn 运行身份 sandy；
- 页面缓存 TTL 60 秒；
- 缓存清理的短窗口行为。

不得提供测试专用反序列化接口或直接调用 payload 函数来替代缓存读取。

### Root：GPG 与 SQL 备份差异

sandy 的 GPG keyring 中有受口令保护的 RSA 1024 私钥，另有可供离线分析的 armored 私钥导出文件。三个 GPG 加密 SQL 备份由该密钥加密。离线恢复私钥口令后，玩家用真实 GPG 解密备份并比较历史版本，从消息记录中发现 MySQL root 密码。该密码同时可用于 Linux root 的认证。

复现必须：
- 使用真实 GPG 私钥、口令保护与加密备份；
- 使用真实 SQL dump，且备份之间存在可解释的历史数据差异；
- 当前运行数据库中不直接保留 root 密码消息，避免通过普通数据库连接绕过备份分析；
- 不把口令恢复或 SQL diff 伪造成固定回显。

## 4. 目标架构与域名

```
One Debian 12 target container
  TCP/80  Nginx -> Gunicorn 22.0.0 / Django (Unix socket)
  TCP/22  OpenSSH -> mikey / sandy / root
  loopback:3306  MySQL-compatible database (not published)
  local     Django FileBasedCache + GPG keyring + encrypted SQL backups
```

- 对玩家只暴露 HTTP/SSH；数据库仅监听 127.0.0.1。
- 使用 TryToPwn 自有测试域名 `hacknet.trytopwn.test`。题面明确要求将靶机 IP 写入 AttackBox 的 hosts 文件。
- 不使用 `hacknet.htb`，不把数据库端口暴露到玩家网络。
- 不涉及 Worker、VPN、宿主机、容器逃逸或第二个目标实例。

## 5. 初步 Challenge / Flag 边界

保留原题两个 Flag：
- User：`/home/mikey/user.txt`，真实 SSH 用户 mikey 可读。
- Root：`/root/root.txt`，仅 root 可读。

暂定两个 Challenge 共用同一个 Lab 镜像：
1. **Web Security — HackNet Social**：从正常社交网站入口完成 Django SSTI 数据读取并识别 SSH 用户，最终取得 mikey User Flag。
2. **Linux Privilege Escalation — From Mikey to Root**：从已验证的 mikey 前置立足点开始，利用真实缓存反序列化到 sandy，恢复 GPG 私钥口令、解密并比较 SQL 备份，取得 Root Flag；复用 User Flag，不增加 sandy Flag。

Challenge 最终题面与题解在普通业务完成、逐阶段人工验证通过后定稿。完整攻击链不纳入 CI 自动执行。完整攻击链不纳入 CI 自动执行。

## 6. 镜像与资源策略

当前已完成 Docker build 与正常业务 Smoke。最新 CI [#47214821923](https://github.com/10010100111000/AttackBoxModule/actions/runs/47214821923) 实测镜像 392,610,759 bytes（约 374.4 MiB），首次运行 206.3 MiB/30 PIDs，重启后 180.9 MiB/27 PIDs。后续若改动依赖或镜像层，必须以新 CI 结果更新这些数据。
- 使用 Debian 12 slim；
- 使用多阶段构建，把编译工具留在 builder；
- Gunicorn、Django 与 mysqlclient 版本固定；
- 数据库只绑定 loopback；
- 只安装运行所需包，不包含 Hashcat/John、攻击脚本或测试工具；
- 由 CI 输出镜像字节数、重启后的内存/PID、启动时间和健康检查结果。

若精确 MySQL Server 版本始终无法从公开证据确认，则选择真实兼容实现并在 `source-lock.json` 中明确标注差异；不使用 SQLite 或伪数据库。

## 7. 验收边界

- 普通业务：注册、登录、注销、个人资料编辑、探索/搜索帖子、点赞/取消点赞、点赞列表、消息/联系人等实际实现的可见功能；所有导航链接和表单必须有真实行为。
- CI：仅验证 Flag Manifest/Challenge answer 同步、镜像构建、启动/healthcheck、正常业务、文件权限边界、缓存/备份/GPG key 关键路径、重启恢复和资源实测；不在 CI 执行完整攻击链。
- 玩家侧人工验收：从 HTTP 注册/登录、修改 username、点赞和 likes 页面开始，实际验证 Django Template SSTI、mikey SSH、User Flag、真实 FileBasedCache/Pickle 到 sandy、Sandy SSH 公钥登录、GPG 私钥离线口令恢复、SQL 备份差异分析和 Root SSH/Flag。
- 禁止用 docker exec、目标目录挂载、直连目标数据库、直接读取 Flag 文件、测试后门或硬编码 Flag 代替玩家侧路径验证。


## 8. 当前工程验证（2026-12-04）

最新 CI：[GitHub Actions #47200988546](https://github.com/10010100111000/AttackBoxModule/actions/runs/47200988546)，commit `072fc1d917d1c134b541a424f8cc70742d7dc4a2`，结果 PASS。

- 镜像：392,610,759 bytes（约 374.4 MiB）
- 内存：首次 189.5 MiB；重启后 174.4 MiB
- PIDs：首次 30；重启后 27
- 正常业务：注册/登录、资料与真实 ImageField 上传、发帖、搜索、联系人、评论、私信、点赞和 Explore
- 权限：mikey 可读 User Flag、Django 源码/settings、原始应用 DB 凭据和加密 SQL 备份，可连接本机 hacknet DB、可写缓存目录；不能读 root Flag、MariaDB service-root/Linux root/Sandy SSH 凭据、root-only seed 或 Sandy 私钥
- 重启：MariaDB、Django、Nginx、Gunicorn、OpenSSH 均恢复健康

完整玩家攻击链尚未人工逐阶段验证。按项目 CI 规则，不新增完整攻击链 E2E CI；此状态不代表 Lab 已完成或可合并。
