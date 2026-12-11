# GoodGames — 内部复审与修订记录

复审日期：2026-12-12  
复审基线：main，提交 `43e2df3419652d01b38b3a7f426352ea4bc5b0c8`  
复审分支：`review/goodgames`

## 1. Lab 身份与既有工作

GoodGames 是 HTB Linux Easy 机器，首次引入当前 Lab 目录的提交时间为 2026-11-15。当前 main 只有一份绑定 `lab: goodgames` 的 Challenge：`challenges/goodgames/GoodGames.md`。此前 PR #47、#158、#177、#188 主要完成 Lab 初始化、前台普通业务、会员注册/联系表单和页面交互修复；PR #250 只更新 GoodGames 的 E2E 与 Flag release workflow，没有完成当前标准要求的单台 Challenge 复审。main 中没有 `reports/goodgames/` 复审记录，也没有未合并的 GoodGames PR。旧的 `fix/goodgames-*` 分支已明显落后 main，本次从最新 main 创建独立 `review/goodgames`，不覆盖这些历史分支。

## 2. 原题来源与攻击链

参考资料：

- Hack The Box，`GoodGames — Machine Synopsis`：`https://www.hackthebox.com/machines/goodgames`。
- 0xdf，`HTB: GoodGames`，2022-02-23：`https://0xdf.gitlab.io/2022/02/23/htb-goodgames.html`。
- 7Rocky，`GoodGames`：`https://7rocky.github.io/en/htb/goodgames/`。
- amartinsec，`GoodGames`：`https://blog.amartinsec.com/writeups/goodgames_htb/`。

公开资料确认的核心 Web 路径是：登录请求 SQL Injection → UNION 查询识别管理员记录并返回密码摘要 → 恢复管理员 MD5 口令 → 凭据复用登录内部管理站点 → 用户资料中的 Stored Jinja2 SSTI → Web 服务进程命令执行。原始 HTB 机器之后还有容器与宿主机权限提升；当前 TTP Lab 按仓库的 Linux Docker 范围和既定训练边界，明确只保留 Web 服务账户阶段，不实现容器逃逸、宿主机提权或 Root Flag。

## 3. 当前实现审计

### 运行组件与真实业务

- Python 3.11-slim、Flask 3.0.3、Gunicorn 22.0.0、SQLite。
- 前台使用 Game Warrior HTML/CSS/JS 模板；后台使用 Volt Flask/Jinja UI，固定上游提交 `53c8718aeade16f0058c8bcaac2bc1bee1dbffbf`。README 和 LICENSE-NOTICES 保留来源及授权说明。
- 服务监听 TCP/5000；SQLite 数据位于 `/data/goodgames.sqlite3`。
- 进程以 `augustus`（UID/GID 1000）运行。Web Flag 位于 `/home/augustus/user.txt`，权限 `0400`。
- Docker 运行约束包括只读根文件系统、`/tmp` 与 `/data` tmpfs、内存/CPU/PID 限制、移除 Linux capabilities、`no-new-privileges`。没有 Docker socket、宿主机文件系统挂载或 privileged 模式。
- 正常业务包括会员注册、登录、退出、账户页、联系表单与私有回执、文章评论持久化、分类搜索、Community 筛选和地图不可用时的明确回退。`tests/blog_business.py` 检查文章导航、评论存储/隐私、邮箱验证、社区筛选和地图回退；独立攻击端还检查会员与联系流程。

### SQL Injection

`app/app.py` 的公开登录路由 `POST /login` 将 `email` 直接拼入 SQLite SQL 查询字符串，而密码先经过 MD5。攻击端使用 UNION SELECT 将管理员摘要放入普通账户页显示的 username 字段，随后在本地离线恢复口令。此处是真实 SQLite 查询执行，不是硬编码响应或模拟 API。

### Stored Jinja2 SSTI

内部主机 `internal-administration.goodgames.trytopwn.test` 在 HTTP Host 匹配时进入独立管理路由。后台 User Settings 将用户提供的 Username 保存到 SQLite，GET 时调用 `render_template_string(raw_name)`，导致存储值作为 Jinja2 模板源码求值。当前容器实际以 `augustus` 运行，因此命令执行不能越过该账户权限边界。

### Flask Session signing key

原实现使用固定默认值 `goodgames-lab-change-this-secret`。这不是本题的预期漏洞，但会让了解源码的人伪造 Flask session，从而绕过预期的管理员凭据路径。本次增加容器 entrypoint：在 `/data` tmpfs 中生成每个容器实例独有的随机签名密钥，并通过环境变量传给所有 Gunicorn worker；应用不再接受固定默认密钥。密钥不写入镜像层，也不在日志中输出。

## 4. Challenge 审查与修订决定

保留单一 `GoodGames` Web Security Challenge，不拆成多个 Challenge，不增加 Flag：

