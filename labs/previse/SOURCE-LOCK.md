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

版本数据来自独立玩家 E2E CI #84：
https://github.com/10010100111000/AttackBoxModule/actions/runs/48506206461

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

## 当前验收证据

- 独立非特权攻击端完整取得五枚 Flag：HTTP response、backup、www-data、User、Root。
- 验证正常账户创建/登录、Files 上传/下载、日志导出、备份下载、MySQL 回环绑定和上传文件不可执行。
- 验证容器重启后的账户、上传文件、User Flag 与 Root 提权状态持久性。
- CI #88：同步 main 后的独立玩家全链 E2E、重启持久性、构建、健康检查和版本记录全部通过。
- 实测镜像：129,374,337 bytes；稳态运行内存：199.4 MiB；进程数：38。
- CI 提交：e8389a8af285613969040b4baad338d77076f557。

main 已同步；同步后的 CI #88 已通过。下一步创建单一正式 PR 并等待全仓回归检查；目前没有发布 GHCR 镜像。
## Main branch synchronization

- Latest main synchronized from b44f9aa5482fccbeb63090d41fc5cd8d6e409f58.
- Merge commit: 27fc8cb660c2d55d847cb18d9bc5d8da6e563b76.
- The Previse branch is now based on the current main history; `behind_by` is 0.
- Post-sync Lab CI #88 passed on the synchronized branch; the final PR-wide regression checks remain pending.

## Post-merge image-layer hardening

A post-merge source review found that the original Dockerfile placed the SSH training password in a chpasswd build command and copied Flag seed files into an image layer before deleting them. Deleting files in a later Docker layer does not remove their bytes from earlier layers.

The follow-up hardening changes both boundaries:

- The image now uses a two-stage previse-base / final build.
- Flag seed files are supplied to the final build step through read-only BuildKit bind mounts. They are installed only at their intended runtime locations and are never committed as seed-file layers.
- The SSH account's /etc/shadow entry is populated with a SHA-512 crypt hash; the plaintext password is no longer part of the Dockerfile or image build history.
- The Previse CI checks docker history --no-trunc and fails if the SSH training password appears in a build command.
- The existing independent player E2E continues to verify SSH password authentication, User Flag access, and the sudo PATH Root boundary.

The original password remains in the isolated E2E wordlist because the test must deterministically verify the intended offline recovery path; that test fixture is not copied into the target image.
