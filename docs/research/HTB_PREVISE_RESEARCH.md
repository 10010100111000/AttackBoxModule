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

最终专用 CI #122（https://github.com/10010100111000/AttackBoxModule/actions/runs/48519024513）通过：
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

1. Source First：公开原题证据、组件版本差异、许可证边界和独立重建范围已记录。
2. 正常业务：登录/登出、账户、Files 上传/下载、日志导出、状态页与备份下载已纳入验收。
3. 真实漏洞链：Execute After Redirect、备份/配置泄露、PHP 外部命令执行、MySQL Unicode MD5Crypt、SSH 凭据复用和 sudo PATH 权限边界均由真实组件实现。
4. Flag / Quiz：五枚 Flag、渐进 Challenge、知识问答、Manifest 和 writeup 映射由自动检查验证。
5. 玩家侧 E2E：CI #88 已完整通过五枚 Flag 的独立非特权玩家路径。
6. 持久性与负面控制：CI #88 已通过容器重启检查和上传文件不可执行检查。
7. main 已通过合并提交 27fc8cb660c2d55d847cb18d9bc5d8da6e563b76 同步；同步后的 CI #88 已通过。下一步创建一个正式 PR，等待全仓回归检查通过后再合并；暂不发布 GHCR，不执行 Worker 部署。

## 9. 与 Web 基础课程的关系

Previse 是 Web 基础系列中的一台，不是完整 Web 知识面覆盖方案。它主要覆盖 HTTP 响应处理、认证边界、源码/配置泄露和命令注入。SQLi、XSS、IDOR、CSRF、文件上传绕过、SSRF、XXE、API 认证/授权、CORS、DOM 与 WebSocket 等基础主题应由其他真实原题分别补齐，不应塞进 Previse。

课程目录中每个技能的状态必须区分“已出现”“已实现”和“完整 E2E 验证”；只有 `validated_skills` 有明确映射且 Lab 的完整玩家侧 E2E 通过，才计入已验证覆盖。
)`，不是普通 MD5。
- `files.php` 将上传文件内容写入 MySQL `files` 表；上传文件不是写入 Webroot，因此不能把此功能改造成可执行上传题。
- `files.php` 的列表包含 id、name、size、user、upload_time；下载由 `download.php?file=<id>` 读取数据库中的文件内容。
- `download.php` 把文件访问记录追加到 `/var/www/file_access.log`。
- `file_logs.php` 的下拉选项为 `comma`、`space`、`tab`，POST 到 `logs.php`。
- `logs.php` 将 `delim` 拼接进 shell 命令；输出文件为 `/var/www/out.log`。
- `config.php` 的数据库主机为 localhost，数据库名为 `previse`；公开原机数据库含 `accounts` 和 `files` 两张表。

公开源码镜像用于交叉核对行为，不直接复制进 TryToPwn。该镜像未发现可确认的再分发许可证；实现将依据可验证行为独立重建，并在 SOURCE-LOCK 中记录来源与偏差。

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
- 账户创建与账户列表。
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

## 6. Source First 与待核实事项

已确认原题是自定义 PHP 应用，不是一个可直接安装的知名 CMS。公开 Writeup 中存在网站备份归档的文件列表和关键源码片段；继续检索并优先复用可追溯的原始 PHP 文件及静态资源。

实施前仍须核实：

- 完整 `siteBackup.zip` 源文件集合及其来源、许可证与可复用范围。
- 原题 Ubuntu 发行版与精确包版本。Apache 2.4.29、OpenSSH 7.6p1 指向旧版 Ubuntu 系列，但不能仅凭服务 Banner 推断完整 OS 镜像。
- PHP、MySQL、Python、OpenSSH 的精确版本；不要把现代包版本写成原题版本。
- `accounts.php` 的实际角色创建逻辑与权限条件。
- MySQL schema、账户哈希格式、Unicode salt 编码和凭据恢复路径。
- `log_process.py` 的真实参数处理与输出行为。
- sudoers 中的 PATH/secure_path 行为，以及 `access_backup.sh` 的精确内容。
- 单容器内多进程启动、持久化和健康检查策略。

如无法获得原始完整 VM 或某个原始包版本，必须在 SOURCE-LOCK 中记录公开证据、重建部分与偏差。不能伪称字节级原机复刻。

## 7. Flag 与 Challenge 规划原则

原题有两枚独立 Flag：`m4lwhere` 的 User Flag 与 root 的 Root Flag。默认保留这两个真实权限边界，不为增加 Web Challenge 数量而凭空插入 Web Flag。

Challenge 的拆分要在完整应用与利用路径实现后决定。可以采用一个累计 Web-to-Root Challenge，也可以在确有独立教学目标时拆分；重复引用同一枚 Flag 不会形成新的独立取旗目标。所有实际开放的 Flag 均须由独立、非特权玩家端通过真实漏洞路径取得，并与 Manifest 和 Challenge 答案精确比对。

## 8. 制作验收门

- [x] Source First：原题组件、版本证据、公开来源、许可证边界与重建差异记录完成。
- [x] 正常业务：登录/登出、账户创建、Files、上传/下载/删除、备份、状态和日志功能通过独立 HTTP 与桌面 Chromium 验收。
- [x] 漏洞真实性：302 响应体、账户创建认证边界、备份源代码/配置泄露、真实 PHP exec() 命令注入、MySQL 凭据读取、MD5Crypt 恢复、SSH 和 sudo PATH 均由真实组件实现。
- [x] Flag：五枚版本化 Flag、Manifest、镜像种子、三个累计 Challenge 答案和 Writeup 映射一致。
- [x] 玩家侧 E2E：独立非 root 攻击端完成 Web → User → Root，并逐枚比对五个 Flag。
- [x] 负面控制：普通上传文件不可执行；下载/日志导出在未认证时拒绝；MySQL 不可从目标外部直接访问。
- [x] 工程 CI：构建、启动、健康检查、组件版本、镜像历史与运行文件系统凭据扫描、资源测量、重启持久性和桌面浏览器 smoke 全部通过。
- [x] PR-wide 全仓回归：PR #269 的 23 项检查全部通过。
- [x] 合并：PR #269 已 Squash Merge 到 main，提交 134f02c3a031530ce91c721de17454174f924ce6。
- [ ] GHCR 发布：当前刻意未发布；需要显式 workflow dispatch，不随 PR 合并自动发布。

专用玩家 E2E：https://github.com/10010100111000/AttackBoxModule/actions/runs/48520720822
全仓回归：23/23 checks passed。
主分支课程一致性：https://github.com/10010100111000/AttackBoxModule/actions/runs/48522300203
主分支镜像构建：https://github.com/10010100111000/AttackBoxModule/actions/runs/48522300178（Build 成功，Publish built image 步骤跳过）。


## 9. 与 Web 基础课程的关系

Previse 是 Web 基础系列中的一台，不是完整 Web 知识面覆盖方案。它主要覆盖 HTTP 响应处理、认证边界、源码/配置泄露和命令注入。SQLi、XSS、IDOR、CSRF、文件上传绕过、SSRF、XXE、API 认证/授权、CORS、DOM 与 WebSocket 等基础主题应由其他真实原题分别补齐，不应塞进 Previse。

课程目录中每个技能的状态必须区分“已出现”“已实现”和“完整 E2E 验证”；只有 `validated_skills` 有明确映射且 Lab 的完整玩家侧 E2E 通过，才计入已验证覆盖。
