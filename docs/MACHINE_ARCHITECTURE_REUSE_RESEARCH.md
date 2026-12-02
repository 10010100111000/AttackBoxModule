# 靶机组合与架构复用研究（技术优先模型）

> **历史研究档案，非当前计划：** OS、应用及技术栈复用分析仅作为历史参考，不决定当前选型或部署。 当前状态请查 [web-curriculum.json](../catalog/web-curriculum.json) 和 [main 靶机清单](EXISTING_WEB_LAB_INVENTORY.md)。旧的“下一台”“已完成”“进行中”文字仅代表当时记录，不应据此开新分支或修改发布流程。

> **模型修正（2026-12-02）：** 本文前几轮的 OS / Runtime 分组仅用于实现兼容性分析，不再作为选题主轴。新的选题顺序以攻击技术与 Skill 为先，再选择真实应用和组件，最后评估 OS、Runtime、服务包装与资源成本。完整执行规则见 [NEXT_WEB_LABS_PLAN.md](NEXT_WEB_LABS_PLAN.md) 和 [WEB_MACHINE_SELECTION.md](WEB_MACHINE_SELECTION.md)。

**Updated:** 2026-12-02  
**关联 PR：** #110  
**机器清单：** `catalog/machine-research.json`  
**架构指纹：** `catalog/machine-architecture.json`

## 1. main 去重核对

本轮读取 main 的 `labs/` 目录，当前共有 **32 个 Lab 目录**。机器资源库中有 **25 条 HTB 记录**标记为 `existing_lab`。这 25 条是候选库与 main 的已确认映射；其余 main 目录可能是 PG、自定义或当前索引未覆盖的 Lab，不能反向推断为候选。

当前 PR 的制作队列已暂停且为空，因此没有任何新制作项目与 main 中的 Lab 重复。恢复制作队列时，必须再次做机器身份去重。

### 身份去重规则

- 机器唯一身份使用 `platform:id`，不能只按机器名称。
- HTB Nibbles 与 PG 社区索引中的 Nibbles 是两个来源记录。当前只确认名称相同，尚未确认是否为同一个原始 VM；必须保留两条记录，不能因为名字相同就把 PG 记录标记为 main 已有。
- 跨 HTB、PG、VulnHub/PG Play 的同名记录先分别保留；只有原始镜像、来源或题目身份被证实相同，才建立重复关系。
- 现有 Lab 的映射以 `status=existing_lab` 和 `existing_lab_id` 为准。

## 2. 为什么不能直接按 tags 统计技术栈

当前 HTB 社区索引中有 **33 条记录同时带有 `python` 和 `flask` 标签**。但 Writeup 标签不等于目标镜像组件清单，它可能来自目标应用、内部服务、攻击者临时运行的监听器或工具标签。

已确认的辅助脚本误标例子：

| 机器 | tags 中的 Flask 实际来源 | 目标真实应用 |
|---|---|---|
| Health | 本地 SSRF/重定向测试辅助服务 | Laravel/PHP + Gogs |
| Encoding | 本地 Flask 代理/辅助脚本 | PHP 应用 |
| Bookworm | 本地文件外传 Flask 接收器 | Node.js/Express |
| MagicGardens | 本地假银行回调服务 | Django |
| AdmirerToo | 本地 SSRF redirect helper | Adminer / OpenTSDB / OpenCats |
| Developer | 本地假登录凭据捕获服务 | Django / Sentry / PostgreSQL |
| Jarmis | 本地 SSRF redirect server | FastAPI/JARM 服务 |

因此，33 是**标签共现数量**，不是同等数量的 Flask 目标环境。架构统计必须记录 tag role：target component、internal target service、writeup helper、tool-only、unknown。

Werkzeug 标头也只能证明 Python/Werkzeug WSGI 服务，不能在没有源码或 Flask 特征证据时直接认定为 Flask。例如 Noter 的公开 Writeup 明确指出，Werkzeug 也可能对应 Flask、Django 或 FastAPI。

## 3. 已核实的目标技术栈样本

