# HTB Previse — 原题研究与制作计划

> 状态：Source First 研究、单容器实现、五枚 Flag 的独立玩家侧完整攻击链、正常业务和桌面 Chromium smoke 已完成。PR #269 已合并到 main（commit 134f02c3a031530ce91c721de17454174f924ce6）；PR-head 专用 E2E #126 与全仓回归 23/23 通过。GHCR 尚未发布，发布需显式 workflow dispatch。

## 1. 机器身份与来源

- 平台：Hack The Box
- 机器：Previse
- OS：Linux
- 官方难度：Easy
- 发布日期：2021-08-07
- 机器作者：m4lwhere
- 官方页面：https://www.hackthebox.com/machines/previse
- 主要技术参考：https://0xdf.gitlab.io/2022/01/08/htb-previse.html
- 独立参考：https://01xjb.github.io/writeups/hackthebox/linux/easy/previse/
- 独立参考：https://pencer.io/ctf/ctf-htb-previse/
- 独立参考：https://7rocky.github.io/en/htb/previse/

HTB 官方简介明确描述了 Execute After Redirect、PHP `exec()` 命令注入、定制 MD5Crypt 哈希、SSH 凭据复用，以及 sudo 脚本中的 PATH 劫持。

### 已有版本证据

| 组件 | 已有证据 | 结论 |
|---|---|---|
| OS | SSH 登录欢迎信息：Ubuntu 18.04.5 LTS | 已确认 |
| Apache | HTTP Banner：2.4.29 (Ubuntu) | 已确认到上游版本；Ubuntu 包修订号待查 |
| OpenSSH | 7.6p1 Ubuntu 4ubuntu0.3 | 原机版本已确认；构建使用 Bionic 7.6p1 包线，CI 记录精确 Ubuntu 修订号 |
| MySQL | 独立 Writeup 输出：5.7.35-0ubuntu0.18.04.1 | 原机版本已确认；构建使用可获得的 Bionic 5.7.x 包，CI 记录精确版本并披露维护版本差异 |
| PHP | 原题为 PHP + Apache；未找到可靠的原机 `php -v` 输出 | 版本未确认，不以 Bionic 默认 PHP 版本冒充原题证据 |
| Python | Web 源码调用 `/usr/bin/python`；原题脚本文件大小记录为 320 bytes | Python 2 解释器路径已确认，精确版本及脚本内容待核 |

