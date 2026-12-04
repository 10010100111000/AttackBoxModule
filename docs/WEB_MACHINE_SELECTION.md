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

HTB HackNet 已完成并进入 main：单台 Debian 12 目标容器的五阶段独立玩家路径 [#47416236959](https://github.com/10010100111000/AttackBoxModule/actions/runs/47416236959) 通过，使用独立 Kali AttackBox 在私有 Docker bridge 上完成 Django SSTI、Mikey SSH、FileBasedCache/Pickle、Sandy、GPG/SQL 备份差异和 Root。正常业务/权限/重启 CI [#47420798171](https://github.com/10010100111000/AttackBoxModule/actions/runs/47420798171) 也通过。镜像 392,610,759 bytes（约 374.4 MiB）；首次运行 206.3 MiB/30 PIDs，重启后 180.9 MiB/27 PIDs。原始 Django 项目源码及精确 Django/MySQL 版本未公开，兼容性边界见 source-lock.json。

下一项收尾任务为 **HTB Conversor Root closeout**：现有 Web/User 两阶段已在 main，needrestart 3.7 / CVE-2024-48990 的 Root 阶段仍待完整验收。仍按单机、一次一台推进，不涉及 Worker。

候选研究继续保留；去重和状态以 [结构化靶机清单](../catalog/web-curriculum.json)、[机器研究目录](../catalog/machine-research.json) 及当前 PR 为准。Java 方向仍排最后。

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
