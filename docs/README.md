# AttackBoxModule 文档入口

本页说明规范、实时课程数据和内部报告的存放位置。

## 实时数据与执行规范

| 想了解什么 | 优先入口 |
|---|---|
| Lab 列表、候选、状态、CI 证据与下一步 | [web-curriculum.json](../catalog/web-curriculum.json) |
| Web 技能结构及完整知识点 ID | [web-competencies.json](../catalog/web-competencies.json) |
| AI 全局执行入口与硬性约束 | [AGENTS.md](../AGENTS.md) |
| Lab 制作、业务、Flag、CI 与交付流程 | [LAB_PRODUCTION_PLAYBOOK.md](LAB_PRODUCTION_PLAYBOOK.md) |
| Challenge 正文、Guided Mode Question/Hint、入口、命名与元数据 | [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) |
| Challenge 文件和 Quiz 格式合约 | [CHALLENGE_AUTHORING_STANDARD.md](CHALLENGE_AUTHORING_STANDARD.md) |
| Lab 外部 Writeup 参考链接规范 | [LAB_WRITEUP_STANDARD.md](LAB_WRITEUP_STANDARD.md) |
| Challenge 主分类与标签 | [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) |
| 课程设计与覆盖逻辑 | [WEB_LAB_DESIGN.md](WEB_LAB_DESIGN.md) |
| **所有 Lab 内部研究、实现和验收报告** | [../reports/README.md](../reports/README.md) |

## 一台 Lab 的材料分别放在哪里

**Lab 与 Challenge 不是一对一的目录关系。** 一个 `labs/<lab-slug>/` 可以对应多个 `challenges/<challenge-slug>/`，通过 YAML `lab` 指向同一靶机。

- `labs/<slug>/README.md`：简明运行说明、组件版本、端口、启动方式、Flag 初始化机制和运行限制；不写成长篇研究或实现报告。
- `labs/<slug>/writeup.md`：第三方作者已经发布的公开 Writeup 参考链接，记录作者、标题和 URL；不写本仓库自己的完整题解。
- `challenges/<challenge-slug>/<显示名称>.md`：唯一的玩家可见 Challenge 正文，包含背景、必要入口、Guided Mode Question/Hint、Flag Quiz、元数据和 Tag。
- **Challenge 目录禁止 `writeup.md`**，也禁止研究报告、实现报告、测试报告和内部技术笔记。AttackBox 会导入 Challenge 目录中的 Markdown，不应把内部内容暴露给学员。
- `reports/<lab-slug>/`：该 Lab 的内部研究报告、实现报告、源码审计、正常业务/浏览器测试、真实利用 E2E 和 CI 验收记录。该目录不属于平台内容导入目录。

## 内部报告规则

所有 Lab 专属研究、实现和验收报告只放在仓库根目录的 `reports/<lab-slug>/`。不要把报告放在 `challenges/`，也不要将报告合并进 Challenge 正文或 Quiz。全局课程规划、分类词表和通用规范仍放在 `docs/`；单台 Lab 的研究和实现记录放在 `reports/`。

## 制作前的来源核对

1. 从可信公开来源核对原题行为、受影响版本、漏洞条件和正常业务。
2. 至少找到一个其他作者已经发布的完整 Writeup，记录在 `labs/<slug>/writeup.md`；不能用官方机器介绍页或本仓库自己的文档代替。
3. 将来源分析和选型依据写入 `reports/<slug>/research.md`，将本仓库复用/重建决策写入 `reports/<slug>/implementation.md`。
4. 将实际执行的构建、正常业务和玩家侧真实利用验证写入 `reports/<slug>/validation.md`；不能把未执行的验证写成通过。

## CI 与交付范围

1. PR 阶段必须通过 Lab 构建、启动、健康、正常业务、版本化 Flag/Quiz 一致性和每个实际开放 Flag 目标的真实玩家侧 E2E。
2. 每道 Challenge 必须从靶机初始状态独立开始；不得复用另一道 Challenge 的运行时状态。
3. `reports/` 只保存内部报告；`labs/<slug>/writeup.md` 只保存第三方参考链接；Challenge 目录不保存任何 Writeup。
4. Worker 部署、网络和生产环境运维不属于靶机仓库验收范围。
