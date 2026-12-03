# AttackBoxModule — trytopwn Lab 靶机题库

**文档总入口：[docs/README.md](docs/README.md)。** AI 开始制作新 Lab 前先读 [AGENTS.md](AGENTS.md)，再按照 [Lab Production Playbook](docs/LAB_PRODUCTION_PLAYBOOK.md) 完成业务、Flag、CI 与发布流程；正式编写玩家题面时使用 [Challenge Authoring](docs/CHALLENGE_AUTHORING.md)。研究资料仅为选题依据，实际完成状态以当前 main、catalog 和 CI 为准。

**统一的 Web 靶机设计与开发计划：[《Web 靶机全套设计与开发计划》](docs/WEB_LAB_DESIGN.md)。**

这是课程规划与研究入口；**不定义 AI 制作验收门禁**，新 Lab 的执行顺序与交付以 [Lab Production Playbook](docs/LAB_PRODUCTION_PLAYBOOK.md) 为准。**31 类技术专题、219 个细分知识目标、初/中/高训练梯度、现有覆盖、尚缺场景、真实 HTB/OffSec/Vulhub 原题候选与下一台选题流程。** Docker、Flag 与 CI 是选题落地的工程条件，不是题库设计的主体。

机器及候选的**实时主清单**：[catalog/web-curriculum.json](catalog/web-curriculum.json)；技术知识的**唯一技能库**：[catalog/web-competencies.json](catalog/web-competencies.json)。机器实现位于 [labs/](labs/)，平台挑战正文位于 [challenges/](challenges/)，所有 CI 的实际结果请查看 [.github/workflows/](.github/workflows/)。

**验证边界**：新 Lab 合并必须同时通过工程 CI 与**覆盖所有已开放 Flag 的逐阶段真实利用 E2E**。后续阶段允许使用已验证的前置立足点，但不能绕过当前漏洞/权限边界；分阶段全通过不等于从头完整攻击链通过。暂缓阶段不能冒充已验证，禁止模拟漏洞、测试后门或以 `docker exec` / 文件系统挂载读取 Flag 冒充真实取旗。

**工作原则**：一个 Lab 可以复用给多道 Challenge。开发 PR 负责相关构建、功能和已开放目标的验证，`main` 只构建/发布发生变化的靶机镜像，不重复全量 E2E。未验证的阶段明确延期；本仓库不承担 Worker 部署。
