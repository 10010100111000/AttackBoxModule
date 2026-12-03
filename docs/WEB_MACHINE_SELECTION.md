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

**HTB Health** 已通过 [PR #198](https://github.com/10010100111000/AttackBoxModule/pull/198) 合并 main，完整玩家侧 Web→User→Root E2E、正常业务、题解校验和 GHCR 发布均成功。镜像已发布：`ghcr.io/10010100111000/attackbox-labs:health-latest`。

用户要求继续挑选新的独立靶机，不因已有部分交付的机器阻塞新选题。当前选择 **HTB Horizontall**，独立分支为 `lab/htb-horizontall`。其核心路径为静态 Vue SPA 隐藏 API vhost → 真实 Strapi 3.0.0-beta.17.4 密码重置与插件安装漏洞 → strapi User Flag → localhost-only Laravel/Ignition CVE-2021-3129 → Root Flag。只做一个 Docker 目标容器，内部服务保持 Loopback；玩家域名改为 `horizontall.test` 与 `api-prod.horizontall.test`，不使用 HTB 原域名。当前已完成来源/版本锁定和单容器设计，正在制作真实应用与运行环境。

Conversor 当前 Web/User 交付保留，needrestart Root 仍是 deferred；它不阻塞本次新机器制作。Horizontall 完成后统一 PR。Worker 部署不属于本制作流程。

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
