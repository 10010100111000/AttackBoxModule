# MetaTwo Lab

## 原版依据与重建边界

MetaTwo 的利用链由多份独立公开 Writeup 交叉确认：BookingPress 1.0.10 未认证 AJAX SQLi、WordPress Media Library WAV/iXML XXE、从 `wp-config.php` 读取 FTP 配置、FTP mailer 暴露 SSH 凭据，以及 Passpie/PGP 凭据恢复。漏洞条件分别由 BookingPress CVE-2022-0739 与 WordPress CVE-2021-29447 公告支持。

主要来源：

- https://daspsec.com/posts/htb-machines/linux/easy/metatwo/
- https://alvaromoreno39.github.io/PersonalWebPage/writeups/metatwo-htb-easy.html
- https://morimori-dev.github.io/en/posts/htb-metatwo/
- https://ilias1988.me/writeups/hackthebox/machines/metatwo/
- https://github.com/WordPress/wordpress-develop/security/advisories/GHSA-rv47-pc52-qrhh
- https://wpscan.com/vulnerability/388cd42d-b61a-42a4-8604-99b812db2357/

| 组件/事实 | 原版证据 | 当前重建 |
|---|---|---|
| WordPress | 5.6.2 | 5.6.2 |
| PHP | 8.0.24 | 8.0.24 |
| BookingPress | 1.0.10 | 1.0.10 |
| Twenty Twenty-One | 1.1 | 1.1 |
| OS | Debian 11 | Debian Bullseye |
| nginx | 1.18.0 | Bullseye 软件包 |
| OpenSSH | 8.4p1 Debian | Bullseye 软件包 |
| ProFTPD | ProFTPD Debian banner；公开扫描指向 1.3.7a | Bullseye 软件包，仍需核对实际版本 |
| Passpie | 原版 PGP vault 格式与流程已确认，精确包版本未确认 | 当前暂用 1.6.1，属于兼容性选择，不宣称与原版包版本一致 |

原版 WordPress 根目录为 `/var/www/metapress.htb/blog`，数据库名为 `blog`；FTP 用户根目录包含 `blog/` 与 `mailer/`，WordPress 配置使用 `ftp.metapress.htb`、`FTP_BASE=blog/`。当前重建已按这些公开证据调整目录、数据库与 FTP 布局。 原版 `wp-config.php` 的 `DB_HOST` 为 `localhost`；由于本重建将 PHP-FPM 与 Debian MariaDB 放在同一容器但使用不同发行镜像默认 socket 配置，Seed 将其适配为 `127.0.0.1` loopback TCP。这是容器集成差异，不改变 SQLi 或后续攻击链。原版 mailer 文件名在公开 Writeup 中存在文字差异：两份 FTP 目录清单直接显示 `send_email.php`，另有 Writeup 在正文中写作 `send_mail.php`。重建优先采用目录清单所显示的 `send_email.php`；这项来源冲突已保留，不把有歧义的文字记为确定事实。

首页额外文章与 About 页面属于本平台的合理业务重建，不声称是原站逐字复刻。Events 业务使用真实 BookingPress 1.0.10，预置服务为 Startup meeting（30 分钟、免费）；工作日可预约时间为 09:00–17:00 UTC。公开预约接口已完成真实提交、时段占用和数据库记录验证；最新 CI 还会重启整个容器并确认同一预约记录仍存在。

## 上游复用与许可

| 组件 | 上游来源 | 当前版本 | 许可证/复用边界 |
|---|---|---:|---|
| WordPress Core | https://wordpress.org/download/releases/ | 5.6.2 | GPLv2 或更高版本；原版核心发行包 |
| BookingPress | https://github.com/reputeinfosystems/bookingpress-appointment-booking | 1.0.10 | GPLv2 或更高版本；原版插件发行包，版本固定 |
| Twenty Twenty-One | https://github.com/WordPress/twentytwentyone | 1.1 | GPLv2 或更高版本；原版主题发行包 |
| Passpie | https://github.com/marcwebbie/passpie | 1.6.1 | MIT；PyPI 固定版本。原版机器的精确安装包版本未从公开证据确认 |
| PHPMailer | https://github.com/PHPMailer/PHPMailer | 6.6.3 (`9400f305a898f194caff5521f64e5dfa926626f3`) | LGPL-2.1 with GPL Cooperation Commitment；版本日期与原版 FTP `VERSION` 文件线索相符 |
| WP-CLI | https://github.com/wp-cli/wp-cli | 2.10.0 | MIT；官方版本 PHAR，SHA-512 固定并在构建时验证 |
| PHP | https://hub.docker.com/_/php | 8.0.24 FPM Bullseye | PHP License 3.01；官方基础镜像 |
| nginx / MariaDB / OpenSSH / ProFTPD | Debian 11 Bullseye packages | Bullseye 仓库版本 | 各上游许可证以镜像内 Debian copyright 元数据为准；未复制第三方源码 |

