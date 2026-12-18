# HTB Codify — 单容器 Linux 靶机

**状态：Web → User 与 sudo → Root 两阶段已有分项 CI；本审查分支新增连续 Web → User → Root 玩家链验收，待 CI 复验。** 当前工作分支为 `lab/htb-codify`，已通过 PR [#232](https://github.com/10010100111000/AttackBoxModule/pull/232) 合并 main（c9e37cf8eae1b83e8b97974ffa0b427bcb236884），GHCR 镜像已发布。

## 来源与真实性

- 官方靶机：[HTB Codify](https://www.hackthebox.com/machines/codify)，Linux / Easy，发布于 2023-11-04。
- 主要技术参考：[0xdf — HTB Codify](https://0xdf.gitlab.io/2024/04/06/htb-codify.html)，用于核对原始页面、服务指纹、Contact SQLite 数据库、sudo 备份脚本和进程参数泄露路径。
- 漏洞依据：[vm2 GHSA-ch3r-j5x3-6q2m / CVE-2023-30547](https://github.com/patriksimek/vm2/security/advisories/GHSA-ch3r-j5x3-6q2m)。vm2 3.9.16 是真实受影响版本，3.9.17 已修复。
- 原始 Codify 编辑器的完整源码仓库没有找到，因此普通页面和 Express 包装层依据公开证据重建；**vm2 3.9.16 使用上游真实 npm 包，漏洞没有用模拟代码替代**。
- 0xdf 记录了多个可影响 vm2 3.9.16 的 CVE。本 Lab 选 CVE-2023-30547 作为唯一 CI 主验证路径，不把多个 CVE 拼成额外 Flag 阶段。
- 公开技术记录中原站有 Home、About、Limitations、Editor 四个页面，目录枚举没有发现其他有价值的公开页面。TryToPwn 额外加入 Examples 和 Support 两个轻量浏览入口作为兔子洞；它们是本项目的补充内容，不冒充原题页面。
- 原始 `/var/www/contact` 应用没有对外运行，但源码和 SQLite 数据库存在于文件系统中。本 Lab 保留其“非运行状态”，不额外开放伪造的 Contact Web 服务。

## 单容器结构

```
Debian 12-slim Docker target
  TCP/80    Apache reverse proxy -> Express :3000
  TCP/3000  Node.js JavaScript Playground
  TCP/22    OpenSSH -> joshua
  TCP/3306  MariaDB（仅容器内部，不发布到宿主机）
  files     /var/www/contact/tickets.db 与未运行的 Contact 源码
```

- 只使用一台 Linux Docker 靶机，不使用 Docker Compose。
- 不启用 privileged，不挂载 Docker socket，不共享宿主机 namespace。
- 不涉及容器逃逸；vm2 逃逸后的身份是容器内的低权限 `svc`。
- Docker 只发布 22、80、3000 端口；3306 不发布。
- Apache 只有一个 HTTP VirtualHost，玩家可直接通过靶机 IP 的 TCP/80 访问；不需要配置 `codify.test` hosts 映射。

## 攻击路径与 Flag

1. **Web → User**
   - 访问 JavaScript Playground。
   - 利用真实 vm2 3.9.16 的 CVE-2023-30547 逃逸到 `svc`。
   - 读取未运行的 Contact 应用源码和真实 SQLite 数据库。
   - 提取 Joshua 的 bcrypt Hash，使用 Hashcat mode 3200 恢复密码。
   - 通过 OpenSSH 登录 `joshua`，读取 User Flag。

2. **User → Root**
   - 检查 sudo 授权的 `/opt/scripts/mysql-backup.sh`。
   - 利用未引用的 Bash pattern comparison 接受通配符输入。
   - 利用真实 MySQL 兼容客户端把 DB_PASS 作为 `-p` 命令行参数传递；玩家可通过进程监控工具观察该参数。
   - 将该凭据复用于本机 root 账户，读取 Root Flag。

只有两枚真实 Flag：`joshua` 的 User Flag 和系统 Root Flag。中间的 `svc` 不额外放置人为 Flag。

## 普通业务、页面与兔子洞

| 页面 / 功能 | 路由 | 来源与用途 | CI |
|---|---|---|---|
| 首页 | GET / | 原题页面；Playground 介绍与导航 | PASS |
| About | GET /about | 原题页面；介绍运行环境与 vm2 版本 | PASS |
| Limitations | GET /limitations | 原题页面；展示允许和禁止的 Node.js 模块 | PASS |
| Editor | GET /editor | 原题页面；编辑并执行普通 JavaScript | PASS |
| 执行接口 | POST /run | 使用真实 vm2 3.9.16 执行代码并返回结果 | PASS |
| Examples | GET /examples | TryToPwn 补充页面；字符串、运行环境和 crypto 示例 | PASS |
| Support | GET /support | TryToPwn 补充页面；使用说明、执行限制和工单迁移信息 | PASS |
| 静态资源 | /style.css、/editor.js | 加载编辑器样式和前端脚本 | PASS |
| 直接编辑器入口 | TCP/3000 | 不经过 Apache 直接访问 Express | PASS |

六个页面在 Apache 80 和 Express 3000 均可访问。CI 会解析页面中的所有站内链接并逐个请求，检查链接目标正常返回 HTTP 200；不会让可点击的站内入口落到 404 / 503。

已验证正常执行、console 输出、允许模块、拒绝 `fs` / `child_process`、空输入、24,000 字符上限，以及 vm2 五秒执行超时。

## Contact SQLite 数据

原始文件系统中存在 `/var/www/contact/index.js`、`package.json`、模板和 `tickets.db`，但原题没有将该应用配置为运行中的 3001 端口服务。数据库包含 `tickets` 和 `users` 表，其中保存 Joshua 的 bcrypt Hash。本 Lab 在镜像构建时生成真实 SQLite 数据库并保留原题的非运行状态。

## Root 备份任务与数据库

原始 `/opt/scripts/mysql-backup.sh`：
- 从 `/root/.creds` 读取数据库密码。
- 使用未引用的 Bash pattern comparison 校验输入。
- 启动 `mysql` / `mysqldump` 并把密码作为命令行参数传递。

MariaDB 10.11.19 是原题 MySQL 服务版本未知时采用的真实兼容实现，**不是对原始 MySQL 版本的断言**。为减小最终镜像，MariaDB 完整 client 仅存在于构建阶段；最终镜像只复制运行攻击链所需的 `mariadb`、`my_print_defaults` 和 `mariadb-dump`，再提供原题使用的 `mysql`、`mysqldump` 命令路径。

## 镜像与资源

| 版本 | 镜像大小 | 说明 |
|---|---:|---|
| 最初 Ubuntu 22.04 | 577,400,631 bytes | 初版可构建，但镜像偏大 |
| Debian 12 初版 | 360,219,299 bytes | MariaDB 初始化工具不完整，启动失败 |
| 当前最终版 | **358,927,710 bytes（约 342.3 MiB）** | 精简 MariaDB 客户端后，完整攻击链与六页链接检查通过 |

最新完整 E2E CI 的运行快照约为 **103.2 MiB 内存、84 PIDs**；内存随测试阶段略有波动。

原先约 200 MB 是优化目标，**当前没有达到**。保留真实 MariaDB、Apache、OpenSSH、Node.js 和 SQLite 攻击路径后，镜像约 359 MB。没有为了压缩镜像而把真实服务替换成模拟程序。

## 验收结果

- Docker 镜像构建与健康检查：PASS
- 原题四个页面与 TryToPwn 两个补充页面：PASS
- 六个页面的全部站内链接：PASS，均返回 HTTP 200
- Apache 80 与直接 Express 3000 的六个页面：PASS
- 静态资源、JavaScript 正常执行、模块白名单和拒绝机制：PASS
- 空输入、输入长度限制、vm2 超时：PASS
- 真实 vm2 3.9.16 / CVE-2023-30547 沙箱逃逸：PASS
- SQLite Hash 提取与 Hashcat mode 3200：PASS
- SSH joshua 与 User Flag：PASS
- sudo Bash Glob、真实备份执行、DB_PASS 的 `-p` 参数构造与 Root 凭据复用：PASS
- 凭据复用、su root 与 Root Flag：PASS
- 同一容器重启后普通业务、SSH、两枚 Flag：PASS
- Flag Manifest 与 Challenge `quiz.answer` 一致性检查：PASS

CI 入口：
- [Codify 连续玩家攻击链 E2E](https://github.com/10010100111000/AttackBoxModule/actions/workflows/codify-e2e.yml)
- [Codify 普通业务与重启 Smoke](https://github.com/10010100111000/AttackBoxModule/actions/workflows/codify-smoke.yml)
- [Codify sudo → Root 独立验收](https://github.com/10010100111000/AttackBoxModule/actions/workflows/codify-root-stage.yml)

最新通过记录：
- E2E：[#47564442575](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564442575)
- Smoke：[#47564442523](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564442523)
- Root：[#47564442553](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564442553)
- 课程目录：[#47564809585](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564809585)
- Writeup 同步：[#47564809633](https://github.com/10010100111000/AttackBoxModule/actions/runs/47564809633)

## 验收边界与已知偏差

Root CI 检查原始脚本确实将 `DB_PASS` 作为附带 `-p` 参数传给 `mysql` / `mysqldump`，并实际执行备份和 Root 凭据复用。CI 不以短暂进程 argv 的竞态捕获作为通过条件；玩家侧的进程监控观察仍是预期解题步骤。

- 原始完整 Editor 源码没有找到，普通 UI 与 Express 路由是证据驱动的重建。
- 原始 Node.js / Express 补丁版本没有可靠证据；Node 18.20.8、Express 4.18.2 是重建选择。
- 原题指纹为 Ubuntu 22.04、Apache 2.4.52、OpenSSH 8.9p1；为减小镜像，当前采用 Debian 12-slim，Apache / OpenSSH 系统包版本因此不同。
- 原题 MySQL 精确版本未知，使用 MariaDB 10.11.19 兼容实现并明确披露。
- 约 200 MB 的镜像目标尚未达成。
- Examples / Support 是 TryToPwn 为补足浏览体验添加的页面，不是原题页面的还原。

## Git 状态

- 来源分支：`lab/htb-codify`
- PR：[ #232 ](https://github.com/10010100111000/AttackBoxModule/pull/232) 已合并
- main 合并提交：`c9e37cf8eae1b83e8b97974ffa0b427bcb236884`
- GHCR 最新标签：`ghcr.io/10010100111000/attackbox-labs:codify-latest`
- GHCR 不可变标签：`ghcr.io/10010100111000/attackbox-labs:codify-sha-c9e37cf8eae1`
- Digest：`sha256:67ce1fd6696b34b8b32dcbbb3f7a7b7a24e983fdd4f7c37c34cde78e619a9b59`
- 完整攻击链、普通业务、重启持久性、课程目录、Writeup 和 GHCR 发布均通过。
- 不涉及 Worker 部署。
