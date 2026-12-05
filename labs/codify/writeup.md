# HTB Codify — 官方题解母稿

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 原题与运行环境

Codify 是一台 HTB Linux / Easy 靶机。TryToPwn 使用单个 Linux Docker 目标重建其主要攻击链，入口域名为 `codify.test`。请先将域名映射到靶机 IP。

主要服务：

- TCP/80：Apache 反向代理，提供 JavaScript Playground。
- TCP/3000：直接访问 Express 编辑器。
- TCP/22：OpenSSH。
- MariaDB 仅在容器内部提供数据库服务，不向宿主机发布 TCP/3306。

先进行常规服务枚举：

~~~sh
nmap -sC -sV -p22,80,3000 codify.test
~~~

浏览器访问首页，检查 About、Limitations 和 Editor 页面。编辑器支持有限的 Node.js 内置模块，并通过 vm2 执行提交的 JavaScript。About 页面显示 vm2 版本为 3.9.16。这个版本处于真实漏洞影响范围内；不要把它误认为普通 Node.js 命令注入或 Docker 容器逃逸。

原题公开页面包括 Home、About、Limitations 和 Editor。TryToPwn 额外提供 Examples 与 Support 两个辅助浏览页面，它们是本项目补充内容，不是原题页面的声称复刻。

Contact 应用没有作为独立 Web 服务运行，但其源码和 SQLite 数据库文件留在目标文件系统中。后续需要从获得的低权限执行上下文中检查该文件，而不是寻找一个不存在的 Contact 登录站点。

## 参考资料

- [HTB Codify](https://www.hackthebox.com/machines/codify)
- [0xdf — HTB Codify](https://0xdf.gitlab.io/2024/04/06/htb-codify.html)
- [vm2 GHSA-ch3r-j5x3-6q2m / CVE-2023-30547](https://github.com/patriksimek/vm2/security/advisories/GHSA-ch3r-j5x3-6q2m)
- [vm2 3.9.16 vulnerable release](https://github.com/patriksimek/vm2/tree/3.9.16)
- [vm2 3.9.17 fixed release](https://github.com/patriksimek/vm2/tree/3.9.17)

## 攻击链概览

~~~text
JavaScript Playground
  -> vm2 3.9.16 sandbox escape
  -> svc
  -> Contact SQLite bcrypt hash
  -> offline Hashcat recovery
  -> SSH joshua / User Flag
  -> sudo mysql-backup.sh
  -> Bash glob comparison + mysql process argument
  -> credential reuse
  -> root / Root Flag
~~~

本靶机保留两枚主要 Flag：普通用户 joshua 的 User Flag，以及系统 root 的 Root Flag。中间的 svc 身份是 Web 沙箱逃逸后的低权限执行上下文，不额外添加人为 Flag。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第一阶段：vm2 沙箱逃逸、SQLite 凭据发现与 User Flag

### 确认漏洞边界

在 About 页面确认应用使用 vm2 3.9.16。该版本受到 CVE-2023-30547 影响：异常对象清理过程中的问题可以让攻击者越过 vm2 沙箱边界，在宿主 Node.js 进程上下文中执行代码。

使用公开上游 PoC 的 vm2 3.9.16 利用方式，按编辑器的输入格式调整命令。首先执行身份确认，验证执行上下文为低权限 `svc`。不要把这一步误写成 Docker 容器逃逸；获得的是目标容器内部的普通服务账户执行能力。

### 检查 Contact SQLite 数据库

枚举 `svc` 可访问的应用文件，定位原题遗留的 Contact 应用目录和数据库：

~~~sh
ls -la /var/www/contact
sqlite3 /var/www/contact/tickets.db '.tables'
sqlite3 /var/www/contact/tickets.db "SELECT username, password FROM users;"
~~~

数据库中的 Joshua 记录保存 bcrypt 密码哈希。该应用本身没有作为独立的 HTTP 服务运行，因此直接访问一个假想的 Contact Web 登录页面不是预期路径。

### 离线恢复 SSH 凭据

将取得的 bcrypt 哈希保存到攻击端文件，使用 Hashcat bcrypt 模式进行离线字典恢复：

~~~sh
hashcat -m 3200 joshua.hash /usr/share/wordlists/rockyou.txt
~~~

根据实际恢复结果使用凭据登录 SSH：

~~~sh
ssh joshua@codify.test
id
whoami
cat /home/joshua/user.txt
~~~

读取 `/home/joshua/user.txt` 中的完整 User Flag。注意区分 SQLite 中的 Web 应用记录与 Linux 系统账户；真正的用户访问是在恢复凭据后通过 OpenSSH 建立的。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第二阶段：sudo 备份脚本、Bash Glob 与 Root Flag

### 检查 sudo 授权

在 `joshua` 的 SSH 会话中检查 sudo 权限：

~~~sh
sudo -l
~~~

重点检查被允许执行的 `/opt/scripts/mysql-backup.sh`。阅读脚本而不是只看文件名：

~~~sh
cat /opt/scripts/mysql-backup.sh
~~~

脚本从 Root 可读的凭据文件中取得数据库密码，并使用 Bash 条件表达式比较用户输入。比较右侧变量没有加引号，因此 Bash 会把它解释为 pattern，而不是严格的字面字符串。通配符输入可能因此满足比较条件。

### 观察数据库客户端参数

在脚本通过输入检查后，它会调用真实的 MySQL 兼容客户端执行备份，并将数据库密码附加在 `-p` 参数后。普通用户可以检查进程参数；由于客户端进程持续时间较短，需要在启动备份前准备进程观察。

例如，可以在一个 SSH 会话中持续观察进程列表：

~~~sh
watch -n 0.1 'ps -eo user,pid,args | grep -E "[m]ysql|[m]ysqldump"'
~~~

在另一个会话中运行被 sudo 授权的备份脚本并按脚本提示输入。观察实际客户端进程的参数，识别附加在 `-p` 后面的数据库凭据。不同环境下进程存在时间可能很短，必要时使用更频繁的进程轮询。

### 凭据复用并取得 Root Flag

检查已恢复的数据库凭据是否被本机 Root 账户复用。使用该凭据切换到 root：

~~~sh
su - root
id
cat /root/root.txt
~~~

成功后读取 `/root/root.txt` 中的完整 Root Flag。

这一阶段的关键并不是数据库服务本身存在一个额外的远程漏洞，而是备份脚本的 Bash pattern 比较、命令行参数传递方式和本机凭据复用共同形成了权限边界问题。
<!-- TTP-WRITEUP:STAGE:END root-flag -->