- 主分类：Web Security。
- Tags：SQLi、SSTI、Password Cracking、Credential Reuse。
- 难度：保留 medium，与当前多阶段链和 catalog 的 intermediate provisional difficulty 一致。
- 现有 0.1.0 Web Flag 保持不变。
- 正文只给公开站点名称和初始 hosts 映射，不直接告知内部管理主机名或告诉玩家必须枚举哪种 vhost。
- 新增 8 道 Guided Mode Question，答案均为实际请求路径/参数、规范 SQL 运算符、管理员账户名、完整密码摘要、离线恢复结果、玩家可发现的主机名或真实进程用户；每道均有具体 Hint。没有描述性中文答案、源码猜谜或 Yes/No 题。
- 新增独立中文 `challenges/goodgames/writeup.md`，从初始侦察到当前 Web Flag 完整说明利用链、技术原理、修复建议和原题差异。现有 `labs/goodgames/writeup.md` 保留为可选 Lab 级参考，不替代 Challenge Writeup。

## 5. Flag 生命周期与 CI

原有生成器通过匹配所有 `answer:` 中的 TTP 字符串更新答案；本次改为解析顶层 Quiz 区块，只更新唯一的 `kind: flag` 答案，Question 的答案和 Hint 不受影响。

旧 `goodgames-e2e.yml` 在 CI 中生成临时版本 Flag 并改写工作区的 Flag 文件和 Challenge 答案；另一个 `goodgames-release.yml` 拥有 `contents: write`，可在手动运行后直接提交并推送到当前分支。这与当前仓库约定不一致：Flag 应在 PR 准备阶段生成、固定并提交，PR CI 只验证已提交值，main 镜像工作流只构建和发布。

本次修订后：

- 删除能够直接提交/推送 Flag 产物的手动 release workflow。
- E2E 只读取已提交的 Manifest、`user.txt` 和 Challenge Flag Quiz，三者必须精确一致。
- E2E 使用固定的 0.1.0 Flag，从独立非特权攻击容器通过真实 HTTP 路径完成 SQLi → 离线 hash recovery → HTTP Host 枚举 → 内部管理登录 → SSTI → exact Web Flag。
- E2E 先运行普通业务 HTTP 检查和独立逻辑测试；这些检查不通过容器内读取 Flag 冒充攻击。
- E2E 只授予 `contents: read`，不生成 Flag、不提交、不推送。新版本由维护者在 review 分支运行生成器并提交 PR。
- 独立攻击端现在实际尝试 Host 候选并验证发现的管理站点，而不是直接硬编码已知内部主机名。

## 6. 验收边界

本次修改包含 Docker entrypoint 和 Flask session key 初始化，因此运行行为确有变化，必须执行新的真实 E2E。PR 工作流会从全新容器实例验证：

1. 容器启动、健康检查、只读根文件系统与 tmpfs 可写路径。
2. 普通会员、联系回执、文章评论、社区筛选等业务检查。
3. 固定 Flag / Manifest / Challenge Flag Quiz 一致性及生成器幂等性。
4. 独立攻击端完成 SQLi、离线 hash recovery、Host 枚举、管理登录、SSTI、`augustus` 身份确认和精确 Flag 获取。

旧 E2E：`https://github.com/10010100111000/AttackBoxModule/actions/runs/46011059390`，对应旧实现，不作为本次修订后的验证证据。本次 PR E2E 通过：Actions run `https://github.com/10010100111000/AttackBoxModule/actions/runs/48888650102`；独立攻击端确认 SQLi 识别管理员、读取精确摘要、离线恢复口令、发现内部 Host、登录管理页、执行 Jinja2 命令并读取精确 Flag。镜像构建及启动/健康检查通过：`https://github.com/10010100111000/AttackBoxModule/actions/runs/48888650114`；构建镜像大小 56,798,554 bytes（约 54.2 MiB）。

通用 Web curriculum consistency 检查仍失败，但失败点与本 PR 无关：main 已存在的 `docs/EXISTING_WEB_LAB_INVENTORY.md` 只列出 Bike 的旧 Actions run `45899322346`，而未列出 catalog 中现有的 `e2e_ci_evidence` run `48716516173`，因此 `scripts/validate_web_curriculum.py` 报 `inventory is missing E2E evidence for bike`。该 inventory 与 catalog 在本 PR 中均未修改，且与 main 的 blob 完全相同；本次不越界修改 Bike 或全局库存文档。

人工桌面浏览器逐页复查本轮未执行；Catalog 的 `manual_validation.status` 保留 `not_reviewed`，不得将 CI E2E 误记为人工浏览器验收。

## 7. 本次文件范围

只修改 GoodGames 相关文件：

- Challenge YAML、正文、Guided Mode Question/Hint。
- 新增独立 Challenge Writeup。
- Lab README 精简为运行维护信息。
- 内部复审报告。
- Flag 生成器与 PR E2E workflow。
- 删除可直接推送 Flag 的手动 release workflow。
- Flask Session signing key 的每容器随机初始化与 Docker entrypoint。
- 独立攻击端增加 HTTP Host 枚举验证。

没有修改其他 Lab 或全局制作规范；现有 0.1.0 Flag 不轮换。
