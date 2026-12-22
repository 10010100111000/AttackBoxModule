# PermX Source Lock

## 原题证据与重建组件

| 组件 | 原题 / 上游依据 | 当前重建方案 | 差异与说明 |
|---|---|---|---|
| OS | HTB PermX 为 Ubuntu 22.04 Linux 靶机 | `ubuntu:22.04` | 发行版系列一致；原始完整 VM 不可获得 |
| Apache | 0xdf 与公开 Walkthrough 记录为 Ubuntu 22.04 的 Apache 2.4 | Ubuntu 22.04 仓库 `apache2` 2.4.52 | 通过 CI 记录最终包修订号 |
| PHP | 原题使用 Apache + mod_php 8.1 | `libapache2-mod-php8.1` / `php8.1-cli` | 通过 CI 记录最终包修订号 |
| Chamilo | 原题 `lms` 暴露 Chamilo 1.11.24 `bigupload` 目录与未授权上传（CVE-2023-4220） | 固定上游 1.11.24 的真实 `bigupload/inc/bigUpload.php` 与 `main/install/version.php`，配最小兼容桥接 | 不引入完整 Chamilo 1.3 GB 归档；门户、官网和种子业务数据独立重建 |
| MariaDB | 原题使用 MariaDB 10.6 | Ubuntu 22.04 `mariadb-server` 10.6 系列 | 仅监听 `127.0.0.1`，不作为玩家暴露端口 |
| OpenSSH | 原题公开端口提供 SSH，使用复用配置口令的 `mtz` 账户 | Ubuntu 22.04 `openssh-server` 8.9p1 | 通过 CI 记录最终包修订号；不定制版本 |
| `acl.sh` | 0xdf 记录 `/opt/acl.sh` 由 `mtz` 免密 sudo 执行 `setfacl`，仅限制参数为 `/home/mtz/*` 且不含 `..` | 按可观察行为重建 `system/acl.sh` | 不是上游二进制文件；保留符号链接跟随与参数检查缺陷 |
| 清理任务 | 公开 Writeup 记录每 3 分钟恢复系统文件、移除 ACL 与 `/home/mtz` 符号链接 | `/etc/cron.d/permx-cleanup` 调用 `/opt/permx/reset.sh` | 根据行为重建；恢复内容来自 `/root/backup` |

最终容器内包版本与独立玩家验收结果在 CI 通过后回填。

## 固定上游文件

以下文件直接取自 Chamilo 1.11.24 对应路径，未修改：

| 仓库路径 | 上游路径（tag `v1.11.24`） | 行数 | SHA-256 |
|---|---|---:|---|
| `app/chamilo/main/inc/lib/javascript/bigupload/inc/bigUpload.php` | `main/inc/lib/javascript/bigupload/inc/bigUpload.php` | 364 | `f2b0cc740041dc1ba97a8382214d2a9bd2941928af518edadd56a06a8c81144d` |
| `app/chamilo/main/install/version.php` | `main/install/version.php` | 22 | `92c8abc9090b1b6047626977d75968269f0b39d0e9903b827031bb8a43be096` |
| `app/chamilo/main/inc/lib/javascript/bigupload/README.md` | `main/inc/lib/javascript/bigupload/README.md` | 53 | `ef8dbcad215192b56ff8360f2b0ffcab0aa9eb0c42da424873f46ebc7c71a41e` |
| `app/chamilo/README.md` | `README.md` | 207 | `233458e9889fc6c0799116e9e404f99d2d2520c38a745106735ad34caf047026` |

SHA-256 以仓库提交的 LF 内容计算，与 upstream `v1.11.24` GitHub Contents API 返回字节一致。

Chamilo 上游项目使用 GPLv3；上述文件保留其原始许可声明。其余门户页面、兼容桥接、静态官网、数据库种子与测试为本 Lab 独立实现。

## 真实漏洞机制与行为核对

