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

HTB Perfection 已通过 PR #194 合并 main（commit `c57939049814708940f62811ddcda918b918a02c`）。主分支 HTTP ERB SSTI → Hashcat → SSH → sudo 完整攻击链 E2E #47166641613 通过，GHCR 发布 #47166641626 成功；目标镜像 68,073,528 bytes，运行内存 42.74 MiB、11 PIDs。

**HTB Artificial** 已通过 PR #217 合并 main。六阶段独立玩家 E2E [#47383536316](https://github.com/10010100111000/AttackBoxModule/actions/runs/47383536316) 通过，覆盖 HDF5 Lambda 反序列化、SQLite 凭据、SSH、Backrest JWT/快照恢复与 Restic Root。镜像 403,301,796 bytes，运行内存 229.1 MiB / 33 PIDs。

**HTB HackNet** 已完成单容器重建。独立 Kali AttackBox 五阶段玩家路径 [#47416236959](https://github.com/10010100111000/AttackBoxModule/actions/runs/47416236959) 通过：Django 模板注入、Mikey SSH、FileBasedCache pickle、Sandy、GPG 历史 SQL 快照与 Root 凭据复用。母稿与两个累计 Challenge Writeup 已生成，文档同步 CI [#47427739249](https://github.com/10010100111000/AttackBoxModule/actions/runs/47427739249) 通过；主分支正常业务 smoke [#47427739166](https://github.com/10010100111000/AttackBoxModule/actions/runs/47427739166) 通过。GHCR 发布工作流 [#47427662482](https://github.com/10010100111000/AttackBoxModule/actions/runs/47427662482) 成功。五阶段 Flag 通过真实 HTTP、SSH 与 SFTP 路径取得；不涉及 Worker。

**HTB Outbound** 已通过 PR #220 合并 main。必需玩家侧四阶段攻击链与 Writeup 同步 CI [#47420711917](https://github.com/10010100111000/AttackBoxModule/actions/runs/47420711917) 通过；Roundcube CVE-2025-49113、Jacob Session 解密、邮箱/SSH 凭据、User 与 below CVE-2025-27591 Root 均实际验证。主分支 GHCR 发布 [#47426870242](https://github.com/10010100111000/AttackBoxModule/actions/runs/47426870242) 成功，已发布 `outbound-latest` 与 `outbound-sha-16c37fad0a1e`，digest `sha256:6db791c804892af1155ee0387c0e6bab4a90d1044a2e06c8b416620a1f029bda`。镜像 440,599,247 bytes，启动 6 秒，运行 127.8 MiB / 42 PIDs。

**HTB CodePartTwo** 已由用户于 2026-12-05 明确选定为独立 Linux Lab，当前制作分支为 `lab/htb-codeparttwo`。它与现有 HTB Code 是两台不同原题，不合并。真实 js2py 0.74 沙箱逃逸、SQLite/MD5 凭据恢复、SSH 与 NPBackup 3.0.1/Restic 0.17.3 Root 文件读取均已实现；Web、User、Root 三个独立 Flag 及三个渐进式 Challenge 已完成。独立业务、重启持久化、完整玩家 E2E 和题解同步均通过；PR #226 已创建，Lab 镜像构建、CodePartTwo 业务/E2E、Web curriculum、题解一致性及所有受影响的 PR 工作流均已通过，等待合并。PR 合并前不发布 GHCR 镜像、不启动其他新 Lab。候选研究继续冻结；去重和状态以 [结构化靶机清单](../catalog/web-curriculum.json)、[机器研究目录](../catalog/machine-research.json) 及当前 PR 为准。Java 方向仍排最后。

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

## 当前选定的新靶机

**HTB BroScience** 已由用户于 2026-12-22 选定，独立分支为 `lab/htb-broscience`。已完成单容器复刻，保留 PHP 文件读取、账户激活与反序列化、PostgreSQL 凭据恢复、SSH 和证书 CN 命令注入链。最终主线同步版本通过一台全新目标上的完整 Web → User → Root E2E、桌面 Chromium 正常业务检查和重启持久性：[Actions #51048036306](https://github.com/10010100111000/AttackBoxModule/actions/runs/51048036306)。三个独立起步 Challenge 累计 Web、User、Root 三枚 Flag。PR #377 待合并，GHCR 尚未发布。
