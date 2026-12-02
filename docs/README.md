# AttackBoxModule 文档入口

本页说明文档用途，**不维护第二份 Lab 数量、下一台机器或 CI 成功率**。

## 实时数据与执行规范

| 想了解什么 | 优先入口 |
|---|---|
| Lab 列表、候选、状态、CI 证据与下一步 | [web-curriculum.json](../catalog/web-curriculum.json) |
| 人类可读 Lab 清单、生成的覆盖摘要 | [EXISTING_WEB_LAB_INVENTORY.md](EXISTING_WEB_LAB_INVENTORY.md) |
| Web 技能结构及完整知识点 ID | [web-competencies.json](../catalog/web-competencies.json) |
| 每台靶机的制作、Flag、CI、PR 与交接流程 | [LAB_PRODUCTION_PLAYBOOK.md](LAB_PRODUCTION_PLAYBOOK.md) |
| Challenge 主分类与标签 | [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) |
| 课程设计与覆盖逻辑 | [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md) |

## 一台 Lab 的材料分别放在哪里

- `labs/<slug>/README.md`：真实组件、Docker 运行约束、可用的 Challenge 范围与验证证据。
- `labs/<slug>/writeup.md`：发现步骤与已验证路线；不能把未经复现的路径写成已完成。
- `challenges/**/<slug>/*.md`：玩家实际可见的考核目标、Hints 和 quiz 答案。
- 不能上线的 Root 等阶段放在 Lab 的明确延期文档，而不是继续留作活跃 Challenge。

## 历史研究和单台计划（非当前任务队列）

这些资料保留事实来源与探索过程，旧状态数字、候选顺序、旧分支和“下一台”不应再用于执行决策：

- [NEXT_WEB_LABS_PLAN.md](NEXT_WEB_LABS_PLAN.md) — 旧版开发排期
- [WEB_RESEARCH_LOG.md](WEB_RESEARCH_LOG.md) — 研究轮次和来源
- [WEB_MACHINE_CANDIDATE_CATALOG.md](WEB_MACHINE_CANDIDATE_CATALOG.md) — 第一批候选
- [HTB_PG_LINUX_MASTER_INDEX.md](HTB_PG_LINUX_MASTER_INDEX.md) — HTB/PG 文献索引
- [WEB_LAB_COMPOSITION_PROPOSALS.md](WEB_LAB_COMPOSITION_PROPOSALS.md) — 早期组合设想
- [MACHINE_ARCHITECTURE_REUSE_RESEARCH.md](MACHINE_ARCHITECTURE_REUSE_RESEARCH.md) — 技术栈、镜像复用研究
- [WEB_MACHINE_SELECTION.md](WEB_MACHINE_SELECTION.md) — 选型方法
- [BROWSED_LAB_PLAN.md](BROWSED_LAB_PLAN.md)、[ENVIRONMENT_LAB_PLAN.md](ENVIRONMENT_LAB_PLAN.md)、[GAVEL_LAB_PLAN.md](GAVEL_LAB_PLAN.md) — 单机研究/实施记录

## CI 与交付范围

1. **PR 阶段**验证相应 Lab 的构建、健康、功能、版本化 Flag 与当前活跃 Challenge；独立 E2E 成功才记录该范围的 E2E 通过。
2. **main 阶段**构建和发布改变的目标镜像；不因合并再次执行整套攻击链。
3. 某原题有 Root 不代表本平台必须同时上线 Root。无法在默认 Docker 环境验证的阶段应明确延后，不得用烟雾测试或额外 CI 权限伪装成生产验收。
4. `docs/LAB_SKILL_COVERAGE.md` 与 `docs/EXISTING_WEB_LAB_INVENTORY.md` 内的自动生成内容由 `scripts/generate_lab_skill_coverage.py` 更新，禁止手动维护生成计数。
5. Worker 部署、网络和生产环境运维不属于靶机仓库验收范围。