参考： [HTB 官方机器简介](https://www.hackthebox.com/machines/previse)、[原机 Ubuntu/MySQL 输出](https://blog.daehyung.dev/hackthebox-linux/hackthebox-previse)、[原机服务 Banner](https://erichogue.ca/2022/08/HTB/Previse)。

### 已检查的公开网站备份源码

公开 Writeup 的备份文件清单包含 13 个 PHP 文件：`accounts.php`、`config.php`、`download.php`、`file_logs.php`、`files.php`、`footer.php`、`header.php`、`index.php`、`login.php`、`logout.php`、`logs.php`、`nav.php`、`status.php`。

对照公开源码镜像后，已确认：

- `accounts.php` 只检查 `$_SESSION['user']` 是否存在，未检查管理员角色；重定向后没有 `exit`，因此未认证请求仍会继续渲染并处理账户创建表单。
- 账户密码采用 PHP crypt() 的 MD5Crypt 方案，并使用 Unicode salt。
- Files 页面将上传文件存入 MySQL BLOB，不会把上传内容写入可执行 Webroot。
- 下载功能按数据库记录返回文件，并记录文件访问行为。
- 站点备份包含应用配置；日志导出功能将用户输入带入 PHP 外部命令执行边界。
- sudo 备份脚本通过 PATH 搜索 gzip 与 date，构成原题的主机权限边界。

## 2. 真实攻击链

### Web 阶段

1. 对 TCP/22 和 TCP/80 进行服务识别。公开枚举记录显示 OpenSSH 7.6p1 Ubuntu 4ubuntu0.3 与 Apache httpd 2.4.29 (Ubuntu)。
2. 枚举 PHP 路由。公开资料中包括 `login.php`、`index.php`、`accounts.php`、`files.php`、`status.php`、`file_logs.php`、`logs.php`、`nav.php`、`config.php` 等。
3. 未认证访问部分受保护页面时，服务器先生成页面内容，再发送 `Location: login.php` 与 302 状态。由于重定向前没有终止 PHP 页面执行，原始响应仍包含页面正文。玩家需要检查原始 HTTP 响应，而不是只观察浏览器最终跳转结果。
4. `nav.php` 的公开响应暴露了应用导航和功能入口；`accounts.php` 的响应暴露账户创建页面。利用该认证/授权边界缺陷创建普通应用账户。
5. 登录后进入 Files 页面，下载 `siteBackup.zip`。归档包含 PHP 网站源文件；其中 `config.php` 暴露本机 MySQL 连接凭据。
6. 检查日志处理功能。公开源码片段显示 `logs.php` 将 POST 参数 `delim` 直接拼接到：
   `exec("/usr/bin/python /opt/scripts/log_process.py {$_POST['delim']}")`
   该参数未进行有效的命令参数化或 allowlist 校验，形成真实 OS Command Injection，取得 Apache/PHP 服务身份下的执行能力。

### User 阶段

7. 使用从 `config.php` 恢复的数据库凭据访问仅监听本机的 MySQL 服务，读取 `previse` 数据库中的账户记录。
8. 恢复 `m4lwhere` 的定制 MD5Crypt 密码哈希。HTB 官方简介特别指出该哈希使用 Unicode salt；需要验证实际哈希格式、编码和 Hashcat/John 参数，不能用普通 MD5 替代。
9. 利用凭据复用通过真实 OpenSSH 登录为 `m4lwhere`，取得 User Flag。

### Root 阶段

10. `m4lwhere` 可通过 sudo 执行 `/opt/scripts/access_backup.sh`。
11. 脚本以非绝对路径调用 `gzip` 和 `date`。公开资料显示 sudo 环境没有有效限制调用时的 PATH，允许用户控制的同名程序优先被解析。
12. 利用 PATH Hijacking 跨越 sudo 脚本的权限边界，取得 Root Flag。

## 3. Web 知识目标

本 Lab 应明确登记的 Web 学习目标：

| 知识点 | 本题中的真实表现 | 目标层级 |
|---|---|---|
| HTTP 状态码与重定向 | 302、Location、响应体仍存在 | Beginner |
| Burp Proxy / Repeater | 检查原始响应、重放请求、分析参数 | Beginner |
| HTTP 路由与目录枚举 | 发现公开导航及受保护 PHP 页面 | Beginner |
| 认证/访问控制 | 仅发送重定向但没有终止受保护页面执行 | Beginner |
| 信息泄露 | 下载网站备份并检查源代码 | Beginner |
| 配置与凭据泄露 | 配置文件暴露本机数据库凭据 | Beginner |
| OS Command Injection | POST 参数进入 PHP `exec()` 命令字符串 | Beginner |

可能的课程映射（最终以真实实现和 E2E 为准）：

- `essential_skills.http-recon`
- `essential_skills.proxy-repeater`
- `auth_session.login-bypass`
- `information_disclosure.backup-files`
- `information_disclosure.config-leak`
- `command_injection.basic-rce`
- `service_pivot.ssh-credential`

不要将本题映射为 SQLi、XSS、IDOR、CSRF、SSRF、XXE 或可执行文件上传。Files 页面虽然有文件上传功能，但公开资料显示上传文件会被下载，不等于可执行 Web Shell；应保留这个负面对照，不能把它改造成上传 RCE。

## 4. 原题普通业务范围

目标不是只做几个漏洞入口。需要恢复并验证原题网站的普通业务闭环：

- 登录、登出与会话状态。
- 账户创建与输入校验反馈。
- Files 页面、普通文件上传/下载、文件访问记录。
- 网站状态页面。
- 日志查看/导出功能。
- 网站备份下载。
- 导航、页头、页脚、CSS/JavaScript 静态资源。

页面内容与交互优先以公开备份源文件、截图和独立 Writeup 证据为准。补充的普通内容必须标注为重建，不得伪称原题事实。所有玩家可见链接、表单和按钮都必须有正常行为；不能只实现利用链。

## 5. 单容器复刻边界

目标为一台 Linux Docker 容器，保留同机服务关系：

- Apache + PHP 网站。
- 本机 MySQL 服务，仅允许目标内部访问。
- OpenSSH 服务。
- `/opt/scripts/log_process.py` 日志处理脚本。
- `/opt/scripts/access_backup.sh` sudo 备份脚本。
- 普通账户 `m4lwhere` 与原题对应的凭据/权限边界。

不引入额外目标主机，不依赖 Worker 主机能力，不使用 host network、Docker socket、特权容器或容器逃逸。MySQL 不应映射到玩家网络；玩家必须通过真实 Web/命令执行链访问它。

## 6. Source First 与实现状态

Previse 是自定义 PHP 应用，不是可直接安装的知名 CMS。公开 Writeup、原题服务 Banner、备份文件清单和公开源码镜像用于交叉核对行为。公开源码镜像没有确认的再分发许可证，因此 TryToPwn 只重建可观察行为，不直接复制其 PHP 源码或静态资源。

原题版本与当前构建版本的差异已记录在 labs/previse/SOURCE-LOCK.md。原题 MySQL 5.7.35、OpenSSH 4ubuntu0.3；当前 Bionic 构建实测 MySQL 5.7.42、OpenSSH 4ubuntu0.7。Apache 上游版本保持 2.4.29。PHP 的精确原题版本没有可靠证据，当前构建使用 PHP 7.2.24 Bionic 包。

实现保留原题的 HTTP 302 / Location 与响应体并存行为、账户创建边界、数据库 BLOB 文件存储、站点备份配置泄露、PHP exec() 命令执行、Unicode-salt MD5Crypt、SSH 凭据复用和 sudo PATH 搜索边界。正常上传仍然只是数据库文件，不会被写入可执行 Webroot；没有额外添加 SQLi、XSS、SSRF、XXE 或上传 Web Shell。

最终专用 CI #122（https://github.com/10010100111000/AttackBoxModule/actions/runs/48519024513）及 PR-head CI #126（https://github.com/10010100111000/AttackBoxModule/actions/runs/48520720822）通过：
- 五枚独立 Flag 的非特权玩家完整链；
- 原题 m4lwhere 账户的 PHP MD5Crypt 登录、离线哈希恢复和 SSH 凭据复用；
- 正常账户、文件、备份、状态和三种日志导出业务；
- 桌面 Chromium 登录、导航、下载、上传、删除、状态、日志导出和登出；
- 重启持久性、Flag 所有权/权限、MySQL 回环绑定；
- Docker 镜像历史与运行文件系统的 SSH 明文凭据扫描。

镜像为 129,394,227 bytes，稳态内存 198.9 MiB / 37 PIDs。GHCR 尚未发布，Worker 部署不在本次验收范围。

## 7. Flag 与渐进式 Challenge

本 Lab 共五枚独立 Flag：HTTP response、backup、www-data、User、Root。前三枚是 TryToPwn 教学扩展，后两枚保留原题 User / Root 权限边界。

Challenge 按累计阶段复用同一 Lab：Previse Web 包含前三枚 Flag；Previse User 在前三枚基础上增加 User Flag；Previse Root 再增加 Root Flag。每个 Challenge 保留前置阶段的 Quiz 和 Flag，不复制目标容器。

没有合适独立 Flag 的概念节点使用 kind: question 的事实问答 Quiz。目前包括 HTTP 302、Location 头、config.php、www-data、PHP exec()、MD5Crypt 和 PATH。Quiz 用于检查理解，不伪装成漏洞利用或新的 Flag 阶段。

所有五枚 Flag 均由独立非特权玩家端经各自真实 HTTP / 权限边界取得，并与版本化 Manifest 和渐进 Challenge 答案一致。三枚教学 Flag 的位置、权限和重建性质在 SOURCE-LOCK 中明确披露。

## 8. 制作验收状态

1. Source First：原题证据、组件版本差异、许可证边界和独立重建范围已记录。
2. 正常业务：登录/登出、账户创建、Files 上传/下载/删除、备份、状态页和日志导出通过独立 HTTP 与桌面 Chromium 验收。
3. 真实漏洞链：Execute After Redirect、备份/配置泄露、PHP exec()、MySQL Unicode MD5Crypt、SSH 凭据复用和 sudo PATH 均由真实组件实现。
4. Flag / Quiz：五枚 Flag、七道事实 Quiz、三个累计 Challenge、Manifest 与 Writeup 映射一致。
5. 玩家侧 E2E：PR-head CI #126 通过，独立非特权玩家完整取得五枚 Flag；重启权限、原题 MD5Crypt 登录与离线恢复也通过。
6. PR-wide 回归：PR #269 的 23 项全仓检查全部通过。
7. 合并：PR #269 已 Squash Merge 到 main，提交 134f02c3a031530ce91c721de17454174f924ce6。
8. 合并后检查：主分支 Web Curriculum consistency 与镜像构建工作流通过；Publish built image 步骤跳过。
9. 发布：GHCR 当前刻意未发布；需要显式 workflow dispatch。Worker 部署不属于本次验收。


## 9. 与 Web 基础课程的关系

Previse 是 Web 基础系列中的一台，不是完整 Web 知识面覆盖方案。它主要覆盖 HTTP 响应处理、认证边界、源码/配置泄露和命令注入。SQLi、XSS、IDOR、CSRF、文件上传绕过、SSRF、XXE、API 认证/授权、CORS、DOM 与 WebSocket 等基础主题应由其他真实原题分别补齐，不应塞进 Previse。

课程目录中每个技能的状态必须区分“已出现”“已实现”和“完整 E2E 验证”；只有 `validated_skills` 有明确映射且 Lab 的完整玩家侧 E2E 通过，才计入已验证覆盖。
