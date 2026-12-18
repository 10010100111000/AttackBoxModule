# Previse Source Lock

## 原题组件证据与重建版本

| 组件 | 原题证据 | 当前构建实测版本 | 差异说明 |
|---|---|---|---|
| OS | SSH 欢迎信息：Ubuntu 18.04.5 LTS | Ubuntu 18.04 base image | 发行版系列一致；原始完整 VM 镜像不可获得 |
| Apache | HTTP Banner：2.4.29 (Ubuntu) | 2.4.29-1ubuntu4.27 | 上游版本一致；Ubuntu 安全维护包修订号不同 |
| OpenSSH | 7.6p1 Ubuntu 4ubuntu0.3 | 1:7.6p1-4ubuntu0.7 | 上游版本一致；Ubuntu 包修订号不同 |
| MySQL | 独立原机输出：5.7.35-0ubuntu0.18.04.1 | 5.7.42-0ubuntu0.18.04.1 | 同一 Bionic 5.7 分支；维护版本不同。MySQL 不是漏洞触发组件 |
| PHP | 原题确认使用 PHP + Apache；未找到可靠原机 php -v 输出 | 7.2.24-0ubuntu0.18.04.17 | 为 Bionic 兼容重建版本，不声称是原题精确 patch |
| Python | PHP 调用 /usr/bin/python；原题脚本据公开资料为 320 bytes | 2.7.17-1~18.04ubuntu1.11 | 保留 Python 2 解释器路径；日志脚本独立重建，不复制原始字节 |
| Supervisor | 原题进程管理器版本无可靠证据 | 3.3.1-1.1 | 仅用于单容器多服务生命周期管理，不属于原题漏洞链 |

版本数据来自最终独立玩家 E2E CI #122：
https://github.com/10010100111000/AttackBoxModule/actions/runs/48519024513

## 原题与源码来源

- HTB 官方机器页：https://www.hackthebox.com/machines/previse
- 主要公开 Walkthrough：https://0xdf.gitlab.io/2022/01/08/htb-previse.html
- 独立参考：https://01xjb.github.io/writeups/hackthebox/linux/easy/previse/
- 独立参考：https://pencer.io/ctf/ctf-htb-previse/
- 独立参考：https://7rocky.github.io/en/htb/previse/
- 原机 MySQL 版本记录：https://blog.daehyung.dev/hackthebox-linux/hackthebox-previse
- 原机服务 Banner：https://erichogue.ca/2022/08/HTB/Previse
- 公开 PHP 源码镜像：https://github.com/Aviksaikat/WalkThroughs/tree/main/HackTheBox/Previse/siteBackup

公开源码镜像只用于核对可观察行为；没有确认其再分发许可证，因此不直接复制 PHP 源码或静态资源。TryToPwn 页面、脚本与静态资源均独立实现，并在此记录与原题之间的差异。

## 已核对的应用行为

- 未认证访问账户管理页面时，PHP 先发出 302 / Location 响应，但没有终止脚本执行；响应体仍包含账户管理页面，POST 账户创建逻辑也会继续执行。
- 账户页面只检查 session 用户是否存在，没有验证管理员角色。
- 原题账户哈希使用 PHP crypt() 的 MD5Crypt 方案和 Unicode salt。公开原题哈希为 $1$🧂llol$DQpmdvnb7EeuO6UaqRItf.；公开 Writeup 记录了使用 RockYou 完成离线恢复；明文口令不写入本文件。
- Files 页面把上传文件内容存入 MySQL files 表的 BLOB 字段；文件不写入 Apache DocumentRoot，普通上传不构成 Web Shell。
- 下载通过数据库记录 ID 读取文件，并向 /var/www/file_access.log 追加访问记录。
- 站点备份 siteBackup.zip 包含 PHP 页面和 config.php；配置文件暴露本机 MySQL 连接凭据。
- 日志导出页面把 POST 参数 delim 拼接进 PHP exec() 命令字符串，再调用真实 Python 日志处理脚本。
- sudo 备份脚本通过命令名 gzip 和 date 调用程序，PATH 搜索顺序构成原题 Root 权限边界。

## 重建边界