- `bigUpload.php` 顶部相对引入 `../../../../global.inc.php`，解析到 `/var/www/chamilo/main/inc/global.inc.php`；兼容桥接定义 `SYS_CODE_PATH` 为 `/var/www/chamilo/main/`，使 `api_get_path(SYS_CODE_PATH).'work/work.lib.php'` 解析到真实存在的 `main/work/work.lib.php`。
- `BigUploadResponse::postUnsupported()` 直接调用 `move_uploaded_file($tempName, $this->getMainDirectory().$name)`，没有认证、扩展名白名单或目录限制。`MAIN_DIRECTORY` 为 `../files/`；在 Apache mod_php 下当前工作目录为脚本所在目录，目标写入 `/var/www/chamilo/main/inc/lib/javascript/bigupload/files/`。该写入位置与可执行性由真实容器的独立 E2E 验证。
- `files/` 目录由 `www-data:www-data` 持有且可写，Apache 会在该目录执行上传的 `.php` 文件，执行身份为 `www-data`。
- `app/config/configuration.php` 权限为 `root:www-data 0640`，Apache 服务账户可读，其中数据库口令与原题一致被 `mtz` 复用为 SSH 口令。该文件是题目刻意保留的配置泄露目标；在最终运行镜像中，这个明文数据库/SSH 复用凭据仅应出现在该配置文件，SSH 账户本身只写入 SHA-512 crypt 哈希。
- `/var/www/.private/service.flag` 位于 `www-data` 私有目录，仅服务账户可读；静态官网文档根与 LMS 文档根均不能直接映射该路径。
- `/opt/acl.sh` 校验参数数量为 3，拒绝目标既不匹配 `/home/mtz/*` 又包含 `..` 的路径，并用 `[ -f "$target" ]` 检查普通文件；符号链接会跟随到 `/etc/sudoers` 等 root 文件，随后 `sudo setfacl` 对其设置 ACL。
- 清理任务每 3 分钟从 `/root/backup` 恢复 `passwd`、`shadow`、`sudoers`、`crontab` 与清理配置，清除相关 ACL 和 `/home/mtz` 下新符号链接，因此 Root 阶段存在真实时间窗口。
- 官网与 LMS 的页面、样式、脚本、图片、课程、公告、文档、用户与选课数据均为正常业务内容；未添加测试专用结果接口。

## Flag Manifest

- Manifest：`flags/releases/0.1.0.json`，`schema_version=1`，`lab=permx`，`version=0.1.0`。
- Flag keys：`www_data`、`user`、`root`。
- 每个值同时存在于 `flags/<key>.txt`、Manifest、对应 Challenge Flag Quiz，三者由 `tests/manifest_check.py` 和仓库级 `scripts/validate_web_curriculum.py` 校验。
- 三枚 Flag 都是 TryToPwn 训练环境设置的版本化值；原始 HTB 机器 Flag 不在本仓库中，也不被复用。

## 构建与运行时凭据边界

- Flag 种子通过只读 BuildKit bind mounts 传入最终构建步骤，不先 `COPY` 到可读镜像层再删除；`.dockerignore` 排除 `tests/` 与 `flags/releases/`。
- `mtz` 的 SSH 口令在 Dockerfile 构建阶段以 SHA-512 crypt 哈希写入 `/etc/shadow`，不在 Dockerfile、entrypoint、脚本或公开 Challenge 文案中出现明文。
- `configuration.php` 保留原题所需的明文数据库口令（与 SSH 复用口令相同），因为这是 Web 配置泄露到 SSH 凭据复用的必要攻击链。CI 的镜像历史与运行时扫描排除该唯一预期配置文件，并检查 `/etc`、`/opt`、`/home`、`/root` 以及 `/var/www` 其他位置不存在该明文。
- MariaDB 仅绑定 `127.0.0.1`，Docker 端口映射不发布 `3306`。
- 独立 `player_e2e.py` 在 Kali 攻击容器中以非特权用户 `nobody` 运行，只通过目标发布的 HTTP/SSH 端口完成攻击链；不使用 `docker exec`、挂载目标卷或直读目标数据库。

## 验收记录

待 PermX 专用 CI 完成后回填：镜像构建、Healthcheck、Seed 幂等、正常业务、桌面浏览器、Web/User/Root 三个独立干净实例的真实攻击链、重启持久性、镜像体积与运行内存。