页面内容、WordPress Seed、BookingPress 业务数据、nginx/ProFTPD 配置和测试脚本由本仓库重建；没有把自编页面冒充原站源码。原版页面的逐像素截图对齐尚未完成，业务结构以公开 Writeup 和真实组件行为为依据。

## 运行结构

- WordPress 根目录：`/var/www/metapress.htb/blog`。
- MariaDB 数据库：`blog`。
- FTP 根目录：`/var/www/metapress.htb`；`blog/` 指向真实 WordPress 文件树，`mailer/` 提供 `send_email.php`。
- FTP 主机名：`ftp.metapress.htb`，容器内解析到 loopback。
- Nginx、PHP-FPM、MariaDB、ProFTPD、OpenSSH 在一个隔离 Docker 容器内运行；不使用 privileged、宿主机挂载或容器逃逸。
- `scripts/seed.sh` 负责幂等初始化 WordPress、BookingPress、业务数据和受限 manager 用户。
- 首次 Seed 完成后写入实例级状态标记；容器重启只执行运行契约检查，不重置账户密码、Flag、文章或预约业务数据。CI 通过真实 BookingPress 公共接口创建预约，随后重启整个容器，并按 `bookingpress_entry_id` 验证同一预约记录仍存在。
- `entrypoint.sh` 初始化 jnelson、root、FTP 服务账户与真实 Passpie PGP vault。

## 已验证与未完成门禁

最新玩家侧完整链 CI：[#50985988476](https://github.com/10010100111000/AttackBoxModule/actions/runs/50985988476)，提交 `b7889f896904ca18cdd09decbfd73d79adb49684`，通过；Boot diagnostics [#50985988409](https://github.com/10010100111000/AttackBoxModule/actions/runs/50985988409) 也通过。该次运行从公开入口完成了：

1. BookingPress CVE-2022-0739 时间盲注，提取 manager PHPass hash 并完成口令恢复与登录。
2. 通过 WordPress Media Library 上传 WAV，利用真实 iXML 外部 DTD、嵌套参数实体和 PHP file wrapper 读取当前 `wp-config.php`。
3. 从回传配置中提取 FTP 凭据，通过 FTP 获取 mailer 源码，再取得 SSH 登录凭据。
4. 导出 Passpie PGP 私钥和 root.pass，离线恢复私钥口令，解密 Root 凭据，实际执行 `su` 并读取 User/Root Flag。
5. 使用公开 BookingPress 接口提交真实 Startup meeting 预约，重新查询后确认时段已占用；容器重启后按 `bookingpress_entry_id` 验证同一预约记录仍存在。

**已通过的不是容器内部模拟链，而是玩家侧完整攻击链。** Runtime health、Seed、Flag Manifest 与权限检查也通过。预约测试使用真实公开 AJAX 接口，但尚未替代浏览器端的完整交互验收。

仍然阻断正式发布的项目：

1. BookingPress 1.0.10 与 Twenty Twenty-One 1.1 官方下载包的 SHA-256 尚未取得可独立核验的来源；WordPress 5.6.2 已同时校验官方镜像使用的 SHA-1 与可交叉核验的 SHA-512，Passpie wheel 已固定 SHA-256，WP-CLI 2.10.0 PHAR 已固定并验证 SHA-512。
2. 原版 ProFTPD 的 Debian package revision 与原版 Passpie 的精确安装包版本仍缺少足够证据；当前 ProFTPD 1.3.7a 和 Passpie 1.6.1 是有记录的重建选择，不宣称已证明与原机包版本完全相同。
3. 仍需补充浏览器端真实业务交互 E2E，并继续核对前端页面与原版业务行为；当前预约测试验证的是公开 AJAX 接口与持久化，不是浏览器视觉/交互验收。
4. 最终 PR CI 尚未在 Ready 状态下完成；PR #368 仍为 Draft，未合并 main。

镜像清单当前保持 unpublished。只有上述发布阻断项在 PR 最终提交上通过后，才允许将该 Lab 标记完成并进入正式发布。
