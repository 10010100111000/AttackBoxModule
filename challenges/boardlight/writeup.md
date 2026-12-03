# BoardLight — 全链题解

> 和 `BoardLight Web` 共享唯一的 `boardlight` 镜像；含 Web / User / Root 三个阶段。正式交付状态及实测证据统一维护于 `labs/boardlight/README.md`。

## 1. 公开业务站点与 CRM

从 `http://boardlight.trytopwn.test/` 开始浏览普通公司站点。HTTP 虚拟主机枚举发现 `crm.boardlight.trytopwn.test`。将新主机名映射到靶机 IP 后，可识别真实的 Dolibarr 17.0.0。验证原题的弱默认登录 `admin / admin`，接着审计 Website 内容管理模块。

Dolibarr 17.0.0 的 CVE-2023-30253 与 PHP 标签过滤绕过有关。玩家必须在 Dolibarr 原生业务流程中创建、编辑并预览动态网站页面；本地训练环境未增加模仿该漏洞的额外 PHP 接口。得到 `www-data` 的执行权限后，读取 `/var/lib/boardlight/web.txt`。

## 2. 服务账户到普通用户

在 Web 立足点检查应用配置 `/var/www/html/conf/conf.php`，获得数据库连接账户及密码；它同时被 Linux 账户 `larissa` 使用。该链模拟原题实际存在的凭据复用，而不是在 Challenge 正文直接公布凭据。

枚举主机的 OpenSSH 端口并使用该密码以 `larissa` 登录，访问 `/home/larissa/user.txt` 获得普通用户阶段的 Flag。

## 3. 真实本机权限边界

使用普通用户身份审查 SUID 文件，定位 Enlightenment 提供的真实 `enlightenment_sys` 二进制。这一版本属于 CVE-2022-37706 影响范围：本地文件路径处理中的错误可能令 SUID helper 以 root 权限执行操作。系统管理员 Flag 位于 `/root/root.txt`，权限为 root-only，不能直接通过普通文件读取取得。

本实现不使用容器逃逸、宿主机挂载或任意编写的提权替身。出于训练环境的阶段隔离，实际 SUID helper 的访问组限制为 `larissa`，防止绕过 SSH 阶段直接从 Web 账户触发该本机入口；该权限配置与原机存在差异。必须验证 helper 的真实版本、SUID 位和普通用户可执行性，实际提权可利用性需通过独立复测证明。

## 4. 复刻差异与参考

- 真实组件：上游 Dolibarr 17.0.0、Ubuntu 20.04 PHP 7.4、MariaDB、OpenSSH 和 Enlightenment。
- 宣传站是根据公开页面/路由重建的业务外观，不是宣称获取了原题未公开源码。
- Web Flag 是专项 Challenge 新增的服务账户目标；原题核心目标是 User/Root。
- Flag 由版本化的镜像构建种子给出，每次容器启动保持一致；Challenge Quiz 答案和版本 Manifest 同步。
- https://0xdf.gitlab.io/2024/09/28/htb-boardlight.html
- https://www.hackthebox.com/machines/boardlight
- https://nvd.nist.gov/vuln/detail/CVE-2023-30253
- https://nvd.nist.gov/vuln/detail/CVE-2022-37706

## 5. 安全与隔离

这是故意部署旧组件的授权训练环境。生产部署不应使用此镜像，靶机应置于与管理面和宿主机隔离的网络，关闭无关出口，并由平台正常回收。Worker 的部署/调度不在本仓库 Lab 实现范围内。
