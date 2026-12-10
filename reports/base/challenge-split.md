# Base — Challenge 拆分与审查记录

> 内部设计/审查记录；不属于玩家内容。靶机核心代码没有修改。

## 决策

将现有 Base Lab 拆成两道独立 Challenge，共用同一个 Lab 镜像和同一个 User Flag：

- `challenges/base-web/` — Web Security：从靶机初始状态开始，完成目录发现、Vim Swap 源码恢复、PHP 7.2 `strcmp()` 类型绕过、文件上传和 `www-data` 命令执行，最终读取 User Flag。
- `challenges/base/` — Linux Privilege Escalation：同样从靶机初始状态开始，重新完成完整 Web 入口，继续从应用配置发现凭据复用、SSH 登录 john、读取相同 User Flag，再利用 sudo `find` 取得 Root Flag。

两道 Challenge 不共享运行时状态、Session、上传文件、Shell 或完成进度。它们只是引用同一份 Lab 镜像和同一个 User Flag 文件。

## Flag 复用依据

当前镜像中：

- User Flag 路径：`/home/john/user.txt`
- 文件所有者：`john:john`
- 文件模式：`0644`

因此，取得 `www-data` 执行上下文后可以读取该 User Flag；完整 Linux 攻击链则通过 SSH 登录 john 后读取同一文件。无需修改 Dockerfile、Flag 文件权限或其他核心靶机代码。

Root Flag 仍只属于综合 Base Challenge。

## Challenge 内容设计

### Base Web

- Category：Web Security
- Tags：Authentication Bypass、File Upload
- Level：Easy
- 目标：Web 服务执行上下文及共用 User Flag。
- 入口：直接提供 `http://<靶机IP>/`，不要求玩家先完成网络端口侦察。
- Guided Questions：Vim Swap、`strcmp()`、PHP 7.2 数组参数行为、上传目录、Web 执行身份。
- 独立 Writeup：`challenges/base-web/writeup.md`。

### Base

- Category：Linux Privilege Escalation
- Tags：Authentication Bypass、File Upload、Credential Reuse、Sudo
- Level：Easy
- 目标：从初始状态完成完整 Web → SSH → Root 链。
- Guided Questions：覆盖 Web 关键步骤、凭据复用账户、sudo 授权程序和 GNU find 的命令执行选项。
- Flag：共用 User Flag + Root Flag。
- 独立 Writeup：`challenges/base/writeup.md`。

## Flag 生成器

`scripts/generate_base_release.py` 需要按 Quiz 的 `kind: flag` 和稳定标题更新答案：

- Base 的“获取用户权限 Flag”使用 User Flag。
- Base 的“获取系统最高权限 Flag”使用 Root Flag。
- Base Web 的“获取 Web 阶段 Flag”复用同一个 User Flag。

生成器不得按文件中所有 `answer` 字段进行替换，否则会覆盖 Guided Question 的答案。E2E 和 Release 工作流中的一致性检查也需要确认 Base Web 的唯一 Flag 答案等于 Base 的 User Flag。

## 验收范围

本次只修改 Challenge Markdown、玩家 Writeup、Flag 生成器、Flag 一致性断言和 Lab README；没有修改 Dockerfile、PHP、Apache、SSH、sudo 配置、Flag 文件位置或运行时攻击面。

因此按用户确认的规则，本次不要求重新执行 Docker 构建或真实攻击 E2E。需要完成的静态检查：

1. 两道 Challenge 的 YAML 必填字段、Tag、Lab 绑定正确。
2. Base Web 恰好有 5 道 Question 和 1 个 Flag。
3. Base 恰好有 8 道 Question 和 2 个 Flag。
4. 两道 Challenge 的 User Flag 答案一致。
5. 生成器按 Quiz 标题只更新 Flag Quiz，不修改 Question 答案。
6. Release/E2E 工作流的静态 Flag 一致性断言覆盖 Base Web。

## 未做的事情

- 没有修改任何 Lab 核心代码。
- 没有重新生成正式版本 Flag；保留当前 User Flag 值，并确保两个 Challenge 引用同一个值。后续正式运行版本化 Release 时，生成器会同时更新两个 Challenge。
- 没有运行 E2E；本次拆分不改变靶机实现。


## Flag 前缀修正

用户确认所有 Base 相关 Flag 必须使用 `TTP{` 前缀。已将原有两个测试占位值替换为版本化随机 Flag，并建立 `labs/base/flags/releases/0.1.0.json`：

- Manifest 的 `user_flag` 与 `labs/base/user_flag.txt` 一致。
- 同一 User Flag 同步到综合 Base 的 User Flag Quiz 和 Base Web 的唯一 Flag Quiz。
- Manifest 的 `root_flag` 与 `labs/base/root_flag.txt` 一致，并只同步到综合 Base 的 Root Flag Quiz。
- 两个值均符合 `TTP{16-lowercase-base32}` 格式且彼此不同。

本次只修改 Flag 数据、Manifest 和 Challenge Quiz 答案，没有修改靶机运行时代码；按约定不重新运行 E2E。