| 候选 | 已核实的运行环境/服务 | 数据层与附加组件 | 初步复用判断 |
|---|---|---|---|
| Conversor | Ubuntu 22.04 系列；Python 3.10；Flask；Apache 2.4.52 / WSGI | SQLite 3.37.2；Nmap XML/XSLT；Cron | Python 3.10 + Ubuntu 22.04 基础层候选 |
| Code | Ubuntu 20.04 系列；Gunicorn 20.0.4；Flask 特征 | SQLite 3.31.1 | Python minor 仍需确认，暂不并入 3.8 家族 |
| CodeTwo | Ubuntu 20.04 系列；CPython 3.8；Flask 3.0.3 | Flask-SQLAlchemy 3.1.1、Js2Py 0.74、SQLite | 可与 Python 3.8/Ubuntu 20.04 候选共享底层 |
| Imagery | Ubuntu 24.04 系列；Python 3.12.7；Werkzeug 3.1.3 / Flask | JSON 文件数据库；ImageMagick | 独立 Python 3.12 家族；ImageMagick 额外依赖 |
| Yummy | Ubuntu 24.04 系列；Flask；Caddy | MySQL / PyMySQL、ics.py、JWT、Mercurial | Python 版本未确认；完整服务环境不宜合并 |
| Caption | Python 3.10.12；Werkzeug 3.0.1 / Flask | Varnish 6.6、HAProxy、GitBucket、CopyParty | 可研究 Python 3.10 层；代理/业务服务需独立 |
| Lantern | Flask 站点 + 独立 Blazor/.NET 站点 | Skipper Proxy、SQLite ProcMon 数据 | 原生多应用结构，必须保留 .NET 服务边界 |
| Socket | Ubuntu 22.04 系列；Python 3.10.6；Flask / Werkzeug 2.1.2 | Python websockets 10.4、SQLite、Apache 2.4.52 | Python 3.10 层候选；WebSocket 是独立真实服务 |
| Bagel | Python 3.10.9；Werkzeug 2.2.2 / Flask 特征 | 另一端口运行 Microsoft-NetCore/2.0 服务 | 多 Runtime，不能当作 Flask-only |
| Noter | Ubuntu 20.04 系列；Python 3.8.10；Werkzeug 2.0.2 | vsftpd 3.0.3、MariaDB 10.3.34、PDF 转换 | Python 3.8 基础层候选；Flask 框架本身尚未确认 |
| Epsilon | Ubuntu 20.04 系列；Python 3.8.10；Werkzeug 2.0.2 / Flask | Apache 2.4.41、Git、AWS Lambda/CLI 工件 | 可与 CodeTwo 评估共用 Python 3.8 / Ubuntu 20.04 底层 |
| Sandworm | Ubuntu 22.04.2；Flask/Jinja2；Nginx 1.18.0 | Firejail 0.9.68、Rust 服务、GPG | Firejail 与 Rust 是关键额外依赖 |
| Agile | Flask Debug；Nginx 1.18.0 | PyTest、Selenium、Headless Chrome、Chrome Debug | 浏览器/测试栈体积明显，不宜与轻量 Flask 候选合并 |
| RainyDay | Flask；Flask-Limiter；SQLAlchemy | SQLite、Docker/container management API | 需要保留容器/jail 语义，不能只复用 Flask 基础层 |
| Dab | 同机两套 Flask 应用；Nginx + WSGI | MySQL、Memcached、FTP、SSH | 很好的原题多应用共用服务案例；研究同一 Lab 多 Challenge |
| Craft | Flask API + Flask home app | Gogs、Vault、MySQL、Nginx；原题使用多容器 Compose | 可复用 Python 层，但必须保留原有服务/容器信任边界 |
| Canape | Flask | CouchDB、Erlang | 独立的 Flask + CouchDB 服务组合 |
| Unicode | Flask；Nginx 1.18.0 + uWSGI | MySQL、PyInstaller-built ELF | 可研究 Nginx/uWSGI 服务模板；Python 精确版本待确认 |
| Spider | Flask | Jinja2 SSTI、Cookie/SQLi、XXE | 框架确认，依赖版本仍需核实 |
| Browsed | 内部 Flask 服务 | Gitea、Headless Chrome 扩展测试、Bash 算术注入 | 仅作架构参考；用户已明确排除，不得进入制作队列 |

以上为第一轮样本，不代表所有 Python/Flask 标签都已逐台审完。完整记录和来源 URL 写入 `machine-architecture.json`；未核实版本继续标记 unknown，不猜版本。

## 4. main 中现有 Python Lab 的底层复用

当前 main 已有三个值得作为基线的 Python Lab：

| Lab | 基础镜像 | Python / Flask 依赖 |
|---|---|---|
| Editorial | `python:3.11-slim-bookworm` | Python 3.11；Flask 2.3.3、Werkzeug 2.3.8、Gunicorn 21.2.0、GitPython 3.1.29 |
| Forge | `debian:bookworm-slim` | Debian Python 3.11 venv；Flask 2.2.5、Werkzeug 2.2.3、requests 2.31.0 |
| Headless | `debian:bookworm-slim` | Debian Python 3.11 venv；Flask 2.2.2、Werkzeug 2.2.2、itsdangerous 2.1.2、websocket-client 1.8.0；Chromium |

观察：

1. Forge 与 Headless 使用同一 Debian Bookworm 基础镜像家族，系统根层具备共享可能；但两者的 Python 依赖、系统包和运行层不同。
2. Editorial 使用官方 Python 3.11 Bookworm 镜像；未来 Python 3.11 候选可优先评估同一基础镜像，减少重复 Runtime 层。
3. 不能仅凭 Dockerfile 的 `FROM` 名称宣称最终镜像完全去重。必须比较实际构建后的 manifest/layer digest；apt 包未锁版本时也可能因构建时间而产生不同层。

## 5. 初步 Runtime 复用分组

