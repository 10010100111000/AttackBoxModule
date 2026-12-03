# HTB Delivery — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与业务模型

Delivery 是一台多服务 Linux 主机。公开入口包括物流公司的介绍页、客户 HelpDesk 和 Mattermost 团队协作平台；SSH 则提供主机维护访问。重建环境将三个 Web 名称映射到同一目标：

```text
TARGET_IP delivery.trytopwn.test helpdesk.delivery.trytopwn.test
```

其中 `delivery.trytopwn.test` 对应公开首页，`helpdesk.delivery.trytopwn.test` 对应 osTicket，Mattermost 运行在 TCP 8065。开始枚举时应同时检查 TCP 22、80 和 8065，而不是只把首页当成唯一入口。

本题的核心不是某个单独的 CVE，而是两个业务系统对“电子邮件地址所有权”的信任关系。访客可以在 osTicket 中创建工单；工单确认页面会显示一个由工单编号生成的回复地址。Mattermost 则通过向注册邮箱发送验证邮件，确认新账户是否真正控制该地址。如果一个访客能够通过自己可访问的工单线程读取发往该回复地址的验证邮件，那么 Mattermost 所依赖的邮箱验证就不再能证明注册者控制一个独立邮箱。

需要区分原始产品行为与本 Lab 的重建边界：工单编号回复别名不是所选 osTicket 版本的原生功能。目标通过本地 Postfix transport adapter 重建该集成关系；适配器只负责把邮件送入 osTicket 支持的 `api/pipe.php`，不直接写入工单数据库。它根据收件人别名查找真实工单及工单所有者，再按 osTicket 原生邮件管线所需的发件人和主题格式规范化邮件。因而玩家最终看到的验证邮件仍是 Mattermost 实际发出的邮件，并保存在真实工单线程中。

Mattermost 使用真实 MariaDB 数据库和 bcrypt 口令哈希。后续阶段会从低权限主机账户读取 Mattermost 配置，使用其中的数据库连接信息取得管理员账户的 bcrypt 哈希，再根据内部频道泄露的口令规律离线恢复系统 Root 密码。整个过程没有模拟登录接口，也不依赖容器内的测试后门。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## 第一阶段：内部团队中的 Web Flag

> **TryToPwn 教学扩展：** 原始 HTB Delivery 以 User / Root 两个原题目标为准。本阶段 Web Flag 与独立 Email Identity Challenge 是 TryToPwn 新增的教学检查点，用于单独评估工单邮件别名与 Mattermost 邮箱验证之间的业务逻辑信任边界；不要把这枚 Web Flag 描述成原机原有 Flag。

### 从公开业务发现邮件身份关系

先用端口扫描确认主机上不止一个 Web 应用：

```bash
nmap -sC -sV -p22,80,8065 TARGET_IP
```

访问 `http://delivery.trytopwn.test/`，首页提供 Customer HelpDesk 和 Team Workspace 的入口。HelpDesk 使用 osTicket，访客不需要先拥有员工账户即可提交支持请求。浏览普通页面和表单时，应留意工单确认页面返回的联系信息，而不只是记录工单编号。

创建一张普通访客工单后，确认页会显示类似下面的回复地址：

```text
<ticket-number>@delivery.trytopwn.test
```

它不是用户最初填写的外部邮箱，而是由工单编号生成的地址。这个差异非常关键：工单编号是业务记录的标识，并不能证明访客控制一个独立邮箱。

### 利用邮件验证与工单线程之间的信任边界

Mattermost 开启了邮箱验证。使用工单页面显示的回复地址注册 Mattermost 用户后，Mattermost 会向该地址发送真正的验证邮件。目标的 Postfix 配置将符合数字工单编号格式的收件人路由到 `osticket:` transport。transport adapter 解析邮件并调用：

```text
/var/www/osticket/api/pipe.php
```

osTicket 的邮件管线会将这封邮件作为对应工单的新线程条目保存。玩家再使用创建工单时的联系邮箱和工单编号访问 Ticket Status，就能在原工单线程中读取 Mattermost 发来的完整验证链接。提取链接中的 token 并在 Mattermost 页面完成验证后，新账户就被视为已经验证邮箱。

这条路径成立的原因不是 SMTP 本身存在漏洞，而是系统把“能够读取访客工单线程”错误地等同于“能够控制工单编号对应的邮件地址”。邮箱验证原本要建立的是独立的邮箱控制证明；当邮件别名由可预测的工单编号派生、且邮件又回流到访客可访问的工单时，这个证明就失去了独立性。

验证账户后，进入公开的 Delivery 团队并打开 Internal 频道。频道中的内部消息包含本阶段 Web Flag，以及后续主机访问所需的运维线索。通过 Mattermost 正常界面或其已验证会话读取频道消息，取得本阶段 Flag。

本阶段由玩家侧 E2E 验证：测试创建真实工单、注册 Mattermost 用户、从工单线程读取真实验证邮件、提交 token、加入公开团队和频道，并从频道消息中取得与发布 Manifest 一致的 Flag。测试没有通过数据库查询或容器文件系统读取该 Flag。

### 根因与修复

邮件验证的安全属性取决于验证邮件是否送达一个由注册者独立控制的邮箱。不能仅凭用户提供的地址格式、业务编号或应用内部生成的别名就推定所有权。修复时应让验证邮件只发送到独立验证过的外部地址；如果业务必须提供工单回复地址，则应使用不可预测的高熵令牌，并避免把投递到该地址的邮件直接暴露给可由同一访客凭工单编号访问的线程。邮件网关也不应仅凭收件人别名就把任意发件人重写为工单所有者。

