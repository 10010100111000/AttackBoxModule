# 靶机选型规范：Single-Machine First

## 核心原则

**一次选一台原题，先独立复刻并验收；完成若干台之后，再根据实测数据讨论合并。**

当前不先设计跨来源综合靶场，不按 OS 或标签把不同机器提前拼接。

## 候选库

- 既有研究候选是下一台的主要选型来源；优先消化已有资料，必要时补充校验、纠错和新来源，不必为增加候选数量而重复搜集。
- 优先 HTB 与 OffSec PG；PG Play / VulnHub-origin 保留独立来源标记。
- 去重基线使用当前 `main` 的 Lab 目录与 [`catalog/web-curriculum.json`](../catalog/web-curriculum.json)，不写死历史数量。
- 机器身份按 `platform:id`；跨平台同名不自动合并。
- Browsed 按用户要求排除。
- Java 排最后。

## 单机选型步骤

1. 从冻结候选库选择一台未在 main 实现的原题。
2. 核对可信 Writeup、官方机器资料、实际受影响组件、版本和原题攻击路径。
3. 明确该原题本身的 Web、服务、凭据、User 和 Root 阶段。
4. 估算当前 Linux Docker 单镜像/单容器模型能否真实复刻。
5. 为这一台原题创建独立 Lab 和必要的 Challenge。
6. 完成 Docker 构建、健康检查、真实攻击路径验收与版本化 Flag 同步。
7. 记录镜像大小、内存、PIDs、启动时间、组件版本、服务列表和技能覆盖。
8. 通过验收后，才选择下一台。

## 当前制作顺序

**HTB Previous** 已于 2026-12-03 通过 PR #189 合并到 main，四阶段真实攻击链 E2E 通过 [CI #47154889678](https://github.com/10010100111000/AttackBoxModule/actions/runs/47154889678)。