| 运行时家族 | 机器 | 可以复用什么 | 不能直接复用什么 |
|---|---|---|---|
| Python 3.8 / Ubuntu 20.04 | CodeTwo、Epsilon、Noter（框架待确认） | OS + Python Runtime 基础层候选 | Flask/SQLAlchemy/Js2Py、MariaDB、FTP、应用数据 |
| Python 3.10.x | Conversor、Socket、Bagel、Caption | 兼容 OS/libc 条件下的 Python Runtime 层 | 不同 Flask/Werkzeug 版本、.NET、WebSocket、Varnish/HAProxy |
| Python 3.11 / Debian Bookworm | main 的 Editorial、Forge、Headless | Debian Bookworm 基础层；未来可统一评估 Python 3.11 基础层 | 每台 Lab 的应用依赖、Chromium、FTP/SSH 等服务 |
| Python 3.12.7 / Ubuntu 24.04 | Imagery | 独立 Python 3.12 基础层 | 不应为了复用强行降级到 Python 3.11 |

### 对磁盘节省的意义

- 同一基础镜像 digest 的层，在同一 Docker 存储或 Registry 中可以去重；不需要把不同题目合并成一个 Lab 才能节省基础层。
- 同一 Python minor 但不同 Ubuntu/Debian 发行版，未必能共享完整 Runtime 层；至少需要核对 libc、系统库和 wheel ABI。
- Flask/Werkzeug 版本不同，通常会产生不同的 Python 包层；把多个 Flask 版本放进一个镜像的多个 venv 可能反而增加体积。
- MySQL/MariaDB、Chromium、.NET、ImageMagick、Varnish、HAProxy 等附加服务往往比 Flask 本身更影响镜像大小。
- 多个独立镜像复用相同 base layer，通常比把无关题目硬塞进一个大镜像更容易维护。

## 6. 本轮结论

1. **不能建立一个通用 Flask 镜像覆盖所有候选。** 当前样本横跨 Python 3.8、3.10、3.11、3.12，且系统发行版、Web Server、数据库和服务拓扑差异很大。
2. Python 3.8 / Ubuntu 20.04 是第一组值得继续比较的底层复用候选；CodeTwo、Epsilon、Noter 的 Python Runtime 接近，但应用依赖和数据库服务不同。
3. Python 3.10 组也有共用 Runtime 的可能，但 Bagel 的 .NET、Socket 的 WebSocket、Caption 的代理层必须单独处理。
4. main 已有 Editorial、Forge、Headless，后续候选不能再把它们列为新 Lab；它们只作为已有基础层参考。
5. Dab、Craft、Lantern、Bagel 等原题本身具有真实多应用/多服务关系，可以研究一个 Lab 承载多个 Challenge；不需要从两台无关机器强行拼装。
6. PG 机器索引当前没有 Python/Flask 组件标签，不代表 PG 没有此类靶机；下一轮必须直接检查 PG 原题 README/Writeup，不能用缺失标签当作排除依据。

## 7. 下一轮研究

1. 完成 Python 3.8 / Ubuntu 20.04 组：CodeTwo、Epsilon、Noter，并补充同版本 PG 候选。
2. 完成 Python 3.10 组：Conversor、Socket、Bagel、Caption，核对 OS、依赖锁文件和服务资源成本。
3. 检查 main 的 PHP/Laravel、Node/Express、Java/Spring 现有 Lab，建立相同的 base/runtime 复用基线。
4. 从 PG 原题逐台补充服务栈与 Docker 兼容性，不能只依赖索引 tags。
5. 最后输出共享基础层、共享 Runtime、同一 Lab 多 Challenge、保持独立四种建议，并估算 Registry/Worker 实际节省空间。

**本轮只研究，不制作新靶机，不修改 Dockerfile，不构建或发布镜像。**


## 8. 第二轮：PHP / Laravel 架构家族

当前索引有 8 条 `php + laravel` 标签共现记录，其中 Environment 已经是 main 的现有 Lab。进一步核对发现，标签不等于全部都是 Laravel 应用：Intentions 尚未证实；Academy/Cronos 是次级应用；CyberMonday 是多容器环境。

