# AttackBoxModule 文档入口

本页说明文档用途，**不维护第二份 Lab 数量、下一台机器或 CI 成功率**。

## 实时数据与执行规范

| 想了解什么 | 优先入口 |
|---|---|
| Lab 列表、候选、状态、CI 证据与下一步 | [web-curriculum.json](../catalog/web-curriculum.json) |
| 人类可读 Lab 清单、生成的覆盖摘要 | [EXISTING_WEB_LAB_INVENTORY.md](EXISTING_WEB_LAB_INVENTORY.md) |
| Web 技能结构及完整知识点 ID | [web-competencies.json](../catalog/web-competencies.json) |
| 新 Lab 的 AI 执行入口与范围 | [AGENTS.md](../AGENTS.md) |
| 新 Lab 的 G1–G6 制作、业务、Flag、CI 与交付流程 | [LAB_PRODUCTION_PLAYBOOK.md](LAB_PRODUCTION_PLAYBOOK.md) |
| 新 Lab 的 Challenge 正文、Quiz、Tag、Writeup | [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) |
| **Lab 唯一 Writeup 母稿、Flag 分段与派生工具** | [LAB_WRITEUP_STANDARD.md](LAB_WRITEUP_STANDARD.md) |
| Challenge 主分类与标签 | [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) |
| 课程设计与覆盖逻辑 | [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md) |

## 一台 Lab 的材料分别放在哪里

**Lab 与 Challenge 不是一对一的目录关系。** 一个 `labs/<lab-slug>/` 可以对应多个 `challenges/<不同的 challenge-slug>/`，通过 YAML `lab` 指向同一靶机。Challenge 目录现在直接平铺在 `challenges/` 下，不按类别或 Lab 增加目录层级；题目显示名称来自 Markdown 文件名，可以自由命名。本规范不要求迁移历史内容。

- `labs/<slug>/README.md`：真实组件、Docker 运行约束、可用的 Challenge 范围与验证证据。
- `labs/<slug>/writeup.md`：新 Lab 的**唯一完整题解母稿**，按 Flag 依次编写取旗、原理与修复，不能把未经复现的路径写成已完成。
- `labs/<slug>/writeup-challenges.json`：按 Challenge slug 指定从母稿提取的 Flag 阶段。
- `challenges/<challenge-slug>/<自定义挑战名称>.md`：直接位于 `challenges/` 下的平铺 Challenge，目录名是唯一 Challenge slug，文件名是自由命名的玩家显示名称；每道题通过 YAML `lab` 独立绑定靶机，包含玩家题面、Quiz 与答案。
- `challenges/<challenge-slug>/writeup.md`：从 Lab 母稿按阶段**自动生成**的官方题解（平台解析器可选；本题库制作流程要求已开放题目配备），只包含本题需要的内容；禁止手动维护第二套不同的漏洞解释。生成/校验命令见 [Lab Writeup 标准](LAB_WRITEUP_STANDARD.md)。
- 不能上线的 Root 等阶段放在 Lab 的明确延期文档，而不是继续留作活跃 Challenge。

## 研究资料是制作靶机的正式输入

**不要因为文档是早期研究就忽略、停用或清除它。** 选题从研究资料中发现优质目标；历史研究结论可以继续补充与修订。区别在于：研究文件描述**候选的价值、技术与可行性**；catalog 与当前 GitHub 记录描述**现在是否已制作、已验证或正在制作**。