**HTB Perfection** 已通过 [PR #194](https://github.com/10010100111000/AttackBoxModule/pull/194) 合并 main。单容器完整攻击链 E2E 与 GHCR 发布分别通过 [CI #47166641613](https://github.com/10010100111000/AttackBoxModule/actions/runs/47166641613) 和 [CI #47166641626](https://github.com/10010100111000/AttackBoxModule/actions/runs/47166641626)。

用户此前选择的 **HTB Health** 已通过 [PR #198](https://github.com/10010100111000/AttackBoxModule/pull/198) 合并 main。普通 Webhook 业务、真实 Gogs SSRF/SQLi、PBKDF2 凭据恢复、SSH User、数据库任务篡改、Root cron 文件读取和 SSH Root 均通过完整玩家侧 E2E（[CI #47169948767](https://github.com/10010100111000/AttackBoxModule/actions/runs/47169948767)）。三枚版本化 Flag、三个累积 Challenge、母稿及派生 Writeup 和课程技能校验均通过。单镜像 647,125,447 bytes，运行样本 130.2 MiB、33 PIDs。GHCR 已由 [主分支 CI #47170630506](https://github.com/10010100111000/AttackBoxModule/actions/runs/47170630506) 发布：`health-latest` / `health-sha-b419b2fe010d`，digest `sha256:ff7d24448ad867a5bb6fc765c0839c3e1e94329c11567a24af326b73d5b411ac`。

**HTB Imagery** 已通过 [PR #201](https://github.com/10010100111000/AttackBoxModule/pull/201) 合并 main。三 Flag 玩家侧完整攻击链 E2E [CI #47195040400](https://github.com/10010100111000/AttackBoxModule/actions/runs/47195040400) 通过，GHCR 主分支发布 [CI #47195040658](https://github.com/10010100111000/AttackBoxModule/actions/runs/47195040658) 成功。已发布 `imagery-latest` 与 `imagery-sha-79cefe98485b`，digest `sha256:e88d31497403329e8839cac5e5f80a27404c2a387ac1ffb18d599dca8eb904e8`。单镜像 341,700,394 bytes，运行 247.1 MiB / 131 PIDs。原始完整 Flask 源码与 Charcol 二进制不可得，Web Flag 是已披露的 TryToPwn 教学扩展，重建边界已记录。

**HTB Conversor** 的 Root closeout 已完成。真实绝对路径上传/EXSLT 写入、cron Web foothold、SQLite MD5 恢复、SSH User，以及 needrestart 3.7 / CVE-2024-48990 Root 均通过独立玩家侧完整 E2E [CI #47194759814](https://github.com/10010100111000/AttackBoxModule/actions/runs/47194759814)。Release 0.2.0 启用第三个 Root Challenge。目标容器需要单独配置 `CAP_SYS_PTRACE`，范围仅限其私有 PID namespace；不使用 privileged、host PID、SYS_ADMIN 或 Docker Socket。当前准备一个完整 PR，合并前不启动下一台。Worker 部署不属于本制作流程；Java 方向仍排最后。


## 合并的准入条件

只有多台单机已完成并有真实构建/验收数据后，才比较是否：

- 保持独立；
- 共享可复用源码、构建资产或镜像层；
- 新建一个 TryToPwn Composite Lab。

合并必须有组件兼容、真实攻击路径、Challenge/Flag 映射和实测资源收益。不能只因 tags 或攻击技术相同而合并，也不能破坏原题单机的验收基准。

## Challenge / Flag

- 一个 Lab 可有多个 Challenge。
- 每个 Challenge 描述自己的起点、目标和 Flag。
- 先使用现有 `lab` 关联和 Challenge 正文/quiz，不要求立即实现 Challenge-specific Profile。
- Flag 仍由 CI 生成版本化静态值并同步到镜像数据、Manifest 和 `quiz.answer`。
- 不通过环境变量随机生成 Flag，不添加伪接口或人为阻断真实替代路径。

## 当前运行边界

- 一个 Lab 一个 Docker 镜像和一个容器；容器内允许多个真实服务/进程。
- 不假设 Worker 支持多容器编排。
- 不使用容器逃逸、宿主机权限或伪服务。
- 原题 OS / Runtime 作为复刻证据与实现约束；不作为提前合并的理由。

## Java

Java/Spring/Tomcat 保留为最后方向；非 Java 单机候选先逐台完成。


## HTB Imagery — 实现与验收结果

- **状态：** PR #201 已合并 main，GHCR 已发布。
- **来源：** [HTB Imagery](https://www.hackthebox.com/machines/imagery)；主要研究依据为 [0xdf Writeup](https://0xdf.gitlab.io/2026/01/24/htb-imagery.html)。
- **攻击阶段：** 管理员审阅流程中的存储型 XSS；管理日志路径遍历与 ImageMagick crop 命令注入；pyAesCrypt 备份凭据恢复与本地用户切换；Charcol root cron 权限边界。
- **交付：** 一个目标镜像、两道 Challenge、三枚版本化 Flag。额外 Web Flag 是 TryToPwn 教学扩展，原机 User/Root 阶段保持独立。
- **真实性边界：** 原始完整 Flask 源码与 Charcol 二进制不可得，重建差异已在 source-lock 中说明。
- **验收：** [主分支三 Flag 完整玩家侧 E2E #47195040400](https://github.com/10010100111000/AttackBoxModule/actions/runs/47195040400)、[GHCR 发布 #47195040658](https://github.com/10010100111000/AttackBoxModule/actions/runs/47195040658) 均通过。镜像 341,700,394 bytes，运行 247.1 MiB / 131 PIDs。

## HTB Conversor — Root closeout

- **状态：** Release 0.2.0 已在独立分支完成，Root Challenge 已恢复；完整 PR 待提交。
- **攻击链：** 真实绝对上传路径/EXSLT document 写入 -> cron www-data Web Flag -> SQLite MD5 凭据恢复 -> SSH labuser User Flag -> sudo needrestart 3.7 / CVE-2024-48990 -> root-context Python startup module -> Root Flag。
- **验收：** [独立玩家侧 Web→User→Root 完整 E2E #47194759814](https://github.com/10010100111000/AttackBoxModule/actions/runs/47194759814) 通过；正常注册、登录、XSLT 转换与两条独立文件写入路径均有测试。
- **运行边界：** 目标容器需要 per-target `CAP_SYS_PTRACE`，仅作用于私有 PID namespace；不使用 privileged、host PID、SYS_ADMIN 或 Docker Socket。不要将该 capability 添加到全局默认容器配置。
- **交付：** 三个独立 Challenge，原 Web/User Flag 保持不变，Root Flag 由 0.2.0 Manifest 与 Root Challenge 同步。