此外，Postfix 的动态收件人规则应限制为精确的工单别名格式，不应为了让邮件“能投递”而关闭全局收件人验证或开放任意中继。本 Lab 的 transport 只允许匹配数字工单地址，并继续使用 osTicket 的正式邮件管线。
<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第二阶段：maildeliverer 的 User Flag

### 从内部协作记录取得主机入口

上一阶段取得的 Mattermost Internal 频道不仅保存了 Web Flag，也包含运维人员的工作信息。频道消息公开了用于邮件投递维护的账户凭据：

```text
maildeliverer:Youve_G0t_Mail!
```

这是一个主机账户凭据，而不是 Mattermost 的登录口令。将服务枚举得到的 SSH 端口与该账户关联，使用 OpenSSH 登录：

```bash
ssh maildeliverer@TARGET_IP
```

登录后先确认当前身份和主机环境：

```bash
id
hostname
pwd
```

当前身份应为普通用户 `maildeliverer`，并非 Web 服务账户或系统管理员。User Flag 位于该用户自己的主目录：

```bash
cat /home/maildeliverer/user.txt
```

取得的内容对应本阶段 User Flag。

### 根因与修复

这一步不是 SSH 协议漏洞。真正的问题是内部协作频道把可直接用于主机登录的运维凭据发布给了能够通过前一阶段进入团队的普通注册用户。聊天平台中的团队成员身份与主机运维身份没有得到充分隔离。

应避免在普通成员可访问的频道中发布长期有效的 SSH 密码；运维凭据应通过受控密钥管理和最小权限访问分发。主机账户宜使用独立 SSH 密钥或短期凭据，并限制其可访问的服务与文件范围。即使业务人员确实需要读取运维公告，也不意味着他们应同时获得可交互的主机登录能力。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第三阶段：Linux Root Flag

### 从 Mattermost 配置发现数据库凭据

当前已经拥有 `maildeliverer` 的 SSH 会话。检查 Mattermost 的部署配置：

```bash
cat /opt/mattermost/config/config.json
```

配置中的 `SqlSettings.DataSource` 是 Mattermost 连接 MariaDB 时使用的数据源字符串。它包含数据库用户名、口令、监听地址和数据库名称。这里的数据库监听地址为本机回环地址，因此不需要也不应把数据库端口暴露到外部网络。

使用配置中披露的数据库凭据连接本机 MariaDB，并查询 Mattermost 的真实用户表：

```bash
mysql -h127.0.0.1 -u mmuser -p mattermost
```

在提示符中输入配置文件中对应的数据库口令，然后查询 root 用户的哈希：

```sql
SELECT Username, Password
FROM Users
WHERE Username = 'root';
```

`Password` 字段保存的是 bcrypt 哈希，而不是明文口令。bcrypt 是带有盐值和可调计算成本的密码哈希算法；它的设计目标是提高每次候选口令验证的成本。因此，取得哈希并不等于直接获得 root 密码。

### 根据口令规律离线恢复哈希

Internal 频道还给出了 root 账户口令的构造规律：基础短语后面追加两位数字。将从数据库取得的 bcrypt 哈希保存到本地文件，并只针对这 100 种候选值构造离线字典。可以使用 Hashcat 的 bcrypt 模式：

```bash
hashcat -m 3200 root.hash candidates.txt
```

也可以使用支持 bcrypt 的 John the Ripper 版本。这里的验证完全在攻击端本地进行；每个候选值都与数据库中的 bcrypt 哈希比较，不需要向 Mattermost 或 SSH 反复尝试登录。

恢复出的口令为：

```text
PleaseSubscribe!21
```

该口令与频道披露的基础短语及两位数字规则一致。

### 通过本地身份切换取得 Root

Mattermost root 用户与 Linux root 账户复用了同一口令。使用已恢复的口令执行本地身份切换：

```bash
su - root
id
cat /root/root.txt
```

成功后，`id` 应显示有效用户为 UID 0。读取 `/root/root.txt` 即可取得 Root Flag。

本阶段 E2E 从已验证的 `maildeliverer` SSH 立足点开始，读取实际 Mattermost 配置、连接目标本机 MariaDB、提取真实 bcrypt 哈希、按频道线索离线恢复口令，并通过真实 `su` 认证取得 Root Flag。它没有直接读取 Root Flag 文件，也没有借助容器管理权限。

### 根因与修复

低权限用户能够读取包含数据库口令的 Mattermost 配置，使其获得访问应用数据库的能力。数据库中 root 用户的 bcrypt 哈希又因口令规律较弱而能够被离线枚举。最后，应用管理员口令与 Linux root 口令复用，使应用层凭据恢复直接跨越到操作系统最高权限。

配置文件应仅对 Mattermost 服务账户和必要的管理员开放读取；数据库账户应采用最小权限，避免低权限主机账户能够访问其连接秘密。应用账户与操作系统账户必须使用独立的高熵口令，尤其不能复用 Linux root 的认证凭据。对于必须保留的数据库密码，应通过受限文件权限或专门的秘密管理机制提供，而不是放在所有本机用户都可读取的配置文件中。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 全链回顾

Delivery 的攻击链跨越了三种不同的信任边界：访客工单与邮箱验证之间的身份边界、内部协作成员与主机运维账户之间的权限边界，以及应用配置与 Linux root 身份之间的秘密管理边界。每个阶段都依赖上一阶段提供的真实立足点，但都需要单独跨越新的业务或操作系统权限边界。
