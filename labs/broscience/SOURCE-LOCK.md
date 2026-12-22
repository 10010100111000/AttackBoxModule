# BroScience Source Lock

## 原题身份与来源

- 平台：Hack The Box Machines
- 原题：BroScience
- 难度 / 系统：Medium / Linux
- 发布日期：2023-01-07；退役日期：2023-04-08
- 官方机器页：https://www.hackthebox.com/machines/broscience
- 主要公开 Writeup：https://0xdf.gitlab.io/2023/04/08/htb-broscience.html
- 独立交叉参考：https://7rocky.github.io/htb/broscience/
- 近期独立复核：https://ilias1988.me/writeups/hackthebox/machines/broscience/

公开 Writeup 用于核对原题行为与攻击链，不等于原始 VM 镜像或完整源码。当前没有确认可合法复用的原始 PHP 源码仓库；本 Lab 独立重建页面、数据和脚本，不直接复制来源不明的代码或静态资源。

## 原题运行环境证据

| 组件 | 原题证据 | TryToPwn 实现基线 |
|---|---|---|
| OS | Debian 11 Bullseye；OpenSSH Banner 为 8.4p1 Debian 5+deb11u1 | Debian Bullseye 系列 |
| Apache | Apache 2.4.54 (Debian) | Bullseye Apache 包；构建时记录实测 patch |
| PHP | PHP 页面与 PHP 序列化机制 | PHP 7.4 系列；精确原机 patch 未证实 |
| PostgreSQL | PostgreSQL 客户端 13.9 (Debian 13.9-0+deb11u1) | PostgreSQL 13 系列；公开资料没有独立确认原机服务端 patch |
| OpenSSH | OpenSSH 8.4p1 Debian 5+deb11u1 | Bullseye OpenSSH 包；构建时记录实测 patch |
| Cron | Root 定时任务调用 /root/cron.sh，再执行 /opt/renew_cert.sh /home/bill/Certs/broscience.crt | 单容器 cron，以同一路径和参数执行 |

原题 TCP 服务：SSH/22、HTTP/80、HTTPS/443。80 重定向到 HTTPS；未发现额外 VHost。TryToPwn 不使用 *.htb，也不制造无意义 VHost；默认站点可通过平台目标地址访问。

## 原题正常业务范围

- 首页展示健身训练文章，数据来自 PostgreSQL 的 exercises 表。
- exercise.php?id=... 展示文章作者、正文和评论。
- 评论提交需要登录；未登录用户会被引导到 login.php。
- 用户可以注册、登录、激活账户、查看用户资料、更新账户资料及退出。
- 注册页生成激活码并构造激活流程，但邮件发送仍是 TODO；原题没有真正发送激活邮件。
- 登录后设置 PHP Session，并通过 user-prefs Cookie 保存主题偏好。
- 数据库核心表为 users、exercises、comments；用户密码摘要使用应用级 salt。

TryToPwn 保留上述主要页面、注册/激活/登录/文章/评论/资料/账户设置业务和持久化。页面视觉资源独立制作，业务与数据关系以公开证据为准；不只保留漏洞触发接口。

## Web 利用链：文件读取 → 可预测激活码 → PHP 反序列化

### 1. 双重 URL 解码的文件读取

原题入口为 /includes/img.php?path=...。代码先检查未经第二次解码的路径是否包含 ../、etc/passwd 或 .ssh，随后调用 urldecode()，再将结果拼接到 /var/www/html/images/ 并读取文件。HTTP 参数解析已先进行一次 URL 解码，因此双重编码的路径可以绕过过滤并读取 PHP 源码。

原题核心行为：
- 过滤在第二次 urldecode() 之前执行。
- 实际文件读取根目录是 /var/www/html/images/。
- 使用 file_get_contents() 读取目标；PHP 源码以文本形式返回，不执行被读取的 PHP 文件。

### 2. 时间种子激活码

includes/utils.php 中的 generate_activation_code() 使用固定字符集：
abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ1234567890
并以 srand(time()) 初始化 PRNG，随后使用 rand() 生成 32 字符激活码。注册流程把该值写入 users.activation_code；activate.php 通过 code 参数查找并激活账户。邮件发送只有 TODO 注释。

### 3. 已认证 PHP 反序列化 Gadget

get_theme() 仅在 $_SESSION['id'] 存在时读取 user-prefs Cookie，并执行 unserialize(base64_decode($up_cookie))。原题类关系为：

- AvatarInterface 是普通 PHP 类，不是 PHP interface。
- AvatarInterface::__wakeup() 使用反序列化对象中的 tmp 与 imgPath 创建 Avatar，并调用 save(tmp)。
- Avatar::save() 对 tmp 执行 file_get_contents()，再将内容写入 imgPath。
- UserPrefs 是正常主题偏好对象。

因此，攻击者必须先获得已登录会话，再替换 user-prefs Cookie；不能把该 Gadget 改成未认证触发，也不能用其他虚构类关系替代。file_get_contents() 支持的流包装器（如 data://）可作为受控内容来源；写入目标必须是 Web 服务用户可写的真实路径。

### 4. Web Flag（TryToPwn 新增检查点）

原 HTB 目标只有 User 与 Root 系统 Flag。TryToPwn 新增 Web Flag，用于确认玩家确实获得 Web 服务端执行能力。它存放在 PostgreSQL comments 表的一条私有业务记录中，普通文章评论列表不展示该记录。该 Web Flag 是平台新增检查点，不冒充原题 Flag。

