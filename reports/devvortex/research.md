# Devvortex — Research Notes

## 原题范围与公开资料

Devvortex 原题是 HTB Linux 机器。公开 Writeup 对 Web 初始访问路径的描述基本一致：

1. 对 HTTP 服务执行虚拟主机枚举，发现开发站点；
2. 通过该站点的 robots.txt、管理入口和公开元数据识别 Joomla；
3. 确认 Joomla 4.2.6；
4. 利用 CVE-2023-23752 访问控制缺陷读取 Web Services 配置；
5. 从配置中获得数据库连接凭据，并发现其被 Joomla Super User 账户复用；
6. 通过 Cassiopeia 模板文件编辑功能取得 www-data 执行上下文；
7. 原题随后继续通过数据库账户、logan 用户和 sudo apport-cli 完成 Linux 用户与 Root 阶段。

本仓库当前 Devvortex Lab 明确只复现 Web 初始访问路径，到 www-data 和 Web Flag 为止。它不包含 SSH、logan、Apport 或 Root 阶段；这些不是当前 Challenge 的前置条件，也不应出现在玩家题面中。

## 漏洞来源核对

### CVE-2023-23752

Joomla 官方公告将 Joomla 4.0.0 至 4.2.7 列为受影响版本，根因是 Web Services 端点的访问控制检查不正确，修复版本为 4.2.8。

- Joomla! Project: [20230201 — Core — Improper access check in webservice endpoints](https://developer.joomla.org/security-centre/894-20230201-core-improper-access-check-in-webservice-endpoints.html)
- NVD: [CVE-2023-23752](https://nvd.nist.gov/vuln/detail/CVE-2023-23752)
- CVE Program: [CVE-2023-23752](https://www.cve.org/CVERecord?id=CVE-2023-23752)

因此，4.2.6 确实落在官方受影响范围内。Writeup 将问题描述为 Web Services 端点访问控制不正确，没有把 \`public=true\` 或 Accept 请求头误写成漏洞本身。

### robots.txt

Joomla 官方文档说明标准 robots.txt 会列出管理目录、API 和其他系统目录的 Disallow 规则。这些规则只是爬虫排除指令，不构成访问控制。

- Joomla Documentation: [Robots.txt file](https://docs.joomla.org/Robots.txt)
- Joomla 4.2.6 source: [robots.txt.dist](https://github.com/joomla/joomla-cms/blob/4.2.6/robots.txt.dist)

官方 4.2.6 源码中提供的是 \`robots.txt.dist\`，其中包含 \`/administrator/\` 和 \`/api/\`。原题公开 Writeup 也普遍把 robots.txt 作为目录发现线索。本仓库采用手动初始化 Joomla 数据库的方式，没有运行标准安装器，因此需要在镜像构建时将该标准文件以 \`robots.txt\` 名称部署，才能保留正常安装后的公开行为。

## CVE-2023-23752 的源码级根因

对照 Joomla 4.2.7 与 4.2.8 的源码差异后，可以明确定位到 API 路由变量合并：

1. \`plugins/webservices/config/config.php\` 为 GET \`v1/config/application\` 路由设置 \`public => false\`。
2. Joomla 4.2.7 的 \`libraries/src/Router/ApiRouter.php::parseApiRoute()\` 先读取路由默认值，再执行 \`array_merge($vars, $query)\`。查询字符串中的同名 \`public\` 键会覆盖路由默认值。
3. \`libraries/src/Application/ApiApplication.php::route()\` 在路由变量的 \`public\` 为 \`false\` 或未设置时要求 API 登录；若该值被客户端覆盖成 \`true\`，身份验证检查就会被跳过。
4. Joomla 4.2.8 在合并前从客户端查询参数中移除 \`public\`，使该标志只能由服务器端路由定义控制。

因此，准确根因是**客户端查询参数覆盖了服务端 API 路由的访问控制默认值**，而不是 Accept 请求头本身，也不是 Joomla 所有 API 都天然公开。

源码对照：

- [Joomla 4.2.7 — Config Web Services 路由定义](https://github.com/joomla/joomla-cms/blob/4.2.7/plugins/webservices/config/config.php)
- [Joomla 4.2.7 — ApiRouter.php](https://github.com/joomla/joomla-cms/blob/4.2.7/libraries/src/Router/ApiRouter.php)
- [Joomla 4.2.7 — ApiApplication.php](https://github.com/joomla/joomla-cms/blob/4.2.7/libraries/src/Application/ApiApplication.php)
- [Joomla 4.2.8 — 修复后的 ApiRouter.php](https://github.com/joomla/joomla-cms/blob/4.2.8/libraries/src/Router/ApiRouter.php)

## 公开 Writeup 对照

以下公开资料用于核对原题攻击路径、观察点和权限差异；它们不是当前 Lab 的测试证据：

- RustBelt RedTeam Forge: [Devvortex write up](https://forge.b7h30.com/CTF/HTB/Devvortex/devvortex%20write%20up/)。包含 Host 虚拟主机枚举、robots.txt、Joomla 版本、配置泄露、凭据复用和 Cassiopeia 文件编辑。资料特别指出 index.php 不可写而 error.php 可写。
- Persecure: [HTB: Devvortex](https://persecure.info/2026/11/14/htb-devvortex/)。给出原题从 Host 枚举、Joomla API 配置泄露到模板 Web Shell、MySQL、logan 和 Apport 的完整链。
- Project NullByte: [HTB Devvortex Walkthrough](https://projectnullbyte.com/article/hack-the-box-devvortex-walkthrough)。也记录了 index.php 不可写、error.php 可写，以及通过错误模板取得 www-data 的过程。

公开资料在模板文件保存方式和触发 error.php 的方式上存在细节差异。因此，当前 Lab 不直接照搬某一篇 Writeup 的命令，而以官方 Joomla 4.2.6 组件、当前 Nginx/PHP-FPM 配置和独立 E2E 的真实结果为准。

## 复现边界

- Joomla 4.2.6 使用官方发行包，不以模拟 API 或自制 CMS 替代。
- CVE-2023-23752 的配置读取行为来自真实 Joomla Web Services 端点。
- 数据库账户与 Joomla Super User 的密码复用是当前 Lab 的显式初始化数据，不是 Joomla 的默认行为。
- Cassiopeia 模板编辑器是 Joomla 的正常高权限管理功能；只有先取得有权编辑模板的账户，才能滥用它写入 PHP。
- PHP-FPM 以 www-data 运行，因此模板代码执行得到的是 www-data，不是 root。
- 当前 Lab 的公开企业展示页面使用公开模板重建，不声称拥有 HTB 原始私有站点源码。