| 用途 | 主要研究资料 |
|---|---|
| 持续积累与修正各轮调查 | [WEB_RESEARCH_LOG.md](WEB_RESEARCH_LOG.md) |
| 对比有来源的 HTB/PG/VulnHub 等候选 | [WEB_MACHINE_CANDIDATE_CATALOG.md](WEB_MACHINE_CANDIDATE_CATALOG.md) |
| 浏览更多 HTB / PG 机器与原始 Writeup | [HTB_PG_LINUX_MASTER_INDEX.md](HTB_PG_LINUX_MASTER_INDEX.md) |
| 对比真实服务与攻击技术组合 | [WEB_LAB_COMPOSITION_PROPOSALS.md](WEB_LAB_COMPOSITION_PROPOSALS.md) |
| 评估运行时、资源成本和可复用实现 | [MACHINE_ARCHITECTURE_REUSE_RESEARCH.md](MACHINE_ARCHITECTURE_REUSE_RESEARCH.md) |
| 参考此前讨论的机器排期 | [NEXT_WEB_LABS_PLAN.md](NEXT_WEB_LABS_PLAN.md) |
| 选型方法与实现约束 | [WEB_MACHINE_SELECTION.md](WEB_MACHINE_SELECTION.md) |
| HTTP 请求头真实漏洞事件与项目组合研究 | [HTTP_HEADER_SECURITY_LAB_PLAN.md](research/HTTP_HEADER_SECURITY_LAB_PLAN.md) |
| 单机深入研究 | [CHEMISTRY_LAB_PLAN.md](CHEMISTRY_LAB_PLAN.md)、[BROWSED_LAB_PLAN.md](BROWSED_LAB_PLAN.md)、[ENVIRONMENT_LAB_PLAN.md](ENVIRONMENT_LAB_PLAN.md)、[GAVEL_LAB_PLAN.md](GAVEL_LAB_PLAN.md) |
| 历史分支研究与未完成原型 | [归档索引](archive/README.md)：保留旧版研究、ImpressCMS 源码审计与历史设计，不用作当前 Lab 验收状态 |

### 正式制作前的核对

1. 从研究索引和候选库挑选真实、适合学习的机器或技术方向，不因为同类知识点已有靶机就自动排除。
2. 从已有研究出发核对来源、Writeup、实际版本、漏洞条件、镜像成本以及 Docker 可复现性；研究尚未完备的地方继续补足。
3. 和 [catalog/web-curriculum.json](../catalog/web-curriculum.json)、当前 `main/labs/`、正在处理的 PR 去重，确认它不是已完成或正在制作的同一目标。
4. 选定后在开发分支实现并验证，记录对应 Challenge/Flag 和实际 CI 结果，再更新 catalog。**不要用研究文件里的旧“下一台”“已完成”字样代替实时状态，也不要因这些字样丢弃研究内容。**

新 Lab 完成时，必须同步 README、Writeup、活跃 Challenge、Flag 对应关系、catalog 状态和 CI 证据，并运行覆盖报告生成器。具体要求见 [Lab Production Playbook · 文档、提交、发布](LAB_PRODUCTION_PLAYBOOK.md)。已有研究文档继续保留为选题依据，不将其历史状态当作当前结果。

## CI 与交付范围

1. **PR 阶段合并门禁**：必须同时通过 Lab 构建、启动、健康、正常业务、版本化 Flag/Quiz 一致性和**每个实际开放的独立 Flag 获取目标的真实利用 E2E**。Flag 数量不限；同一枚 Flag 被多个 Challenge/Quiz 重复引用时复用同一份阶段证据，不按 Quiz 次数重复测试。后续阶段允许使用已验证的前置立足点；每个独立目标都须实际跨越对应漏洞/权限边界并取得 Flag，不把 smoke 冒充 E2E。
2. **main 阶段**构建和发布改变的目标镜像；不因合并再次执行整套攻击链。
3. 某原题有 Root 不代表本平台必须同时上线 Root。无法在默认 Docker 环境验证的阶段应明确延后，不得用烟雾测试或额外 CI 权限伪装成生产验收。
4. `docs/LAB_SKILL_COVERAGE.md` 与 `docs/EXISTING_WEB_LAB_INVENTORY.md` 内的自动生成内容由 `scripts/generate_lab_skill_coverage.py` 更新，禁止手动维护生成计数。
5. Worker 部署、网络和生产环境运维不属于靶机仓库验收范围。