| 机器 | 实际角色与栈 | 复用/范围判断 |
|---|---|---|
| Ransom | Ubuntu 20.04、Apache 2.4.41、Laravel 8.75+；composer.json 允许 PHP ^7.3 / ^8.0 | Ubuntu 20.04 基础层候选，实际 PHP minor 仍需核实 |
| Altered | Ubuntu 20.04、Nginx 1.18.0、Laravel 应用 | 与 Ransom 可能共用 OS 层，Laravel/PHP 版本尚未核实 |
| Intentions | Ubuntu 22.04.2、Nginx 1.18.0、PHP、MariaDB 10.6.12、ImageMagick | Laravel 未确认；Writeup 只显示数据库账号 laravel@localhost，不能据此认定 Laravel |
| Academy | Ubuntu 20.04、Apache 2.4.41、MySQL 8.0.23；主站为自定义 PHP，Laravel 位于隐藏 dev-staging vhost | Laravel 是同机次级应用，不应将整台机器归为单一 Laravel 应用 |
| Cronos | Ubuntu 16.04、Apache 2.4.18、MySQL 5.7.17、BIND 9.10.3；另有 `/var/www/laravel` 被 Root Cron 调用 | Laravel 是后续定时任务应用，不是初始 Web 入口；CVE-2018-15133 被 Writeup 明确视为非预期路径 |
| CyberMonday | Laravel 9.46.0；PHP 8.1.20 Web 容器 + PHP 8.2.7 API 容器；Nginx 1.25.1、MySQL、Redis | 多容器/容器边界是原题关键；当前排除依赖容器逃逸的路径 |
| EarlyAccess | PHP/Laravel、多容器 Docker 环境 | 原题链涉及容器逃逸，当前范围排除 |
| Environment | main 已有：Debian 12、PHP 8.2.28、Laravel 11.30.0、Nginx 1.22.1、SQLite | 只作为现有基础层参考，不得重新进入候选制作队列 |

main 还已有 Usage：Oracle Linux 9、PHP 8.1.0、Laravel 10.18.0、MySQL 8.0.46、Nginx。它与 Environment 不是同一基础镜像家族，说明即使同属 Laravel，OS/PHP 版本也可能不同。

**结论：** PHP/Laravel 不适合做一个通用运行镜像。Ransom/Altered/Academy 值得继续核对 Ubuntu 20.04/PHP 7.x 兼容性；Intentions 是 Ubuntu 22.04 + MariaDB + ImageMagick，Laravel 标签尚未证实；main 的 Environment/Usage 已经代表两种不同的 PHP 运行时基础。

## 9. 第三轮：Node.js / Express 架构家族

当前索引有 7 条 `nodejs + express` 标签共现记录。它们的服务角色和依赖差异同样很大：

| 机器 | 实际栈/服务角色 | 复用判断 |
|---|---|---|
| FormulaX | Ubuntu 22.04 系列、Node.js 20.2.0、MongoDB 4.4.8、Nginx 1.18.0；另有 LibreNMS、LibreOffice、SNMP 与多项服务 | Node 20 Runtime 候选，但完整镜像很重 |
| Codify | Ubuntu 22.04、Apache 2.4.52、Express、vm2 3.9.16、SQLite 3.37.2 | Node 版本尚未确认；vm2 版本必须独立锁定 |
| Bookworm | Ubuntu 20.04、Nginx 1.18.0、Express + Sequelize、MariaDB | Flask tag 是 Writeup 辅助脚本；目标是 Node/Express |
| Pollution | Debian 11、Apache 2.4.54、PHP/MyBB、Redis；内部 Express API 监听 127.0.0.1:3000 | Node 是同机内部服务，不是公开入口；API 进程在原题中以 Root 运行 |
| Stocker | Ubuntu 20.04、Nginx 1.18.0、Node.js 18.12.1、Express、MongoDB | Node 18 Runtime 候选；Express 位于隐藏 dev vhost |
| Vessel | Ubuntu 20.04、Apache 2.4.41、Express、MySQL/mysqljs、PHP Open Web Analytics、PyInstaller Python 工具、CRI-O | 多 Runtime 与 CRI-O 使它成为独立重型环境 |
| Node | Ubuntu 16.04、Express、MongoDB 3.2.16 | 旧 Node/Mongo 运行时，不能直接复用 Node 18/20 基础层 |

main 已有 NodeBlog，使用 `node:20-bookworm-slim` + Express + MongoDB 8.0；Soccer 也使用 Node 20 构建阶段。FormulaX 虽然同属 Node 20，但原题为 Ubuntu 22.04、Node 20.2.0、MongoDB 4.4.8，不能在未核对 OS/运行时 ABI 前直接认定与 NodeBlog 共用完整基础层。

**结论：** Node/Express 也不适合做单一通用镜像。FormulaX 与 main NodeBlog 是潜在 Node 20 Runtime 复用方向，但要先解决精确 Node 版本和 Debian/Ubuntu 基础层差异。Stocker 是 Node 18；Codify 版本未知；Bookworm/Pollution/Vessel 则由不同数据库或其他 Runtime 主导。

## 10. 当前跨家族观察

- PHP/Laravel 标签需要区分主应用、隐藏 VHost、同机定时任务和多容器应用。
- Node/Express 标签需要区分公网入口、隐藏 dev vhost 和 localhost 内部 API。
- 同一语言/框架不是同一服务拓扑；相同 Runtime 只有在基础 OS、ABI 和版本可兼容时才能共享最终镜像层。
- 当前 main 已经有 Python 3.11、PHP 8.1/8.2、Node 20 的运行时参考，但各自基础 OS 不同。
- 下一轮继续核对 PG 原题，不能把 PG 标签缺失当成没有对应技术栈。


## 11. OS 基础层兼容性记录（仅实现参考，不作为选题主轴）

以下仅记录候选组合确定后的实现兼容性线索。OS 发行版不用于决定候选的选取或组合；相同攻击技术可以来自不同原题、不同语言和不同原始 OS。

