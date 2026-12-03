# Imagery — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标

Imagery 是一套面向个人与小团队的图片管理服务。公开页面提供账户注册、登录、图片上传、图库浏览、图片转换和问题报告。管理员浏览器会定期打开管理面板，检查用户提交的问题报告。

本次复现将 Web 应用、管理员 Chromium、ImageMagick、OpenSSH、cron 和 Charcol 放在同一个 Linux 目标容器中。玩家只需从 HTTP 端口 8000 开始调查；SSH 端口 22 保留为主机服务，但禁用了密码认证。原题的 SSH 用户访问异常不作为必须步骤，用户身份转换使用本地 su。

当前重建依据 0xdf 对原机的公开分析。原始完整 Flask 源码和 Charcol 二进制没有公开，因此普通业务页面与 Charcol CLI 是依据可观察行为重建的实现，不宣称与原始文件逐字节相同。平台额外在已有的管理员审计报告中加入 Web Flag，作为独立的 Web 学习目标；原机的 User 与 Root 目标仍保持独立。

参考资料：[0xdf — HTB Imagery](https://0xdf.gitlab.io/2026/01/24/htb-imagery.html)。

<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## 第一阶段：通过管理员审阅流程取得 Web Flag

### 目标与前置条件

从公开图片管理页面开始。注册一个普通账户，登录后可以浏览图库、上传图片并提交问题报告。报告提交成功后，页面会返回确认信息，记录会出现在管理员的审阅列表中。

### 侦察、发现与判断

检查问题报告的提交与审阅流程时，重点观察报告详情在管理员浏览器中的呈现方式。应用把报告详情作为 HTML 片段插入管理面板，而不是先转义为普通文本。由于管理员浏览器会定期刷新报告列表，用户提交的内容会在管理员身份的浏览器上下文中被解析。

管理员会话 Cookie 未设置 HttpOnly。因此，一旦攻击者控制的脚本在管理员页面中执行，就可以读取 document.cookie，并将会话值发送到自己控制的回调地址。SameSite=Lax 并不能阻止同源页面内已经执行的脚本读取非 HttpOnly Cookie。

### 利用过程与 Flag 验证

在普通账户中提交一条包含 HTML 的问题报告，并在其中加入一个能触发脚本执行的元素。脚本通过 Image 请求把当前页面的 Cookie 发送到攻击者监听的 HTTP 回调。无需读取管理员密码，也不需要破解 Flask 签名；窃取到的签名会话 Cookie 可以直接用于后续请求。

将 Cookie 放入新的 HTTP 客户端会话，访问管理员报告列表接口。响应中的审计报告包含本阶段的 Web Flag。此 Flag 位于已有的业务报告记录中，不是新增的隐藏读取 API。

独立 E2E 从普通账户注册和报告提交开始，等待真实目标内的 Chromium 打开报告，捕获管理员 Cookie，再通过正常管理员 API 读取审计记录，并将取得的 Flag 与发布 Manifest 逐字比对。

### 原理与漏洞根因

这里存在两个相互配合的信任边界问题：

- **存储型 XSS**：报告内容由用户控制，却在管理员页面中作为 HTML 解析。把数据插入 innerHTML 会使浏览器把其中的标签和事件处理器当成页面代码执行。
- **会话保护不足**：管理员 Cookie 缺少 HttpOnly，脚本执行后便可以读取会话值。SameSite 主要约束跨站请求携带 Cookie 的行为，并不隔离已经在受信任页面中运行的脚本。

修复时应在渲染报告详情前进行上下文正确的 HTML 转义，或使用安全的 DOM API 将内容作为文本插入。管理员会话 Cookie 应设置 HttpOnly、Secure 和适当的 SameSite 属性。内容安全策略可以降低部分脚本注入风险，但不能替代正确的输出编码。

<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第二阶段：从图片处理服务取得本地 User Flag

### 目标与前置条件

本阶段以第一阶段已经取得的管理员会话为起点。目标是从图片处理业务中取得 Web 服务进程执行能力，再利用历史备份中的凭据切换到本地普通用户 mark。

### 侦察、发现与判断

管理员面板提供用户活动日志下载功能。下载接口将用户提供的 log_identifier 与日志目录直接拼接，没有检查规范化后的路径是否仍处于日志目录内。利用该路径边界，可以读取应用模块与实时 JSON 数据库。

源码显示，testuser@imagery.lab 是允许使用图片裁剪功能的专用账户。数据库保存的是 MD5 密码摘要；通过离线字典恢复得到该账户的密码 iambatman。管理员文件读取能力还可以取得 /var/backup 下的历史加密备份。备份采用 pyAesCrypt 加密，恢复其口令后可以读取备份数据库，其中保存着 mark 的 MD5 密码摘要。该摘要可恢复为 supersmash。

### 利用过程与 Flag 验证

使用恢复出的测试账户登录，上传一张真实 PNG 图片，并从正常图库中选择图片转换功能。裁剪处理使用真实的 ImageMagick convert 程序，但应用把裁剪坐标直接拼入 shell 命令字符串，再通过 subprocess.run(..., shell=True) 执行。

由于坐标参数没有限制为数值，输入中的 shell 元字符会改变原本的命令结构，使后续命令以 Flask 服务进程的 web 身份执行。E2E 通过该真实裁剪入口执行 id -un，确认命令身份为 web，然后使用恢复的系统密码执行 su - mark 并读取 /home/mark/user.txt。取得的内容与 User Flag Manifest 一致。

### 原理与漏洞根因

路径遍历的根因是只对文件名做了路径拼接，却没有使用规范化路径并验证其仍位于预期目录之下。修复时应使用固定的文件 ID 映射、拒绝路径分隔符，并在打开文件前检查解析后的绝对路径是否位于允许目录内。

命令注入来自把用户输入作为 shell 语法的一部分执行。shell=True 会让 /bin/sh 解析拼接后的字符串；输入中的分号、重定向和管道因此可以创建新的命令。正确做法是使用参数数组调用进程，不启用 shell，并将裁剪坐标解析为整数，验证范围和边界。即使使用参数数组，也应对图片尺寸和坐标做业务校验。

MD5 不适合存储用户密码，因为它速度很快且没有独立随机盐，适合离线枚举的攻击者可以高效比较候选密码。历史备份的加密口令也不应使用容易出现在字典中的短语。生产系统应使用 Argon2id、scrypt 或合适参数的 bcrypt，并为每个账户生成独立盐；备份密钥应来自高熵秘密并通过独立密钥管理系统保存。

<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第三阶段：利用 Charcol 的 Cron 管理功能取得 Root Flag

### 目标与前置条件

本阶段以前一阶段取得的 mark 本地账户及其系统密码为前提。目标是检查该账户可调用的管理工具，理解工具配置重置、自动任务管理与系统计划任务之间的权限关系。

### 侦察、发现与判断

检查 mark 的 sudo 权限后，可以发现该账户无需输入 sudo 密码即可运行 /usr/local/bin/charcol。Charcol 是原机的自定义备份工具。由于原始二进制没有公开，本复现以功能性 CLI 重建其可观察的备份、下载、配置重置和自动任务管理行为；它操作真实文件、真实 /etc/shadow、真实 root crontab 和系统 cron 服务，不是模拟提权接口。

Charcol 的 -R 重置流程会要求输入当前系统账户密码进行确认，然后删除应用自己的配置文件。重新启动交互式 shell 时，首次配置流程允许选择无应用密码模式。auto add 随后把用户提供的任务命令写入 root 的 crontab。

### 利用过程与 Flag 验证

以 mark 身份运行 sudo charcol -R，输入已恢复的系统密码。配置被移除后再次进入 Charcol shell，选择无密码模式。随后使用 auto add 创建一个定时任务，让 root 的 cron 服务复制系统 Bash 并设置 SUID 位。

等待真实 cron 服务执行该任务，确认生成的 Bash 文件具有 SUID 权限。通过 bash -p 保留有效 UID 0，再读取 /root/root.txt。独立 E2E 会检查取得的 Root Flag 与当前版本 Manifest 及 Challenge 答案完全一致。

### 原理与漏洞根因

问题不只是 sudoers 中出现了一个自定义工具，而是该工具在 root 权限上下文中允许普通用户创建任意 root cron 命令。NOPASSWD 让 mark 无需再次验证即可调用 Charcol；Charcol 自己的系统密码确认只证明调用者知道 mark 的密码，并没有限制其能够安排的 root 操作。

Cron 以任务所属账户的权限执行命令。写入 root crontab 的命令因此会以 UID 0 运行。复制 Bash 并设置 SUID 位后，普通用户可以通过 -p 保留提升后的有效 UID，从而访问 Root Flag。

正确的修复方式是删除这类宽泛的 sudo 授权，或将 sudoers 权限限制到经过审计、参数固定的安全子命令。任务管理功能不应接受任意 shell 命令；如果业务确实需要调度，应使用受控的任务类型、固定执行身份、允许列表和独立的权限边界，并禁止普通用户修改 root 的 crontab。

<!-- TTP-WRITEUP:STAGE:END root-flag -->

