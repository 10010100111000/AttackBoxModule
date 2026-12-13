# AttackBoxModule 文档入口

本页说明制作规范与课程数据入口。仓库只保留当前有效的制作规范、课程规划资料和必要的技术研究；不维护独立的既有靶机后审查提示词或例行审查报告。

## 实时数据与执行规范

| 想了解什么 | 优先入口 |
|---|---|
| Lab 状态、候选、CI 证据与下一步（结构化真值） | [web-curriculum.json](../catalog/web-curriculum.json) |
| 已完成靶机清单（自动生成的阅读视图） | [EXISTING_WEB_LAB_INVENTORY.md](EXISTING_WEB_LAB_INVENTORY.md) |
| Lab 技能映射（自动生成的阅读视图） | [LAB_SKILL_COVERAGE.md](LAB_SKILL_COVERAGE.md) |
| Web 技能结构及完整知识点 ID | [web-competencies.json](../catalog/web-competencies.json) |
| AI 全局执行入口与硬性约束 | [AGENTS.md](../AGENTS.md) |

| Lab 制作、业务、Flag、CI 与交付流程 | [LAB_PRODUCTION_PLAYBOOK.md](LAB_PRODUCTION_PLAYBOOK.md) |
| Challenge 正文、Guided Mode Question/Hint、入口、命名、元数据与写作规范 | [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) |
| Challenge 文件和 Quiz 格式合约 | [CHALLENGE_AUTHORING_STANDARD.md](CHALLENGE_AUTHORING_STANDARD.md) |
| Lab/Challenge Writeup 写作边界 | [LAB_WRITEUP_STANDARD.md](LAB_WRITEUP_STANDARD.md) |
| Challenge 主分类与标签 | [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) |
| 课程设计与覆盖逻辑 | [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md) |


## 一台 Lab 的材料分别放在哪里

**Lab 与 Challenge 不是一对一的目录关系。** 一个 `labs/<lab-slug>/` 可以对应多个 `challenges/<challenge-slug>/`，通过 YAML `lab` 指向同一靶机。

- `labs/<slug>/README.md`：简明运行说明、组件版本、端口、启动方式、Flag 初始化机制和运行限制。
- `labs/<slug>/writeup.md`：可选的整机级中文概览/Walkthrough，或第三方公开 Writeup 参考；不替代 Challenge 专项题解。
- `challenges/<challenge-slug>/<显示名称>.md`：唯一玩家可见的 Challenge 正文，包含背景、必要入口、Guided Mode Question/Hint、Flag Quiz、元数据和 Tag。
- `challenges/<challenge-slug>/writeup.md`：每道 Challenge 必须提供的、针对当前题目的完整 Writeup，默认中文，前端会展示。
- `reports/<lab-slug>/`：仅在存在长期复用价值、且无法合理放入 Lab README 或 catalog 的独特技术资料时使用；不是每台 Lab 的必需目录，不存放例行审查记录。

## 文档维护原则

- 新靶机制作以 AGENTS.md 和 LAB_PRODUCTION_PLAYBOOK.md 为唯一流程入口。
- 新旧题面内容规则统一由 CHALLENGE_AUTHORING.md 管理；不维护单独的后审查提示词。
- 不为每台 Lab 默认创建研究、实现、验收或 review 报告。运行事实写入 Lab README，机器状态/技能映射/CI 证据写入 catalog。
- 已完成 Lab 清单和技能覆盖表是有用的课程索引，保留并从 catalog 生成/核对，不再创建重复清单。

## Writeup 规则

1. 每道 Challenge 必须有自己的 `challenges/<slug>/writeup.md`，从靶机初始状态讲清当前题目完整路径。
2. Challenge Writeup 默认中文，引用英文第三方资料时保留原作者、标题和链接，并用自己的中文讲解当前靶机的实际行为。
3. Lab 级 `labs/<slug>/writeup.md` 可选，优先有中文整机概览或 Walkthrough；也可以保存第三方参考链接。
4. Challenge Writeup 不能由 Lab Writeup 自动截取，不能假设完成其他 Challenge。
5. reports/ 仅用于长期可复用、无法放入 Lab README 或 catalog 的独特技术资料；不是每台 Lab 的必需交付。

## CI 与交付范围

1. PR 阶段必须通过 Lab 构建、启动、健康、正常业务、版本化 Flag/Quiz 一致性和每个实际开放 Flag 目标的真实玩家侧 E2E。
2. 每道 Challenge 必须从靶机初始状态独立开始；不得复用另一道 Challenge 的运行时状态。
3. Challenge Writeup 必须与对应题目的实际攻击路径和 Flag 目标一致；写作不能代替真实利用验证。
4. Worker 部署、网络和生产环境运维不属于靶机仓库验收范围。
