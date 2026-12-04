# HTB HackNet — 完整题解

<!-- TTP-WRITEUP:COMMON:BEGIN -->
## 环境与业务模型

HackNet 是一台 Debian 12 Linux 单靶机，运行真实 Django 社交网络、MariaDB、Nginx、Gunicorn 与 OpenSSH。玩家从公开的社区网站开始，目标不是通过额外的测试 API 取旗，而是沿着原有用户资料、点赞视图、Django 缓存和历史数据库备份逐步取得权限。

将目标映射到本地 hosts：

```text
<TARGET_IP> hacknet.trytopwn.test
```

访问 `http://hacknet.trytopwn.test/`。目标仅对玩家提供 HTTP 和 SSH；MariaDB 只监听本机回环地址。正常社交功能包括注册、登录、资料编辑、图片上传、帖子、搜索、Explore、点赞、评论、联系人和私信。

本重建使用 Django 4.2.16 与 MariaDB 10.11。公开资料未给出原机 Django、Python 和 MySQL Server 的精确版本，因此这些属于明确披露的兼容性选择。漏洞机制使用 Django 原生模板引擎、ORM、FileBasedCache 和 Python pickle，不使用模拟服务。

## 五个阶段与 Flag

本 Lab 共五枚固定版本 Flag。Web、Sandy 和 Backup 是 TryToPwn 教学检查点；User 与 Root 保留 Linux 用户和 root 文件边界。

| 阶段 | 真实位置 |
|---|---|
| Web | Mikey 的 SocialUser.moderation_note，经点赞视图暴露 |
| User | /home/mikey/user.txt |
| Sandy | /home/sandy/.local/share/.cache/assessment.marker |
| Backup | 加密 backup02.sql.gpg 中的第 53 条历史消息 |
| Root | /root/root.txt |

CI 的独立玩家路径使用普通攻击端通过 HTTP、SSH 和 SFTP 完成五个阶段。工程检查与玩家取旗分开；不要使用 docker exec、数据库直读或目标文件挂载替代玩家操作。
<!-- TTP-WRITEUP:COMMON:END -->

<!-- TTP-WRITEUP:STAGE:BEGIN web-flag -->
## 第一阶段：Django 模板注入与 Web Flag

### 从点赞视图发现模板注入

公开的 `likes()` 视图会将点赞用户的用户名拼入 HTML 字符串，再交给 Django 的 `engines["django"].from_string()` 编译。用户名因此不只是显示文本，而会被当成 Django 模板源代码执行。

注册一个普通玩家账户，进入资料编辑页面，将用户名改为带唯一标记的模板表达式，例如：

```django
{{ users.values }}
```

打开 `/likes/23`。如果当前账户尚未出现在该帖子的点赞集合中，先正常点赞再重新请求。响应会渲染该帖子的真实 QuerySet。检查输出中的 Mikey 账户记录：

- 用户名：`backdoor_bandit`
- 邮箱：`mikey@hacknet.trytopwn.test`
- 账户凭据：用于后续 Mikey SSH 登录
- `moderation_note`：本阶段 Web 检查点

### 取得 Web Flag

`moderation_note` 是真实 `SocialUser` 记录中的资料字段，不是新增 Flag API。通过点赞视图的模板注入读取该记录，提交其中的 Web 标记：

```text
TTP{y7rlhudjleadxyfk}
```

这是 TryToPwn 教学扩展，不属于原始 HTB 的 User / Root 两枚目标。

**根因：** 应用将用户可控的 username 拼接进模板源码。修复应将用户输入作为模板上下文数据传入，并对输出进行正确转义；不要动态编译包含用户输入的模板字符串。
<!-- TTP-WRITEUP:STAGE:END web-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN user-flag -->
## 第二阶段：Mikey SSH 与 User Flag

上一阶段从真实用户记录中取得 Mikey 的账户凭据。使用 OpenSSH 登录：

```bash
ssh mikey@TARGET_IP
id
```

确认当前 UID 为 1000。读取用户主目录中的 Flag：

```bash
cat /home/mikey/user.txt
```

```text
TTP{m7x4q2k6v5n3p7ra}
```

Mikey 不能读取 Root Flag、root-only seed 文件或 Sandy 的私有 home。该阶段验证的是从 Web 应用用户数据到独立 Linux 账户的凭据复用边界，不是 SSH 协议漏洞。
<!-- TTP-WRITEUP:STAGE:END user-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN sandy-flag -->
## 第三阶段：Django FileBasedCache pickle 反序列化与 Sandy Flag

