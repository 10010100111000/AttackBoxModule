# AttackBoxModule — trytopwn Lab 靶机题库

**文档总入口：[docs/README.md](docs/README.md)。** AI 开始制作新 Lab 前先读 [AGENTS.md](AGENTS.md)，再按照 [Lab Production Playbook](docs/LAB_PRODUCTION_PLAYBOOK.md) 完成业务、Flag、CI 与发布流程；正式编写玩家题面时使用 [Challenge Authoring](docs/CHALLENGE_AUTHORING.md)。研究资料仅为选题依据，实际完成状态以当前 main、catalog 和 CI 为准。单台 Lab 的内部研究、实现和验收报告统一存放在 [reports/](reports/)，不进入 Challenge。

**统一的 Web 靶机设计与开发计划：[《Web 靶机全套设计与开发计划》](docs/WEB_LAB_DESIGN.md)。**

这是课程规划与研究入口；**不定义 AI 制作验收门禁**，新 Lab 的执行顺序与交付以 [Lab Production Playbook](docs/LAB_PRODUCTION_PLAYBOOK.md) 为准。**31 类技术专题、219 个细分知识目标、初/中/高训练梯度、现有覆盖、尚缺场景、真实 HTB/OffSec/Vulhub 原题候选与下一台选题流程。** Docker、Flag 与 CI 是选题落地的工程条件，不是题库设计的主体。

机器及候选的**实时主清单**：[catalog/web-curriculum.json](catalog/web-curriculum.json)；技术知识的**唯一技能库**：[catalog/web-competencies.json](catalog/web-competencies.json)。机器实现位于 [labs/](labs)，平台挑战正文位于 [challenges/](challenges)，内部报告位于 [reports/](reports)，所有 CI 的实际结果请查看 [.github/workflows/](.github/workflows)。每道 Challenge 都必须有同目录的中文优先 `writeup.md`，供 AttackBox 前端展示；`labs/<slug>/writeup.md` 可选，用于整机中文 Walkthrough 或第三方参考。内部报告只放在 `reports/<slug>/`。

**验证边界**：新 Lab 的 Flag 数量不设上限；Flag 生成/复用、靶机初始化数据写入、Manifest 与所有相关 Challenge `quiz.answer` 一致性，必须在 PR 阶段完成并随 PR 合入 `main`。PR 合并门禁同时要求工程 CI 与每个实际开放的独立 Flag 获取目标的真实玩家侧 E2E；重复引用同一 Flag 不重复计次，后续阶段可以复用已验证的前置立足点。各 Lab 可使用不同的 Flag 结构和专属测试脚本，不强制统一攻击链或 E2E 模板。`docker exec`、数据库查询或文件检查可以用于验证初始化和 Flag 写入，但不能冒充玩家侧真实利用。`main` 镜像工作流只构建并发布发生变化的 Lab，不重新生成/检查 Flag，也不修改 Challenge。

**工作原则**：一个 Lab 可以复用给多道 Challenge，Flag 与 Quiz 数量不设固定上限。PR 负责该 Lab 的 Flag/Manifest/Challenge 同步、工程 CI，以及每个实际开放的独立 Flag 获取目标的玩家侧真实利用 E2E；测试脚本由各 Lab 自己维护，不要求统一模板。`main` 只构建/发布发生变化的靶机镜像，不承担 Flag 校验或靶机测试。本仓库不承担 Worker 部署。

**内容边界**：Challenge 目录包含玩家可见题面、必需的专项 `writeup.md` 和必要资源；不放研究报告、实现报告或测试验收报告。所有 Lab 专属内部研究、实现和验收记录只放在 `reports/<lab-slug>/`。
