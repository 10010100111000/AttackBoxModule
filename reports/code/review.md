# Code Lab Writeup 复审

## 范围

- Lab：Code
- 基线：main 184abe9628d60eb94a49c28c3a4ff744e09b078a
- 关联 Challenge：
  - challenges/code-editor/一行不差.md
  - challenges/code-night-shift/夜班守则.md
  - challenges/code/Code.md

## 发现

三份旧 Writeup 都是简短的攻击链摘要，没有给出玩家可执行的完整操作：

- code-editor/writeup.md 只有正常业务和漏洞摘要，未展示 POST /run_code、过滤行为、Python 全局对象绕过或 User Flag 读取。
- code-night-shift/writeup.md 明确要求从“已有本地 Linux 用户权限”开始，与每道 Challenge 必须从初始靶机独立开始的规则冲突；没有 Web 初始访问、SQLite 凭据发现、MD5 恢复、SSH 登录或 Backy 任务操作。
- code/writeup.md 虽然概述 User/Root 链和历史 E2E，但没有展示可执行请求、实际 Python payload、hash 查询、密码恢复、sudo 规则、Backy JSON 或归档读取步骤。
- 三份文档均包含“官方题解（已验收）”一类内部状态用语，不应出现在玩家可见教学文档中。

## 当前实现证据

- Flask /run_code 接收 POST 表单字段 code，对源代码执行简单字符串黑名单，然后通过 exec(compile(...), globals(), {}) 在应用模块的全局上下文中执行。
- 当前应用真实模型 User 在全局命名空间中；E2E 使用 User.query.all() 读取数据库中的用户名与 MD5 verifier。
- 当前 User Flag 由执行上下文读取 /home/app-production/user.txt。
- martin 的 MD5 verifier 为 3de6f30c4a09c27fc71932bfc68474be；E2E 有界候选匹配确认密码 nafeelswordsmaster，随后通过真实 OpenSSH 登录 martin。
- martin 的 sudo 授权为 NOPASSWD: /usr/bin/backy.sh。包装程序调用真实 Go Backy 1.2，对 directories_to_archive 进行一次 ../ 字符串替换，然后只检查 /var/ 与 /home/ 前缀。E2E 使用 /var/....//root 通过该路径检查，并在 /home/martin/backups/ 下保存任务文件与归档。
- 历史完整玩家侧 E2E [#47004725557](https://github.com/10010100111000/AttackBoxModule/actions/runs/47004725557) 已成功验证 HTTP User Flag、SQLite verifier、密码匹配、SSH martin、sudo Backy 归档及 Root Flag。它从初始 HTTP 入口开始，不依赖容器内直接读取 Flag。

## 公开资料对照

- dua2z3rr，Code Walkthrough - HTB Easy | Python Jail Bypass & Backup Script Path Traversal，2025-08-05 发布，2026-09-01 更新。
- 0xdf，HTB: Code，2025-08-02。
- 0xdf 的 Walkthrough 同时记录了通过 Flask SQLAlchemy User 模型直接枚举密码摘要的 alternative foothold；本 Lab 的 E2E 采用此路径，避免不必要的反向 Shell。
- 当前 TTP 与原 HTB 环境的差异：Python 3.11 / Flask 3.0.3、独立重建的 Web 应用、真实上游 Backy 1.2；当前玩家路径通过 POST /run_code 直接读出用户文件和 SQLAlchemy verifier，不要求建立 app-production 反向 Shell。Root 任务文件按当前 E2E 放在 /home/martin/backups/，不要照搬原题在 /dev/shm 的临时文件放置方式。

## 本轮修订

- 重写三份玩家 Writeup，分别覆盖 User-only、Root-only 和完整 User/Root 路径。
- 每份题解都从初始状态开始；Root-only 题解不要求先取得或提交 User Flag，但仍完整包含 Web → ORM → MD5 → SSH → Backy → Root 的路径。
- 展示真实 HTTP 表单请求、Python payload、关键输出、离线密码恢复、SSH、sudo 授权、jq 变换、Backy JSON 任务和归档中的 Root Flag 读取。
- Flag 值均使用占位符；不改 Challenge 正文、Quiz、Flag Manifest、镜像、应用或 E2E。
- 本次仅文档改动，按复审规则无需主动重跑完整 E2E；但现有 workflow 的路径过滤会在 Challenge Writeup 变化时自动触发工程和玩家侧完整验证，因此本 PR 自动运行了两条工作流。

## PR 实际验证结果

- [Code 独立 Web-to-Root 玩家侧 E2E #48924130941](https://github.com/10010100111000/AttackBoxModule/actions/runs/48924130941) success：版本/Challenge 一致性检查、真实镜像构建、目标启动健康、HTTP User Flag、SQLite verifier、SSH martin、真实 sudo Backy 归档及 Root Flag 全部通过。
- [Code 原生编辑器与 Flag 验收 #48924130965](https://github.com/10010100111000/AttackBoxModule/actions/runs/48924130965) success：正常编辑器业务、用户账户、服务端口、Backy CLI、普通归档与路径处理 fixture 检查均通过。
- 以上是本 PR 实际触发的 CI 结果；没有修改核心实现、Flag、镜像或 E2E 测试代码。


## 操作示例与验收对应关系

- Hashcat 命令按公开 Code Walkthrough 的标准 MD5/rockyou 用法编写；当前仓库 E2E 不启动 Hashcat，而是使用有界候选词列表校验 martin 的已知匹配值。因此 Writeup 展示的是玩家可用的标准离线字典攻击方法，不能声称本 PR CI 实际执行了 Hashcat。
- Root 归档读取步骤采用 SCP 下载后由攻击沙箱 Python tarfile 解析；解析逻辑与现有 E2E 在客户端检查归档成员并读取 Root Flag 的方式一致。该手工交互序列未单独重跑，完整 E2E 已验证相同归档生成与 Root Flag 提取边界。

## 最新 main 同步与复验

- 为保留其他并行工作的 AD 教材与 SVG 图示，分支已无冲突同步最新 main `a0484baeb88b25e57ec2a9e416a32fe35bd3e962`；Code 的三份 Writeup 与本次内部报告没有与 main 的修改重叠。
- 同步后的 [Code 独立 Web-to-Root E2E #48924695564](https://github.com/10010100111000/AttackBoxModule/actions/runs/48924695564) success；[Code 原生编辑器与 Flag 验收 #48924695533](https://github.com/10010100111000/AttackBoxModule/actions/runs/48924695533) success。
- 完整玩家侧 E2E 从初始 HTTP 入口成功取得 User Flag、枚举 verifier、SSH 登录 martin、执行 Backy 归档并提取 Root Flag。原生业务检查覆盖编辑器、账户、SSH、Backy 和路径处理。