| OS 家族 | 当前识别到的机器 | 主要语言/服务 | 复用机会 |
|---|---|---|---|
| Ubuntu 20.04（SSH package fingerprint 推断） | Code、CodeTwo、Epsilon、Noter、Ransom、Altered、Academy、Bookworm、Stocker、Vessel | Python、PHP、Node/Express、MariaDB/MySQL | 高：有机会共享同一个 Ubuntu 根文件系统层 |
| Ubuntu 22.04（部分机器有明确 OS release，其余由 OpenSSH package fingerprint 推断） | Conversor、Codify、FormulaX、Intentions、Sandworm、Socket | Python、PHP、Node/Express、MySQL/MariaDB | 高：有机会共享同一个 Ubuntu 根文件系统层 |
| Ubuntu 24.04（package fingerprint 推断） | Imagery、Yummy | Python、Flask、ImageMagick、MySQL | 中：候选数量较少，需确认准确版本 |
| Debian 12 Bookworm | main 的 Editorial、Forge、Headless、Environment、NodeBlog | Python、PHP、Node | 已有复用基础 |
| Ubuntu 16.04 | Cronos、Node | PHP/Laravel 辅助应用、Node/Express、MongoDB | 只保留历史兼容层，不与现代环境混用 |

注意：Ubuntu 20.04/22.04/24.04 的部分归类来自 OpenSSH Ubuntu package revision 指纹，并非所有机器都直接读取了 `/etc/os-release`。这些是基础镜像研究线索，不是已验证的 Docker base digest。

### 这对镜像设计意味着什么

不要只做 `python-base`、`php-base`、`node-base` 三种抽象。更有效的分层可能是：

1. **OS root base**：Ubuntu 20.04 / Ubuntu 22.04 / Debian 12 / Ubuntu 24.04。
2. **Runtime base**：在对应 OS 上安装固定版本的 Python、PHP-FPM、Node.js、Java。
3. **Service layer**：Nginx、Apache、MySQL/MariaDB、Redis、MongoDB 等按需加入。
4. **Lab application layer**：真实应用源码、依赖锁文件、配置、数据和 Flags。

同一个 Ubuntu 20.04 根层可以被 Python、PHP 和 Node 镜像共同引用；但它们的语言 Runtime、数据库和应用层仍然分开。这样比把不同靶机合并成一个庞大容器更可控。

目前还没有构建这些公共基础镜像，也没有实际 layer digest/体积数据，因此不能虚报节省 MB 数。下一步先从 Dockerfile 和上游镜像 manifest 验证这些 OS 家族是否能真正共享相同内容层。


## 12. 已选 PG 多服务机器研究（候选冻结，不再扩充）

