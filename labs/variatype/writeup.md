# VariaType — Writeup

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与应用结构

VariaType 是一家字体工程工作室。公开站点提供 variable-font 生成服务，客户 Portal 管理字体交付和验证记录。两个虚拟主机由同一台 Nginx 提供服务，并共享 Portal 的文件目录。

目标运行 Debian 12、Nginx、PHP-FPM、Flask、FontTools、FontForge、Cron 和 OpenSSH。Flask 进程使用专用的 `variatype` 身份，PHP-FPM 使用 `www-data`，定时字体验证任务使用 `steve`，插件安装工具则允许 Steve 以 root 身份运行。

两个入口分别为：

- `http://variatype.test/`：字体工作室主页与 variable-font generator。
- `http://portal.variatype.test/`：客户验证门户。

需要先将两个主机名都解析到靶机地址。HTTP 服务使用 Host header 区分虚拟主机，SSH 在 TCP/22 提供后续本地账户访问。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 从公开字体服务到 Steve

### 入口枚举与门户信息

初始端口枚举只发现 HTTP 和 SSH。浏览主站可以看到字体生成服务；服务介绍页说明它接受 DesignSpace 文档和字体主文件。对 HTTP 虚拟主机进行枚举后，可以发现独立的 Portal 主机。

Portal 的 Git 元数据目录没有被 Web 服务器禁止访问。使用 Git 客户端恢复仓库后，可以检查提交历史。历史版本中的认证代码包含用于自动化验证的账户信息。这里的关键不是简单查看当前页面，而是意识到公开 Git 对象会保留已经从工作树删除或修改过的内容。

使用恢复的门户凭据登录后，可以访问交付文件功能。下载处理程序会将用户提供的文件名与交付目录拼接，并对 `../` 做一次字符串替换。字符串替换并不等同于路径规范化：经过一次替换后仍可能留下目录跳转语义。利用该差异可以读取应用配置和源代码。读取到 Flask 源码后，可以确认主站使用 FontTools 的 `varLib` 命令处理上传的 DesignSpace 文件，并将输出放入 Portal 的公共文件目录。

### FontTools 的输出路径边界

DesignSpace 是描述字体轴、源字体和输出字体的 XML 格式。FontTools 4.50.0 处理 variable-font 描述符时，会将输出目录与描述符中的输出文件名组合，再将生成的字体写入该路径。该版本没有充分约束输出文件名必须留在当前工作目录内。

当用户可控的 DesignSpace 元数据能够影响输出文件名时，生成器就不再只是写入临时目录中的字体文件，而可能将真实的字体输出写入其他可写位置。当前环境中，Flask 进程所在的 `variatype` 用户对 Portal 公共目录具有写入权限。字体的 name table 也允许保存可被 PHP 解释器识别的内容，因此写入 Web 可访问目录的字体文件可以形成 PHP 执行入口。

这不是伪造的上传接口：HTTP 请求进入真实 Flask 路由，进程启动真实 FontTools 4.50.0，DesignSpace 由上游解析器处理，文件由真实字体构建流程写入。确认执行身份后，可以读取本阶段的 User Flag 之前，仍需继续完成本地账户转换。

**修复方式：** 对输出文件名进行路径规范化，拒绝绝对路径、父目录跳转和符号链接逃逸；将所有输出限制在专用工作目录，并在写入前检查解析后的最终路径确实位于该目录之下。升级到修复该问题的 FontTools 版本，并且不要让 Web 服务账户对 PHP 文档根目录拥有任意写权限。

### 从共享交付目录到 Steve

Web 服务能够写入共享交付目录，而 Steve 的定时任务会周期性处理其中的字体文件和归档文件。检查任务配置可以看到，脚本先对外层文件名应用字符白名单，然后调用 FontForge 打开文件。外层文件名白名单并不会自动验证归档内部成员名称。

FontForge 20230101 的归档处理代码将归档列表和待提取成员名称拼接进 shell 命令，再交给 `system()` 执行。归档成员名称本身是不可信数据；当它进入 shell 命令字符串时，shell 元字符会获得语法含义。由于后台任务以 Steve 身份运行，成功触发该处理缺陷后，执行上下文就从 Web 服务账户变为 Steve。

**修复方式：** 不要将归档文件名或成员名称拼接进 shell 命令。应使用参数数组调用外部程序，避免 shell 解析；同时验证归档成员路径，拒绝绝对路径、目录跳转、特殊文件和不符合业务预期的成员。升级到包含上游归档命令修复的 FontForge 版本。

取得 Steve 身份后，读取 `/home/steve/user.txt` 并与发布版本中的 User Flag 对照，完成第一阶段。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 从 Steve 到 Root

### 检查高权限维护功能

以 Steve 身份检查 sudo 授权，可以发现他能够免密运行字体验证插件安装工具。该工具接收一个 HTTP/HTTPS URL，并通过系统 Python 中的 `setuptools.package_index.PackageIndex` 下载文件，将其保存到插件目录。

需要注意，sudo 运行的是 `/usr/bin/python3`，而不是 Flask 虚拟环境中的 Python。因此应检查系统 Python 实际导入的 setuptools 版本和模块路径，而不能只检查 Flask requirements 文件。

### setuptools PackageIndex 路径处理缺陷

setuptools 78.1.0 的 PackageIndex 下载逻辑从 URL 中解析下载文件名，并将其与指定下载目录组合。该版本没有充分确保 URL 解码后的文件名仍然是下载目录下的相对路径。经过 URL 编码的路径分隔符在初始 URL 校验阶段看起来只是普通字符，但后续解码可能改变路径含义。

插件安装脚本以 root 身份调用 PackageIndex，因此下载路径一旦越出预期目录，写入操作就继承 root 权限。Root 的 SSH 配置允许基于公钥认证；当受信任的公钥文件被写入 Root 的 SSH 配置目录后，就可以通过 SSH 验证最高权限边界。

**修复方式：** 升级到 setuptools 78.1.1 或更新版本。下载器应将 URL 中的文件名视为不可信输入，移除路径分隔符和目录指令，并在写入前验证规范化后的目标路径仍处于允许目录内。高权限安装程序还应限制可下载来源、文件类型和目标目录，避免以 root 权限处理任意远程 URL。

以 Root 身份读取 `/root/root.txt`，并与版本 Manifest 对照，完成最后阶段。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 组件与修复对照

| 组件 | 靶机版本 | 安全边界 |
|---|---|---|
| FontTools | 4.50.0 | DesignSpace 输出文件名与工作目录 |
| FontForge | 20230101，固定上游提交 | 归档成员名与 shell 命令执行 |
| setuptools | 78.1.0 | URL 解码后的下载文件名与目标目录 |
| PHP Portal | PHP-FPM 8.2 | 文件下载参数与交付目录 |
| Flask | 3.0.3 | 上传文件处理与共享目录权限 |

本 Lab 的 Flask/PHP 普通业务代码依据公开页面、路由和技术分析重建；FontTools、FontForge 与 setuptools 则使用真实上游受影响版本。版本 Manifest、镜像内 Flag 种子和 Challenge 答案必须保持一致。
