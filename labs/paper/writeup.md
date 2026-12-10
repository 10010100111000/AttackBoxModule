<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与目标

Paper 是一台以员工门户和内部协作服务为入口的 Linux 靶机。目标系统运行 CentOS 8.5.2111，公开服务包括 Apache HTTP/HTTPS 与 OpenSSH。员工站点和聊天服务由不同的虚拟主机提供，Rocket.Chat 与数据库监听在容器回环地址，不直接暴露为独立公网服务。

复现使用真实 WordPress 5.2.3、Rocket.Chat 3.18.2、Hubot 3.3.2、MongoDB 4.0.28、MariaDB 10.3、OpenSSH 和 Polkit 组件。原题的自定义 Hubot 脚本没有找到可完整核实的公开上游仓库；本 Lab 根据可观察到的机器人目录列表和文件读取行为重建相关脚本，实际文件访问仍由 Node.js 文件系统和 Linux 权限控制完成。

将发现的虚拟主机名解析到当前 Lab 实例的内网地址后，再从公开 HTTP 入口开始。整个目标运行在一个受限 Docker 容器中；Root 阶段只验证容器内 UID 0，不涉及 Worker 宿主机。
<!-- TTP-WRITEUP:COMMON:END -->
<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第一阶段：从员工门户取得 SSH 用户权限

### 识别默认站点与虚拟主机

首先访问目标 IP 的 HTTP 服务。默认站点返回 403，但响应头包含后端站点名称。将该主机名加入本地 hosts 文件后，可以访问员工门户。

继续枚举虚拟主机，可以发现同一 Web 服务还承载着一个独立的聊天应用。这里需要把默认站点、员工门户和聊天服务视为三个不同的 HTTP 入口，而不是把 IP 地址上的 403 当成服务不可用。

### WordPress 草稿信息泄露

员工门户使用 WordPress 5.2.3。浏览公开文章与评论，可以发现作者曾将敏感信息留在未发布的草稿中。

该版本存在 CVE-2019-17671。特定查询参数会影响首页文章查询，使未发布内容进入普通访客能够读取的响应。草稿内容包含聊天应用的注册入口及其秘密注册令牌。

### 注册聊天账户并发现 Recyclops

使用草稿中披露的秘密注册入口创建普通聊天账户。进入公共频道后，可以看到公司员工正在使用聊天机器人 Recyclops。

通过私聊机器人查看帮助信息，并使用其目录列表功能浏览销售资料。机器人提供的文件读取功能以销售目录作为初始路径，但没有对规范化后的最终路径执行目录边界校验。因此，使用相对路径可以访问销售目录之外的真实文件。

机器人配置文件包含其连接 Rocket.Chat 的账户凭据。该凭据也被系统用户 Dwight 复用。文件读取进程运行在独立的非特权服务身份下，因此它不能读取只允许 Dwight 本人访问的 User Flag；这也保留了后续 SSH 登录的必要性。

### 通过 SSH 取得 User Flag

使用发现的凭据连接目标的 OpenSSH 服务，以 Dwight 身份登录。确认当前用户后，在其主目录中读取 User Flag。

至此，攻击链从 HTTP 响应头和虚拟主机发现开始，经过 WordPress 草稿泄露、第二个 Web 应用发现、机器人路径遍历和凭据复用，最终取得真实 SSH 用户会话。
<!-- TTP-WRITEUP:STAGE:END user-flag -->
<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第二阶段：利用 Polkit 本地提权取得 Root Flag

### 确认本地授权服务

在 Dwight 的 SSH 会话中枚举系统版本、软件包和本地服务。目标使用 Polkit 0.115-11.el8，并通过系统 D-Bus 暴露 AccountsService。

这里必须区分上游版本号与发行版安全回补版本。CentOS/RHEL 8 的 Polkit 0.115 存在已回补安全修复的构建；仅看到 0.115 版本号并不能证明漏洞存在。本 Lab 固定使用尚未包含 CVE-2021-3560 修复的 0.115-11.el8 软件包。

### D-Bus 授权竞态

CVE-2021-3560 是 Polkit 处理 D-Bus 请求时的本地权限提升漏洞。攻击者在请求处理期间中断 D-Bus 客户端连接，可能使 Polkit 无法正确取得请求者的 UID，并错误地继续执行需要授权的操作。

Paper 的利用路径通过 AccountsService 创建一个管理员类型的本地账户，再为该账户设置密码。管理员账户进入系统的 wheel 组后，可以使用系统原有的 sudo 规则取得 root 权限。

该漏洞利用具有时序依赖，单次尝试失败并不意味着目标不受影响。验收时应确认账户确实由目标的 AccountsService 创建，并确认该账户能够通过真实 SSH 服务登录；不能通过预先创建管理员用户、修改 sudoers 或直接切换到容器 root 来代替漏洞验证。

### 读取 Root Flag 与影响范围

使用新建的管理员账户登录后，通过系统原有的 wheel/sudo 授权边界取得容器内 UID 0，并读取 Root Flag。

CVE-2021-3560 的根因是 Polkit 在 D-Bus 请求者身份信息获取失败时的错误处理。修复方式是安装发行版提供的安全更新，确保 Polkit 使用包含 CVE-2021-3560 修复的构建。对于容器服务，还应避免不必要地安装 AccountsService、暴露本地管理接口或授予应用身份管理权限。

本 Lab 的 Root Flag 位于目标容器内部。该结果不代表宿主机、Docker daemon 或 Worker 管理平面受到影响。
<!-- TTP-WRITEUP:STAGE:END root-flag -->
