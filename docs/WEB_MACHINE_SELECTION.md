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

## 当前制作顺序与下一台选择

截至 2026-12-06，当前制作队列以 `catalog/machine-research.json` 为准：

- `production_queue.status`：`single_machine_at_a_time`
- `recommended_next`：`await_user_selection`
- `selected_next_new_lab`：`null`

HTB Codify 已由 PR #232 合并 main，完整玩家侧 E2E、普通业务/重启 Smoke、Root 验收、课程目录与 Writeup 一致性均通过，GHCR 镜像已发布。最近完成并合入的独立 Lab 还包括 CodePartTwo（PR #226）、Soulmate（PR #221/#223）、Outbound（PR #220）和 Sau（PR #224，按既定范围只交付 User 阶段）。

此前文档列出的 Perfection、Artificial、HackNet、Outbound、CodePartTwo 等顺序是历史推进记录，不是当前待制作队列。不要把已合并的机器继续列为候选，也不要在用户尚未选择下一台原题时自行开启新的独立 Lab。

### 当前 Web 题库优先事项

用户已指出 Web 题目数量和知识覆盖仍然不足。下一步应先按 Challenge 文件的 YAML frontmatter 统计真实的 `Web Security` 题目数，并关联 `lab`、Tag、Flag 阶段和 `skill_id`；再识别哪些知识点没有独立题目、哪些只有综合链中的一段、哪些缺少基础难度练习。

优先复用已有 Lab，增加真正不同的 Web 目标和训练场景；只有当现有 Lab 无法真实承载目标应用、漏洞机制或服务关系时，才新增独立靶机。不得通过换题面、重复 Flag 或复制漏洞来虚增题目数量。业务逻辑、API、CSRF、JWT、GraphQL、DOM、Race Conditions 等缺口应进入明确的 Web Challenge 规划，而不是只用更多 Linux 提权链填充题库。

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
