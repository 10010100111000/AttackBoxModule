# HTB CodePartTwo — 选型与复现研究

**状态：** 已合并 PR #226；独立业务 CI、三阶段 Flag 全链路 E2E、Challenge 题解同步、主分支镜像发布均已通过。  
**原题：** [HTB CodePartTwo](https://www.hackthebox.com/machines/codeparttwo)（Linux / Easy，2025-08-16 发布；官方页面现标记为 Retired Machine）。  
**主参考：** [0x00Jeff](https://0x00jeff.github.io/posts/HackTheBox-codeparttwo-writeup-linux-easy/)、[thepentesting.ninja](https://blog.thepentesting.ninja/htb-codepartwo/)、[HackIndex](https://hackindex.io/index.php/writeups/codeparttwo)。

## 1. 原题已确认事实

HTB 官方 synopsis 确认：这是一个 Flask Web 应用，使用存在沙箱逃逸问题的 js2py；取得低权限执行后，从 SQLite 数据库恢复密码并 SSH 登录；最终滥用 root sudo 运行的 `npbackup-cli`。

独立公开 Writeup 对以下信息有一致记录：

- 目标系统：Ubuntu 20.04.6 LTS；SSH banner 为 OpenSSH 8.2p1 Ubuntu 4ubuntu0.13。
- Web：TCP/8000，Gunicorn 20.0.4；SSH：TCP/22。
- 应用依赖：Flask 3.0.3、Flask-SQLAlchemy 3.1.1、js2py 0.74。
- `/run_code` 将用户提交的 JavaScript 交给 `js2py.eval_js()`；js2py 0.74 对应 CVE-2024-28397。必须在真实受影响依赖上复现 Python 对象访问/子类遍历到命令执行，不接受字符串匹配、硬编码回显或测试后门。
- 初始执行身份为 `app`。原题 Web 页面提供 `/download` 源码 ZIP；ZIP 中有 `app.py`、`requirements.txt`、`instance/users.db`、模板和静态资源。可公开核对到的目标源码副本中，`app.py` blob SHA 为 `08758b72c0cafb4035b79c2982b97f2311539d74`，requirements 为 Flask 3.0.3、Flask-SQLAlchemy 3.1.1、js2py 0.74。
- `/run_code` 没有检查 `session['user_id']`；页面编辑器需要登录，但漏洞 API 本身可直接未认证调用。题面可以引导玩家使用正常编辑器，不得把登录说成 CVE 利用的必要权限前提。
- 正常业务路由为 `/`、`/register`、`/login`、`/logout`、`/dashboard`、`/save_code`、`/delete_code/<id>`、`/download` 和 `/run_code`。`CodeSnippet` 提供按当前用户列出的保存代码、加载和删除；没有独立更新接口。
- 下载 ZIP 中的 SQLite schema 为空；目标运行时数据库有预置账户。公开样本确认 `marco` 的 MD5 为 `649c9d65a206a75f5abe509fe128bce5`，另有 `app` 账户。Marco 的公开恢复密码为 `sweetangelbabylove`，并复用于 Linux SSH。
- `index.html` 登录态分支引用 `url_for('reviews')`，但 `app.py` 没有 `reviews` 路由或 Review 模型；`reviews.html` 是孤立模板。这不是可用业务功能。TryToPwn 重建时保留原有 Reviews 导航位置，但将其改为 `href="#"` 占位，避免触发缺失路由；孤立模板不打包，也不自行增加评论系统。
- `marco` 可无密码 sudo 执行 `npbackup-cli`。公开 Writeup 记录了通过自定义 NPBackup 配置建立真实备份快照，再使用 `npbackup-cli --ls` / `--dump` 读取 Root 可访问的数据。原题的核心目标是读取 Root 保护的数据，不要求必须获得交互式 root shell。
- 多份公开 Writeup 的运行输出记录 NPBackup 3.0.1，构建标识 `2025032101`，运行环境标识为 Python 3.8 legacy interpreter build。官方源码 tag `v3.0.1` 指向 commit `9bf5d82dac286e5c5940088bba336dd525071e90`，`__version__.py` 确认版本/构建号，源码许可证为 GPL-3.0-only。官方 release 提供 `npbackup-linux-x64-legacy-cli-public.tar.gz`（35,313,891 bytes）；最终采用的安装方式须验证 `npbackup-cli --version` 输出、CLI 与 Restic 的相对路径和许可通知。
- NPBackup 3.0.1 的 `repos.default.backup_opts.paths` 决定该仓库的备份源；`--backup --force` 会绕过默认的 1440 分钟 minimum backup age，对配置中的路径执行真实备份，`--dump <full-path> --snapshot-id <id>` 从指定快照输出文件。官方 3.0.1 源码的 `pre_exec_commands` 由 `command_runner(..., shell=True)` 执行，属于真实的另一条 root 命令执行路径；TryToPwn 优先采用原题公开、无需额外造 shell 的 `/root` 备份快照 + `--dump` 路径。
- NPBackup 3.0.0 changelog 记录其内置 Restic 为 0.17.3；3.0.1 changelog 没有提到 Restic 更新。以 Restic 0.17.3 作为当前复现候选，最终仍须从发布包/运行输出确认。

## 2. 版本与证据边界

| 组件 | 原题证据 | 处理要求 |
|---|---|---|
| Ubuntu | 20.04.6 LTS | 使用 digest-pinned `ubuntu:20.04` Focal 基础镜像，CI 检查 `/etc/os-release` |
| OpenSSH | 8.2p1 Ubuntu 4ubuntu0.13 | 已固定为 `1:8.2p1-4ubuntu0.13`，CI 验证 SSH banner/连接 |
| Gunicorn | 20.0.4 | 原题 banner 观察值 |
| Flask | 3.0.3 | 上游应用 requirements 明确 pin |
| Flask-SQLAlchemy | 3.1.1 | 上游应用 requirements 明确 pin |
| js2py | 0.74 | 漏洞关键版本，必须真实安装并验证 CVE-2024-28397 |
| SQLite | 应用实际数据库 | 保留 SQLite，不以其他数据库替代 |
| NPBackup | 3.0.1，构建标识 `2025032101` | 已安装 PyPI 3.0.1，CI 验证版本、GPL 许可、配置、真实备份与 dump |
| Python | 3.8.10（Focal） | 已在 CI 记录并验证，满足 js2py 0.74 运行要求 |
| Restic | 0.17.3（NPBackup 3.0.0 changelog 线索） | 已从官方发行包安装到 NPBackup 搜索目录；CI 验证版本、基线快照及 Root Flag dump |

CVE-2024-28397 是 js2py 的真实沙箱逃逸，不是 Flask 自身 CVE。NPBackup 提权依赖 sudo 允许用户控制配置文件以及备份操作的实际 root 权限；不得用自编的“备份读取 Flag”API 替代。原题事实、TryToPwn 新增教学设计和本项目为兼容性选择的版本必须在文档中分别标注。

## 3. TryToPwn 三阶段 / 三枚 Flag 设计

原题公开攻击链有 HTB User / Root 两个标准目标。TryToPwn 在不改变漏洞机制的前提下，增加一个 Web foothold 教学检查点。**该额外 Flag 必须明确标注为 TryToPwn 教学设计，不得描述成 HTB 原题原有 Flag。**

1. **Web Flag（`app`）：** 玩家从公开网站或 `/download` 源码包发现真实依赖，经 `POST /run_code` 的 js2py 0.74 / CVE-2024-28397 逃逸取得 `app` 身份后，读取 `app` 真实可读的应用工作目录 Flag 文件（暂定 `/home/app/app/instance/web.txt`）。正常编辑器页面有注册/登录流程，但 `/run_code` 原题路由没有会话校验，不能把登录误写成漏洞前提。Web Flag 是 TryToPwn 教学检查点，只证明跨越 Web 执行边界；不得添加读取 Flag 的假 API、硬编码响应或测试后门。
2. **User Flag（`marco`）：** 从真实 SQLite 用户记录恢复 Marco 凭据，通过真实 OpenSSH 登录 `marco`，读取其 home 目录中的 User Flag。该 Flag 代表从 Web 服务身份跨越到独立 Linux 用户身份。
3. **Root Flag（root 保护数据）：** 通过 Marco 的 sudo NPBackup 权限，使用真实配置创建包含 `/root` 的备份快照，再通过 NPBackup 的真实 `--ls` / `--dump` 功能读取 Root Flag。Root Flag 保持在 root-only 的真实目标路径；玩家通过备份工具的真实读取语义获得它。无需为了取旗强行增加 root SSH 登录或交互式 shell。

三枚 Flag 分别对应 Web 执行身份、普通 Linux 用户身份、root 保护数据三个不同边界；不因为中间出现额外命令执行或工具步骤就机械增加 Flag。每枚 Flag 都有独立、明确的 Challenge 学习目标。可采用三个阶段 Challenge，并按需要提供累计式 Challenge 复用前置 Flag；同一阶段只生成一个固定版本答案，所有引用处必须一致。

## 4. 普通业务范围（已实现并通过黑盒业务 CI）

原题可见的正常业务包括：

- 首页/产品介绍与源码 ZIP 下载；
- 注册、登录、退出和会话状态；
- 登录后 JavaScript 编辑器、运行结果/错误输出；
- 代码片段保存、当前用户列表、点击加载和删除；原题没有独立更新接口；
- SQLite 用户与代码片段数据持久化；
- 未登录访问 Dashboard、Save/Delete 时应跳转或返回 401；原题 `/run_code` 刻意/实际没有会话检查，必须保留这一漏洞事实。

原题 `Reviews` 链接和模板不构成已实现的业务闭环：没有 endpoint、数据模型或保存逻辑。重建时移除死链接/孤立模板，不增加虚构评论功能。

重建应用已从浏览器/HTTP 客户端视角验收：导航、注册、重复用户名处理、登录/错误反馈、退出、Dashboard、保存/加载/删除代码、JavaScript 正常结果/异常结果、源码 ZIP 下载、SQLite 重启持久化、未认证写入拒绝、用户间代码所有权隔离，以及 false/0 等 falsey 输出。源码 ZIP 保留空的 `instance/users.db`，不泄露运行时预置的 Marco verifier。修复普通业务错误，但保留原题 `/run_code` 未认证漏洞边界。`Reviews` 导航保留为 `href="#"` 占位；没有增加原题不存在的评论系统。业务黑盒测试在独立客户端通过。

## 5. 单容器适配与工程约束

- 一个 Ubuntu 20.04 Linux Docker 目标；真实 Gunicorn/Flask 与 OpenSSH。Web 端口 8000、SSH 22。
- SQLite 数据库、用户、代码片段与三枚 Flag 初始化真实且固定。Web Flag 位于 `/home/app/app/instance/web.txt`（`root:app 0640`）；User Flag 位于 `/home/marco/user.txt`（`marco:marco 0600`）；Root Flag 位于 `/root/root.txt`（`root:root 0600`）。
- NPBackup 3.0.1 使用真实上游包与配置；Restic 0.17.3 使用官方 Linux amd64 发行包。为避免依赖外部服务，仓库采用容器内真实本地 Restic repository；这是明确记录的后端适配，不是模拟备份。
- Dockerfile 使用多阶段构建，构建工具与 Restic 压缩包不进入最终运行时；清除构建脚本/临时 Flag 文件，保留 tini、健康检查与必要服务。
- CI 通过的镜像大小为 96,164,930 bytes；运行目标测得 64.93 MiB RAM、6 PIDs（CI runner 测量值）。
- 不使用 privileged、Docker socket、宿主机路径、容器逃逸或额外 Worker 能力。目标端口只应接入专用私有 Lab/VPN 网络，不应暴露公网。
- 独立业务 CI 与玩家侧 E2E 均通过。玩家 E2E 从独立攻击容器经真实 HTTP/js2py、SQLite、SSH、sudo NPBackup 备份与 `--dump` 读取三枚 Flag；不使用 docker exec 或直接读取目标文件冒充攻击。

## 6. 验收结果与剩余边界

- 原题下载 ZIP 的路由、模板、静态资源、SQLite schema 与已知预置账户信息已通过公开镜像交叉核对；目标下载包不是官方独立上游项目，重建源码明确标注为独立复现。
- NPBackup 官方 tag `v3.0.1` / commit `9bf5d82dac286e5c5940088bba336dd525071e90` 已固定；CI 验证 CLI build `2025032101`、真实配置、local Restic repo、基线快照、强制备份与 `--dump`。保留 GPL-3.0-only 与 Restic BSD 许可通知。
- 已复现 js2py 0.74 / CVE-2024-28397：独立攻击端通过真实 HTTP `/run_code` 取得 `app` 执行身份。
- SQLite 预置账户和 MD5 verifier 固定；三枚独立版本化 Flag 由 `flags/releases/0.1.0.json` 管理，并与三份 Challenge 的 quiz answers 同步。
- 普通业务 CI 验证注册/登录、Dashboard、代码保存/加载/删除、账户隔离、源码 ZIP、重启持久化与正常 js2py 执行。
- 完整玩家 E2E 通过：[GitHub Actions #47489640731](https://github.com/10010100111000/AttackBoxModule/actions/runs/47489640731)。
- 剩余边界：本题只验证 Linux 单容器与私有 Lab 网络；不覆盖 Worker 部署、生产 VPN 接入、宿主机逃逸或外部 Restic 服务。

## 7. 决策

该机器已完成制作，适合当前 Linux 单容器模式。技术链包括真实 Web sandbox escape、SQLite 凭据恢复、SSH 与 NPBackup 备份读取。TryToPwn 按 Web（`app`）→ User（`marco`）→ Root 保护数据三个真实身份/权限边界设置三枚独立 Flag；其中 Web Flag 是明确标注的教学检查点，不声称来自 HTB 原题。三个 Challenge 复用同一个镜像：Web 专项、Web+User 累计、Web+User+Root 综合；不与 HTB Code 或 CodeTwo 合并。

开发分支：`lab/htb-codeparttwo`。目标源码镜像参考：`Ferid-d/HTB-WalkThroughs` commit `b6744e901d0bc2b722ec8c3ebf020b8e0b7ba4f7`（`CodePartTwo/app/app.py` blob `08758b72c0cafb4035b79c2982b97f2311539d74`）；第二份独立镜像 `oussamadjelloul/CodePartTwo-htb` 的 `recon/app/app.py` 内容一致。上述为从目标下载 ZIP 提取的公开镜像，不是官方上游源码仓库。实现和验收以最终代码、运行证据及 CI 为准。