### 找到真实缓存目录与 Header Registry

以 Mikey 的 SSH 身份检查 Django FileBasedCache：

```bash
stat -c '%U:%G:%a' /var/tmp/django_cache
```

目录由 `sandy:www-data` 所有，权限为 0777；已有缓存文件由 Sandy 创建，Mikey 不能直接修改其内容。Django 的 `/explore` 路由使用 60 秒缓存，FileBasedCache 会在目录中保存页面缓存与 URL 对应的 Header Registry，文件扩展名为 `.djcache`。

### 替换 Header Registry 目录项

先请求正常的 `/explore`，确保缓存已建立。定位该 URL 对应的 Header Registry 文件，将原文件重命名为不以 `.djcache` 结尾的备份名，再在原路径写入格式正确的 Django FileBasedCache 记录：

1. 序列化的过期时间；
2. zlib 压缩的 pickle；
3. pickle reduce side effect 将攻击者 SSH 公钥写入 Sandy 的 `authorized_keys`；
4. 反序列化返回 `None`，让 Django 将其视为缓存未命中并继续正常渲染。

再次请求 `/explore`。成功时应返回 HTTP 200；若返回 500，说明缓存记录格式或副作用不正确。代码在真实 Gunicorn 进程身份 Sandy 下反序列化。

### 使用 Sandy SSH 身份取得 Flag

使用对应私钥登录 Sandy：

```bash
ssh -i sandy_key sandy@TARGET_IP
id
cat /home/sandy/.local/share/.cache/assessment.marker
```

确认 UID 为 1001，并提交：

```text
TTP{bd5arylrndjvuvj2}
```

该 Flag 位于 Sandy 私有 home 的真实文件中。缓存目录每五分钟清理一次，缓存 TTL 为 60 秒；该阶段应在一次性靶机实例中完成。
<!-- TTP-WRITEUP:STAGE:END sandy-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN backup-flag -->
## 第四阶段：GPG 私钥与历史 SQL 备份分析

以 Sandy 身份通过 SFTP 取回：

- `/home/sandy/.gnupg/private-keys-v1.d/armored_key.asc`
- `/var/www/HackNet/backups/backup01.sql.gpg`
- `/var/www/HackNet/backups/backup02.sql.gpg`
- `/var/www/HackNet/backups/backup03.sql.gpg`

使用 `gpg2john` 提取 OpenPGP 私钥的口令哈希，并使用 John the Ripper Jumbo 的 GPG 格式与 RockYou 字典恢复私钥口令。不要将此密钥哈希误当作 Hashcat mode 17010 的输入。

将私钥导入临时 GPG home，解密三个 SQL 快照并比较历史消息：

- backup01 包含 41 条原始历史消息；
- backup02 增加第 47–53 条消息；
- backup03 在 backup02 的基础上增加第 54 条消息。

在 backup02 中，第 53 条消息包含 Backup 检查点，第 50 条消息包含后续 Root 阶段需要的 Linux root 凭据。backup01 不包含这两条新增记录。提交第 53 条消息中的标记：

```text
TTP{aoj3hggcpgi4p5r6}
```

这是 TryToPwn 的教学检查点，必须从解密后的历史快照差异中恢复，不能读取 root-only 文件或当前活动数据库来替代。
<!-- TTP-WRITEUP:STAGE:END backup-flag -->

<!-- TTP-WRITEUP:STAGE:BEGIN root-flag -->
## 第五阶段：凭据复用与 Root Flag

从 backup02 的历史消息差异中恢复 Linux root 口令。该口令被复用于系统 root 账户。使用 SSH 进行真实认证：

```bash
ssh root@TARGET_IP
id
cat /root/root.txt
```

确认当前 UID 为 0，并提交：

```text
TTP{r5n2k7v4m6q3xapb}
```

本阶段不是容器逃逸。它验证的是历史备份中泄露的凭据与 Linux root 账户之间的复用关系。
<!-- TTP-WRITEUP:STAGE:END root-flag -->

## 全链回顾

HackNet 从 Django 模板注入开始，先暴露 Mikey 账户并取得 User，再利用 Django FileBasedCache 的不安全 pickle 反序列化获得 Sandy 身份，最后分析 GPG 加密的历史 SQL 快照，恢复复用的 Linux root 凭据。五个检查点分别对应真实应用记录、Linux 用户文件、Sandy 私有 home、加密备份历史记录和 root-only 文件。