本轮只同步上一轮已经挑出的六台机器，不再增加新候选。PG 官方对 PG Play / PG Practice 有明确区分：PG Play 是 VulnHub 社区生成的机器；PG Practice 在包含 PG Play 的基础上，另有 OffSec 自行设计的机器。社区 walkthrough 的“Proving Grounds”标签不足以确认每台机器具体属于 Play 还是 Practice，未核实的记录继续保留来源不确定性。官方说明见 [PG Play vs PG Practice](https://help.offsec.com/hc/en-us/articles/6876842588436-What-is-PG-Play-and-PG-Practice)。

| 机器 | 已核实的服务/组件 | 原题中的真实关系 | 架构与资源判断 | 本轮优先级 |
|---|---|---|---|---:|
| **Flimsy** | Ubuntu 20.04 系列（由 OpenSSH package fingerprint 推断）、Nginx 1.18、OpenResty / APISIX 2.8、MySQL | APISIX RCE → 低权限 Shell；Root Cron 执行 apt-get update，apt 配置目录可写 | 与 Ubuntu 20.04 候选共享 OS 层机会最好；APISIX/OpenResty 与 MySQL 保留为专属层 | 1 |
| **Sybaris** | CentOS family、Apache/PHP/HTMLy、vsftpd、Redis 5.0.9、SSH | Anonymous FTP 写入 Redis 模块 → Redis MODULE LOAD → 用户权限；Root Cron 的 LD_LIBRARY_PATH 劫持 | 原题多服务关系非常自然；旧 CentOS 家族单独保留，不与现代 Ubuntu/Debian 合并 | 2 |
| **Fantastic**（部分 Writeup 拼作 *Fanatastic*） | Grafana 8.3.0、Grafana SQLite DB、Prometheus 类型数据源、SSH | Grafana LFI → 读取数据库并恢复数据源凭据 → SSH；disk group 读取原始磁盘中的 Root SSH Key | 比 TeamCity/Rocket.Chat 更轻的候选方向；尚未确认目标机是否运行独立 Prometheus 服务 | 3 |
| **Clue** | Samba 4.9.5-Debian、Cassandra Web、FreeSWITCH mod_event_socket、SSH | SMB 与 Cassandra Web 文件读取泄露 FreeSWITCH 凭据 → FreeSWITCH 命令执行 → SSH → sudo Cassandra Web 提权 | 很好的多服务组合，但 Cassandra / FreeSWITCH 资源和容器边界需单独评估 | 4 |
| **Scrutiny** | Ubuntu 20.04.6、Nginx 1.18、TeamCity 2023.05.4、Postfix、SSH | TeamCity 认证绕过 → Git 历史 SSH Key → 邮件/多用户凭据横向移动 → sudo pager 提权 | OS 层可与 Flimsy 等 Ubuntu 20.04 候选比较；TeamCity 应用层较重，保持独立 | 5 |
| **Chatty** | Rocket.Chat、Node.js、MongoDB 依赖、SSH、maidag | Rocket.Chat NoSQL 注入获得立足点 → maidag 本地提权 | Rocket.Chat + MongoDB 运行成本较高；版本必须先确认，不与 NodeBlog 的 MongoDB 8.0 强行合并 | 6 |

### 12.1 来源和证据边界

- Sybaris：社区 Writeup 记录 vsftpd 3.0.2、OpenSSH 7.4、Apache 2.4.6 / PHP 7.3.22、HTMLy 2.7.5、Redis 5.0.9；CentOS family 可识别，但具体发行版小版本仍需核实。来源：[HackIndex Sybaris](https://hackindex.io/writeups/sybaris)。
- Clue：公开枚举记录 Samba 4.9.5-Debian、Cassandra Web (Thin) 和 FreeSWITCH event socket；来源：[Clue Writeup](https://www.niteshgupta.com/writeups/proving-grounds/linux/clue/)；[HackIndex PG 索引](https://hackindex.io/writeups/platform/proving-grounds)。
- Flimsy：APISIX 2.8 / OpenResty 位于 TCP/43500，另有 Nginx、MySQL、SSH；OpenSSH Ubuntu 4ubuntu0.5 指向 Ubuntu 20.04 系列，但应在复刻前核实。来源：[HackIndex Flimsy](https://hackindex.io/writeups/flimsy)。TheNorthernLights 索引记录 Intermediate，HackIndex 标为 Easy，难度冲突暂不自行归一。
- Fantastic：Grafana 8.3.0 的 CVE-2021-43798 文件读取、Grafana SQLite 数据库和 Prometheus 类型数据源凭据均有 Writeup 支持；独立 Prometheus Server 未确认。来源：[Fanatastic Writeup](https://4ykh4ncyb3r.github.io/posts/fanatastic/)。
- Scrutiny：Ubuntu 20.04.6、Nginx 1.18、Postfix、OpenSSH 8.2p1 和 TeamCity 2023.05.4 有社区 Writeup 记录；来源：[HackIndex Scrutiny](https://hackindex.io/writeups/scrutiny)。该记录已补入机器资源库，但具体官方 Play/Practice 页面仍待核实。
- Chatty：Route Zero 明确标注为 PG Practice Intermediate Linux；Rocket.Chat NoSQL injection → RCE，之后通过 maidag 漏洞提权。来源：[Route Zero Chatty](https://routezero.io/2024/11/13/1039/)。CVE-2021-22911 影响 Rocket.Chat 3.11/3.12/3.13，但在核实目标实际版本前，不将该 CVE 固定为最终复刻版本依据。

### 12.2 这六台机器的环境复用结论

1. **Flimsy + Scrutiny**：目前最明确的 Ubuntu 20.04 OS 层复用候选。两者的应用层完全不同，不能合成一个应用镜像；只比较共同 OS 层和可能的通用系统包层。
2. **Sybaris**：CentOS family 旧环境，服务组合价值高，但应作为独立 legacy base 研究，不为复用而升级/替换真实组件。
3. **Fantastic**：Grafana + SQLite 文件的应用组合，不需要假设存在独立 Prometheus Server；先核实 OS，再决定基础层归属。
4. **Clue**：SMB、Cassandra Web、FreeSWITCH 的服务拓扑是核心学习目标。可以考虑一个 Lab 多个 Challenge，但不能把多个服务压成一个假接口。
5. **Scrutiny**：TeamCity 可能成为主要镜像体积来源；即使 OS 层可共享，也不应把 TeamCity 装进公共基础镜像。
6. **Chatty**：Rocket.Chat 与 MongoDB 是高成本服务组合；不要因为 main NodeBlog 也有 MongoDB，就把 MongoDB 8.0 替换到旧 Rocket.Chat 环境。

本节是研究分组，不是制作批准。所有资源级别均为定性估计，没有构建镜像或实际测量 MB/RAM。

## 13. Java 方向明确排最后

用户明确表示不喜欢 Java，并希望将 Java 作为最后的计划。因此：**Java 保留在资源库中，但暂停继续研究和制作规划，排在所有当前非 Java 方向之后。**

已经收集的 Java 参考不删除：

- Strutted：Java 17、Tomcat 9、Struts 6.3.0.1。
- CozyHosting：Java 17、Spring Boot 3.0.2、PostgreSQL。
- Eureka：Spring Boot + Spring Cloud Gateway + Eureka，多服务结构。
- Principal：Jetty + pac4j-jwt；不应仅凭标签归类为 Spring Boot。
- RedPanda：Spring Boot + Thymeleaf。
- main 已有 Inject：Java 11 / Spring Boot 2.6.5 / Spring Cloud Function Web 3.2.2，作为现有运行时参考，不是待制作候选。

现在不创建 Java Base，不扩充 Java 候选，也不安排 Java Lab。等非 Java 方向的复用矩阵和资源成本评估完成后，再决定是否启动 Java 方向。

## 14. 候选冻结与下一阶段

候选收集已结束。当前机器资源库保留 461 条来源记录；下一阶段不再增加机器，只对现有候选进行：

1. 与 main 做 platform-scoped identity 去重。
2. 建立 OS Base → Runtime → Service → Lab Application 四层兼容矩阵。
3. 优先完成 Ubuntu 20.04 / Ubuntu 22.04 / Debian 12 的跨语言基础层比较。
4. 对 Python、PHP、Node 和网络服务/数据库进行复用评估；Java 排最后。
5. 把 #109 的 148 项组合研究与这六台 PG 多服务机器一起评估，区分“原题单机多 Challenge”和“跨原题共享基础层”。
6. 对 TeamCity、Rocket.Chat、Cassandra、FreeSWITCH 等重型服务做独立资源成本标记。
7. 最终给每个候选归入：共享 OS 层、共享 Runtime/服务模板、同一 Lab 多 Challenge、独立重型 Lab、暂缓/排除。

**不再搜索新候选；不制作靶机；不构建或发布镜像。**


## 15. 模型修正：从 OS-first 改为 Attack-Technique First

用户指出，之前把 OS 基础层作为首要选型依据是错误的。**选题和组合的主轴应是攻击技术、细分 Skill 和场景变体；原题 OS / Runtime 只在组合确定后用于实现兼容性评估。**

### 15.1 新的组合单位

- 一个 Lab 可以包含一个真实应用的多个漏洞面。
- 一个 Lab 也可以包含多个来自不同原题的真实应用、VHost、端口和服务。
- 多个原题的原始操作系统可以不同；只要应用组件和漏洞行为能在同一受支持 Linux 目标环境中真实运行，就可以在统一目标 OS 上重建。
- 如果漏洞依赖原始内核、发行版补丁、ABI 或服务行为，则必须保留对应条件；无法在当前单容器边界共存时，不强行合并。
- 跨原题拼接明确标记为 TryToPwn Composite，不冒充原题完整复刻。

### 15.2 以现有技能体系组织候选

权威技能体系为 catalog/web-competencies.json：**31 个 Topic、219 个 Skill**。现有候选 tag 只能提供待核查线索，不能直接当成漏洞证据。

第一轮可按以下技术族组织已有候选：

| 技术族 | 主要 Skill 变体 | 已有候选线索 / 研究来源 |
|---|---|---|
| SQLi | Auth Bypass、UNION、Blind、Second-order、File Operations | Gavel、Shared、Watcher、Monitored、Seventeen；DC-9、SkyTower |
| 文件处理 | Upload、Traversal、LFI、XXE、Parser mismatch | Conversor、Imagery、Chemistry、Snoopy、Pollution；Lunar、Zico2、C122 |
| SSRF | Internal Enumeration、Redirect / Parser Bypass、Internal Service Chain | Down、Lantern、Skyfall、Gofer、Response、Health、Fulcrum、Travel |
| XSS | Reflected、Stored、DOM、Blind、CSP、Cross-user | Guardian、Imagery、Caption、Corporate、Mailroom、Extension、Stacked、CrossFit |
| 身份与访问控制 | Login Bypass、MFA、Session、IDOR、Role Boundary | Soulmate、Bamboo、Previous、Pandora、Brainfuck、Writer、Gavel、Guardian |
| 命令执行 | Command Injection、Argument Injection、Environment Manipulation、SSTI、Deserialization | Imagery、Eureka、Caption、Surveillance、CozyHosting、TwoMillion、Doctor |

以上机器名单来自当前候选记录中的精确 tag 信号；仍需逐台回到 Writeup / 源码确认目标端是否真的存在该漏洞，尤其要排除 Writeup 辅助工具、扫描器和攻击端监听服务标签。

### 15.3 多 Challenge 的路线设计

仓库现有规范已经支持多个 Challenge 通过相同的 lab slug 复用一个镜像。Challenge 正文与 quiz prompt 负责定义：

- 从哪个页面、VHost、端口或服务开始。
- 本题要求练习哪个 Skill。
- 目标数据、权限或状态是什么。
- 应提交哪枚 Flag。

一个 Lab 可包含多个独立入口；Challenge 只要求学员完成自己指定的目标。综合 Challenge 可以复习多个前置场景。当前规则不要求把所有真实替代路径人为封死。

Trick 是现有实例：一个目标镜像承载 Payroll SQLi、File Disclosure、Marketing 文件包含/SSH、Fail2ban 提权四个 Challenge 和四枚 Flag。NodeBlog、Race、Headless 也体现一个 Lab 多 Challenge 的复用模式。

### 15.4 环境变量 Profile：未来可选能力

平台内容编写规范当前支持 Challenge 的 lab/category/tags/level/summary 与 quiz 阶段；平台镜像管理支持 Lab 级环境变量，并应用于该 Lab 后续实例。**尚未确认 Challenge 可以独立传入运行 Profile。**

如果需要按 Challenge 真正切换路线，未来可以增加 profile 元数据，由平台/Worker 在实例启动时传入非秘密配置，例如 TTP_LAB_PROFILE：

- Profile 控制应用模块、路由、服务或种子数据集的启用状态。
- 不同 Challenge 可以选择不同 Profile；综合 Challenge 使用 full Profile。
- Profile 不生成、不随机化、不替换 Flag。
- CI 仍负责生成版本化静态 Flag，并同步目标数据、Manifest 与 quiz.answer。
- 平台/Worker 支持前不得声称此功能已经实现。

当前可直接使用 Challenge 文案约束预期路线；是否需要真正隔离 Profile，等形成具体组合后再决定。

### 15.5 单镜像/单容器实现边界

当前仓库准入仍是一个 Lab 一个 Docker 镜像、一个容器；容器内部可以运行多个真实服务和进程。Worker 多容器编排未确认，因此本阶段不以 Docker Compose 多容器为前提。

不同来源的应用可以在统一 Linux 基础上以不同 VHost/端口和独立进程运行；若运行时依赖冲突，先评估是否可用独立 venv、单独运行用户或兼容的依赖版本解决。不能牺牲受影响组件版本或漏洞行为来换取“共用”。

### 15.6 资源节省的正确计算

一个 Lab 组合多个 Challenge，可能减少重复应用、Runtime 和服务层；但合并并不必然更小。独立镜像在 GHCR 中可能已经按相同 OCI layer digest 共享基础层。

最终应比较：
1. 独立镜像的唯一 layer digest 和压缩大小。
2. 组合镜像新增的唯一层和运行时依赖。
3. 运行内存、进程数、启动时间和重置成本。
4. 同一 Lab 实际承载的有效 Challenge 数量。
5. 构建和维护复杂度。

只有组合后确实减少重复层/服务成本，且增加多个有价值的 Challenge，才采用该组合。

### 15.7 后续执行

候选库已冻结，不再找新机器。下一步按 31 Topics / 219 Skills 将 168 条历史候选、148 项组合研究和 main 现有 Lab 做技术映射，形成 3–5 个高价值组合方案。先设计 Challenge 和 Flag，再做单容器兼容性、镜像体积与 RAM 评估。Java 排最后。


## 16. 制作策略修正：Single-Machine First

用户明确要求停止先设计跨机器组合。当前采用 **Single-Machine First**：

1. 从已冻结候选中选择一台原题。
2. 独立复刻该原题的真实应用、漏洞组件、服务关系和攻击路径。
3. 为该原题创建必要的 Challenge 和 Flag。
4. 完成构建、健康检查、真实玩家路径验收，并记录镜像字节数、RAM、PIDs、启动时间、服务和版本。
5. 当前机器完成后再选择下一台。
6. 只有积累若干台独立完成、可比较的 Lab 后，才评估共享构建资产或新建组合 Lab。

之前列出的 OS 家族、Runtime 家族和 7 个 Attack-Technique 组合组全部保留为参考资料，不再作为当前制作队列。攻击技术/Skill 用来标注单台机器的学习目标；OS/Runtime 用来确保该台原题的真实复刻；都不构成提前合并不同机器的理由。

### 16.1 当前下一台：HTB Conversor

- Inventory：`htb:conversor`，P1，原候选队列顺序 1，main 中尚无对应 Lab。
- 来源：[0xdf — HTB Conversor](https://0xdf.gitlab.io/2026/03/21/htb-conversor.html)。
- 原题结构：Flask Nmap XML/XSLT 转换应用；用户控制上传文件名的 `os.path.join` 路径写入；libxslt/EXSLT `document` 任意文件写入；cron 以 www-data 执行 scripts 目录 Python 文件；SQLite MD5 用户凭据；SSH 用户立足点；needrestart 3.7 / CVE-2024-48990 Root。
- 先按原题独立复刻，不拼接其他机器。Web / User / Root 三个阶段可分别设计 Challenge 和 Flag，最终以真实实现和 CI 证据确定。

### 16.2 完成标准

Conversor 完成后必须记录：
- 真实应用与组件版本、原题/重建差异。
- 每个 Challenge 的起点、目标和自然 Flag 位置。
- Docker build/start/health 与真实攻击路径验收证据。
- 镜像压缩大小、运行内存、PIDs、启动耗时和服务清单。
- 未实现的替代攻击路径及其原因。

没有这些数据，不进入跨机器合并讨论。