## User 利用链：PostgreSQL → Salted MD5 → SSH

- PHP 数据库配置位于 /var/www/html/includes/db_connect.php。
- 原题连接参数：host localhost、port 5432、database broscience、user dbuser；应用 salt 为 NaCl。
- 用户密码摘要为 md5($db_salt . $password)，不是无盐 MD5，也不是 PostgreSQL 自身的密码格式。
- 原题 users 表中 bill 的摘要为 13edad4932da9dbb57d9cd15b66ed104；公开 Writeup 通过 Hashcat mode 20 与字典恢复其密码，并将该密码复用于 SSH。
- SSH 用户为 bill，User Flag 位于 /home/bill/user.txt。

TryToPwn 保留原题数据库账号、salt、摘要算法、bill 的原题摘要、离线字典恢复和 SSH 凭据复用路径。测试字典只保留完成验收所需的小型子集，不携带完整 rockyou.txt；玩家可自行使用标准字典工具完成练习。

## Root 利用链：Cron → 证书检查 → CN 命令注入

- bill 没有 sudo 权限。
- Root 定时任务调用 /root/cron.sh。
- cron.sh 以固定参数执行 /opt/renew_cert.sh /home/bill/Certs/broscience.crt。
- 近期独立复核还观察到 Root 的 /root/webappreset.sh 会周期性清空 Certs 目录；公开证据未给出该脚本的完整内容与精确周期。TryToPwn 以独立清理任务保留这一行为，当前重建周期为每 5 分钟，属于明确记录的实现差异。
- renew_cert.sh 先用 openssl x509 -in ... -noout -checkend 86400 判断证书是否在 24 小时内到期。
- 脚本解析证书 Subject 中的 C、ST、L、O、OU、CN 与 emailAddress，并重新生成证书。
- commonName 由证书 Subject 提取，经过字符串截取后被插入 /bin/bash -c "mv /tmp/temp.crt /home/bill/Certs/$commonName.crt"。第二次 Bash 解析使 CN 中的命令替换被执行。
- 这不是 OpenSSL 本身的漏洞，而是 Root 脚本将不可信证书字段拼接进 Shell 命令造成的命令注入。
- Root Flag 位于 /root/root.txt。

TryToPwn 保留证书有效期条件、Subject 解析、临时证书生成、固定输入文件路径、Root cron 身份和 Bash 二次解析行为，并重建 Certs 目录的周期性清理。E2E 必须通过 bill 的 SSH 会话把证书副本放在清理目录之外，再持续恢复到固定文件名，等待 Root cron 执行；不得由测试直接以 root 运行脚本或读取 Root Flag。

## TryToPwn 重建边界与差异

- 单 Lab、单 Linux Docker 镜像、单容器；容器内运行 Apache/PHP、PostgreSQL、OpenSSH 与 cron。
- PostgreSQL 仅监听 loopback，不映射 5432 给玩家；Web 服务通过真实数据库连接访问。
- HTTP/80 与 HTTPS/443 均保留；HTTP 使用当前 Host 重定向到 HTTPS，避免依赖 *.htb 或强制 VHost。
- Web、User、Root 三个 Flag 中，Web 是新增业务检查点；User/Root 对应原题权限边界。
- UI 以独立实现方式保留核心业务；非关键静态图片与装饰可以简化。若后续对照资料发现核心页面、字段或业务状态缺失，应补齐后再标记完整复刻。
- 原题完整 VM 镜像、原始 dpkg 清单、PHP 精确 patch 与 PostgreSQL 服务端精确 patch 尚未取得；不得宣称字节级镜像复刻。
- webappreset.sh 的公开证据只确认其会周期性清空 Certs；当前 5 分钟周期是为了稳定复现该可观察行为的重建选择，不宣称与原机时间表完全一致。
- 原题公开 Writeup 中的 Flag、注册时间、会话 Cookie 和个人 VPN 地址不作为固定种子。原题公开的 bill 摘要与已公开口令仅用于复现其离线恢复机制；TryToPwn 的 Flag 全部独立生成。
- 不使用容器逃逸、宿主机权限、Docker Socket 或伪造的数据库/SSH 服务。

## 验收重点

- 双重编码读取真实 PHP 源码；普通编码被原过滤拒绝。
- 全新注册后，使用与目标相同 PHP 版本的 PRNG 复现激活码并成功激活；普通未激活账户不能登录。
- 未登录时 user-prefs 不触发反序列化；登录后正确的 AvatarInterface Gadget 才能写入 Web Shell。
- 通过 Web Shell 以 www-data 执行命令，并从 PostgreSQL 私有业务记录取得 Web Flag。
- 从数据库读取 bill 摘要，按 md5(NaCl + password) 离线恢复，并通过真实 SSH 取得 User Flag。
- 通过 SSH 写入有效期小于 24 小时的恶意证书，等待 Root cron 调用 renew_cert.sh，经 CN 命令注入取得 Root 权限并读取 Root Flag。
- 同一条从全新实例开始的完整 Web → User → Root 玩家链，沿途分别断言三个 Flag；不为共享前缀重复启动靶机。
- 正常注册、激活、登录、文章浏览、评论、资料查看/更新、登出及重启持久性均通过。
