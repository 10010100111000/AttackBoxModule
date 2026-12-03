# Imagery — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标

本题重建自 HTB Imagery。目标是一台 Linux 主机，公开服务是一个允许注册、上传图片、管理图库和提交 Bug Report 的 Flask 应用。普通玩家从网站开始，后续需要发现管理端的浏览器信任边界、日志下载路径、图片处理功能、历史账户备份以及本机备份工具。

连接前，将目标 IP 映射到本题使用的替代主机名：

```text
<TARGET_IP> imagery.lab
```

访问 `http://imagery.lab:8000`。SSH 也使用 `imagery.lab`。原题中的 `imagery.htb` 已替换为 `imagery.lab`，避免在玩家环境中暴露 HTB 域名。

本 Lab 只使用原题的两个实际取旗边界：`/home/mark/user.txt` 与 `/root/root.txt`。Web 服务账户本身没有额外的合成 Flag。Web 专项 Challenge 在取得 mark 的 User Flag 后结束；综合 Challenge 复用同一 User Flag 并继续到 Root。

公开参考：
- [0xdf — HTB: Imagery](https://0xdf.gitlab.io/2026/01/24/htb-imagery.html)
- [HTB Imagery](https://www.hackthebox.com/machines/imagery)

**复现差异：** 原题的自定义 Flask 应用源码没有找到公开仓库，因此正常业务页面与后端路由根据公开观察和源代码片段重建；不声称逐字节复制原站。原题 Charcol 是私有/自定义工具，原始二进制不可得，本 Lab 按公开 CLI 行为实现了可工作的 Python 版本，明确不声称与原二进制相同。容器使用 Debian Bookworm + Python 3.12.7；应用漏洞、ImageMagick shell 调用、pyAesCrypt 文件格式、SSH 认证边界和 Cron 提权关系按公开证据保留。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第一阶段：User Flag

### 目标与前置条件

起点是公开 Image Gallery。先像普通用户一样浏览网站，完成注册并进入图库。站点包含图片上传、个人图库、Bug Report 和管理员审核功能；不要只围绕已知漏洞接口做请求。

### 通过管理员审核流程发现 Stored XSS

登录后提交一条正常 Bug Report。管理员会使用独立的 Chromium 浏览器定期检查报告。观察报告详情在管理面板中的呈现方式，可以发现详情内容被当作 HTML 插入页面，而不是作为纯文本显示。

漏洞根因是 DOM sink 使用未转义的用户输入。将 HTML 内容写入报告后，管理员浏览器打开管理面板时会解析并执行其中的事件处理器。由于管理员会话 Cookie 没有设置 HttpOnly，页面脚本可以读取 `document.cookie`。在授权的实验环境中，可以让报告内容将 Cookie 发送到自己的回连监听器。

概念上，利用链由三部分组成：

1. 攻击者可控的持久化报告内容；
2. 管理员浏览器自动访问报告；
3. 未转义的 HTML sink 与可被 JavaScript 读取的会话 Cookie。

这不是普通的反射型 XSS：载荷保存在服务端，执行发生在另一个用户的浏览器中，因此属于 Stored XSS，并跨越了用户之间的信任边界。

### 利用管理员日志下载功能读取文件

取得管理员会话后，检查管理面板提供的系统日志下载功能。服务端将请求参数与日志目录拼接成文件路径，却没有在规范化路径后确认文件仍处于日志目录内。

路径遍历的关键不在于简单地出现 `../`，而在于服务端是否对最终路径实施目录边界检查。若仅使用 `os.path.join(base, user_input)`，再直接检查文件是否存在并发送文件，攻击者就可能离开原目录。

利用该功能读取应用源码，重点检查：
- 管理日志下载路由如何构造文件路径；
- 图片转换路由如何处理裁剪参数；
- 用户数据文件中保存的账户字段和密码哈希；
- 备份文件的位置、权限和格式。

随后读取实时 JSON 用户数据。应用保存的是未加盐 MD5 密码哈希。对 testuser 的哈希进行离线字典恢复，可得到其明文密码，并登录该测试账户。

### ImageMagick 裁剪参数中的命令注入

testuser 可以使用仍处于开发状态的图片转换功能。先上传一张普通、有效的图片，再对自己的图片调用裁剪功能。

服务端将裁剪宽度、高度和坐标拼接到 ImageMagick 命令字符串中，并通过 `subprocess.run(..., shell=True)` 执行。问题不是 ImageMagick 本身存在某个已知 CVE，而是应用把用户输入作为 Shell 语法的一部分执行。

安全的实现应使用参数数组：

```python
subprocess.run(
    [convert_path, source, "-crop", geometry, destination],
    check=True,
)
```

并对几何参数进行严格的数值解析和范围验证。仅仅过滤几个特殊字符并不能可靠地替代参数化进程调用。

在当前靶机中，裁剪坐标没有进行安全的数值约束，因此可以利用 Shell 元字符从 ImageMagick 进程身份取得命令执行。此时的身份是低权限系统用户 `web`。

### 从 web 账户恢复 mark 凭据

Web foothold 并不等于 User Flag。继续枚举文件系统，可以发现 `/var/backup` 中的历史数据库备份：

```text
/var/backup/web_20250806_120723.zip.aes
```

检查文件头可识别出 pyAesCrypt 6.1.1 格式。将文件复制到攻击端后，使用候选密码字典进行离线解密。解密得到的 ZIP 中包含历史 `db.json`，其中保留了 mark 账户的 MD5 哈希。

对该哈希进行离线恢复后，使用本地用户切换验证凭据：

```sh
su - mark
```

这里需要区分两个认证边界：mark 的密码可以用于本机 `su`，但 SSH 禁用了密码认证。要获得稳定的 SSH 访问，需要先在 mark 的本地会话中创建 `~/.ssh/authorized_keys`，写入攻击端公钥，再通过密钥登录。

读取 mark 的 User Flag：

```sh
cat /home/mark/user.txt
```

**验证状态：** User Flag 的真实利用 E2E 由本 Lab 专用工作流从独立攻击端执行；最终验收报告会记录该阶段的实际运行结果和提交 SHA。此处不把镜像内文件检查或 CI 直接读取文件当作玩家取旗证据。

### 原理与漏洞根因

这一阶段包含多个不同的 Web 安全问题，不能把它们笼统归为一个 RCE：

- **Stored XSS：** 管理面板把不可信的报告详情作为 HTML 插入 DOM，缺少上下文相关输出编码。
- **Path Traversal：** 文件下载接口没有把规范化后的路径限制在允许的日志目录中。
- **Command Injection：** 图片处理代码将未验证的用户输入拼入 Shell 命令，并通过 Shell 解释器执行。
- **Weak Password Hashing：** 无盐 MD5 速度快，且容易通过常见密码字典恢复。
- **Weak Backup Passphrase：** 备份采用了真实的 pyAesCrypt 加密，但弱口令仍可通过离线字典攻击恢复。强加密算法不能弥补弱密码。

### 防护与修复

- 对报告详情使用纯文本节点或可靠的 HTML sanitizer；管理员界面不应直接将用户内容传入 `innerHTML`。
- 设置 HttpOnly、Secure 和合适的 SameSite Cookie 属性；同时修复 XSS 根因，Cookie 属性不能替代输出编码。
- 使用 `Path.resolve()` 或等效规范化逻辑，并确认最终路径位于允许的目录下。
- 使用参数数组调用 ImageMagick，不通过 Shell 拼接命令；对图像处理参数执行严格类型、范围和格式校验。
- 使用现代密码哈希方案，例如 Argon2id、scrypt 或 bcrypt，并使用独立随机盐。
- 备份采用高熵、独立管理的密钥或强口令，并限制备份文件读取权限。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第二阶段：Root Flag

### 目标与前置条件

本阶段以前一阶段验证得到的 mark 本地账户为前置立足点。mark 已能通过 SSH 公钥登录；SSH 密码认证仍保持关闭。

先检查 sudo 权限：

```sh
sudo -l
```

可以发现 mark 被允许以 root 身份执行自定义的 `/usr/local/bin/charcol`。该程序不是系统自带命令，而是 Imagery 使用的备份管理工具。

### 检查 Charcol 的配置重置功能

查看帮助信息和交互式 Shell。Charcol 提供应用密码重置选项。重置操作要求验证当前系统账户的密码，而不是要求输入原 Charcol 应用密码。

执行重置后，首次启动 Shell 时可以选择不设置应用密码。再次进入 Shell，便可使用自动任务管理功能。

这里需要区分两种密码：
- **系统账户密码：** mark 登录 Linux 使用的密码，用于确认敏感配置变更；
- **Charcol 应用密码：** 保护 Charcol 自身配置和自动任务操作的应用层密码。

重置应用密码并不会改变 mark 的 Linux 账户密码。

### 利用自动任务管理功能获得 Root

Charcol 的 `auto add` 功能允许管理 Cron 作业。程序会验证 mark 的系统密码，但不会验证用户提供的命令是否安全。由于 Charcol 由 sudo 以 root 身份运行，写入的作业也会以 root 身份执行。

添加一个周期任务，将系统 Bash 复制到可写目录，并设置 SUID 权限：

```text
auto add --schedule "* * * * *" --command "cp /bin/bash /var/tmp/ttp-bash; chown root:root /var/tmp/ttp-bash; chmod 6777 /var/tmp/ttp-bash" --name "backup maintenance"
```

Charcol 将任务写入 root 的 crontab。等待任务执行后，检查生成文件的权限：

```sh
ls -l /var/tmp/ttp-bash
```

使用 Bash 的特权模式保留有效 UID：

```sh
/var/tmp/ttp-bash -p
```

随后读取 Root Flag：

```sh
cat /root/root.txt
```

**验证状态：** Root 阶段必须从 mark 的真实 SSH 会话出发，完成 Charcol 密码重置、首次配置、自动任务写入、root Cron 执行以及 Root Flag 读取。最终 E2E 报告会记录实际运行结果和提交 SHA。

### 原理与漏洞根因

该阶段的核心不是普通的 Cron 文件权限错误，而是一个具有高权限的管理程序提供了任意命令调度能力：

1. sudo 允许 mark 以 root 身份执行 Charcol；
2. Charcol 的自动任务功能接受用户控制的 Shell 命令；
3. 程序只验证调用者的系统密码，却没有限制命令的执行权限；
4. 最终命令被写入 root 的 Cron 配置；
5. Cron 以 root 身份执行攻击者指定的命令。

即使管理程序要求再次输入 mark 密码，也不意味着它可以安全地接受任意 root 命令。身份验证只证明操作者是谁，并不自动证明被授权的操作符合最小权限原则。

本 Lab 的 Charcol 是依据公开 CLI 交互重建的功能实现。原题的自定义二进制无法公开取得，因此这里验证的是公开行为所描述的权限设计缺陷，不声称二进制哈希或内部实现与原题完全一致。

### 防护与修复

- 不要通过 sudo 允许普通用户执行能够调度任意命令的 root 管理程序。
- 将备份、下载和 Cron 管理拆分为不同的最小权限操作。
- 对自动任务使用固定命令模板和严格参数白名单，不接受任意 Shell 字符串。
- 如果必须由特权服务创建任务，应校验任务的执行用户、路径、命令及所有参数，并使用受限服务账户。
- 对 root Cron 配置及其调用的脚本实施最小写权限原则和完整审计。
- 避免把 SUID Shell 作为常规维护手段。
<!-- TTP-WRITEUP:STAGE:END root-flag -->