- 原始完整 VM、原始包清单和可验证的完整原始 siteBackup.zip 均不可获得。
- PHP 原题精确 patch 版本和原始 Python 脚本完整字节仍未确认；当前构建版本必须按上表披露。
- MySQL 原题版本 5.7.35 与构建版本 5.7.42 不同；OpenSSH 原题包修订号 4ubuntu0.3 与构建版本 4ubuntu0.7 不同。二者都保留原题上游主版本线，但不宣称字节级复刻。
- 原题 m4lwhere MD5Crypt 哈希与公开 Writeup 记录的离线恢复路径被保留，以维持 Unicode salt、离线恢复和 SSH 凭据复用学习路径；本文件不记录明文口令。数据库 root 凭据和 Flag 使用 TryToPwn 重建环境专用值。
- MySQL 只监听 127.0.0.1，不映射到玩家网络。玩家只能沿真实 Web 执行路径访问它。
- 三枚额外教学 Flag 分别位于受保护 302 响应体、数据库中的可下载备份归档、www-data 私有目录；它们是 TryToPwn 扩展，不属于原始 HTB Flag。原题 User / Root 两个权限边界保留。
- 不添加 SQLi、XSS、SSRF、XXE、上传 Web Shell 或其他原题没有的漏洞。

## 最终验收证据

- 最终专用 CI #122：https://github.com/10010100111000/AttackBoxModule/actions/runs/48519024513
- 当前审查分支独立阶段验收 #261：https://github.com/10010100111000/AttackBoxModule/actions/runs/49485260390（Web/User/Root 三个独立干净实例、桌面 Chromium、重启持久性全部通过）。
- 独立非特权玩家完整取得五枚独立 Flag：HTTP response、backup、www-data、User、Root。
- 七道事实 Quiz 与三个累计 Challenge 的 Flag/答案/Writeup 映射通过一致性检查。
- 正常业务通过：登录、账户创建及校验、Files 上传/下载/删除、备份保护、状态统计、comma/space/tab 日志导出、登出。
- 真实桌面 Chromium smoke 通过：登录、导航、下载、上传、删除、状态页、日志导出和登出。
- 验证原题 m4lwhere Unicode-salt MD5Crypt 哈希可通过 PHP 登录、可离线恢复，并可复用到真实 SSH。
- 验证容器重启后的账户、上传文件、User/Root 访问与 Flag 文件权限持久性。
- MySQL 仅绑定 127.0.0.1，不向玩家网络发布 3306。
- 镜像：129,394,227 bytes；稳态内存：198.9 MiB；进程数：37。
- 实测组件版本：Apache 2.4.29-1ubuntu4.27；PHP 7.2.24-0ubuntu0.18.04.17；MySQL 5.7.42-0ubuntu0.18.04.1；OpenSSH 7.6p1-4ubuntu0.7；Python 2.7.17-1~18.04ubuntu1.11；Supervisor 3.3.1-1.1。
- 验收提交：76c46cc35efe98490a0dcbfaa49512de0d7eb25c。

## 镜像层与凭据安全

- Flag 种子通过只读 BuildKit bind mounts 提供给最终构建步骤，只安装到目标运行时的预期位置，不再先 COPY 到独立镜像层再删除。
- SSH 账户在镜像构建时通过 SHA-512 crypt 哈希设置；init_db.php 直接写入原题公开的 MD5Crypt 哈希，不再包含 SSH 明文口令。
- .dockerignore 排除整个 tests/ 目录；测试字典、玩家 E2E 和重启脚本不会进入靶机镜像。
- CI 检查 docker history --no-trunc 与运行时 /etc、/opt、/var/www、/home、/root，均不得包含 SSH 训练明文口令。
- config.php 中的 MySQL 连接凭据仍然是刻意保留的原题配置泄露目标；它与 SSH 训练口令不同，并由玩家从实际可下载的站点备份中发现。
- GHCR 未发布；自动 push 发布规则排除 Previse，只有显式 workflow dispatch 才能发布。没有 Worker 或生产 VPN 变更。

## 合并与发布状态

- PR #269 已通过 Squash Merge 合并到 main：`134f02c3a031530ce91c721de17454174f924ce6`。
- PR-head 专用完整玩家 E2E #126 通过：https://github.com/10010100111000/AttackBoxModule/actions/runs/48520720822
- PR-wide 全仓回归：23/23 检查全部通过。
- 合并后主分支 Web Curriculum consistency 通过：https://github.com/10010100111000/AttackBoxModule/actions/runs/48522300203
- 合并后镜像构建工作流通过：https://github.com/10010100111000/AttackBoxModule/actions/runs/48522300178；Build 成功，但 Publish built image 步骤按策略跳过。
- GHCR 仍未发布；只有显式 workflow dispatch 才会发布。没有 Worker 或生产 VPN 变更。
