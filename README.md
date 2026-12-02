# AttackBoxModule — trytopwn Lab 靶机题库

**文档总入口：[docs/README.md](docs/README.md)。** 从结构化 catalog 核对实时状态；从 [Lab Production Playbook](docs/LAB_PRODUCTION_PLAYBOOK.md) 阅读实际制作与交接流程。研究资料用于筛选和设计下一台靶机，具体是否已完成与能否开工再核对当前 main 和 CI。

**统一的 Web 靶机设计与开发计划：[《Web 靶机全套设计与开发计划》](docs/WEB_LAB_DESIGN.md)。**

这是题库规划入口；逐台执行顺序、E2E 验收步骤、GitHub 合并流程和新会话交接以 [Lab Production Playbook](docs/LAB_PRODUCTION_PLAYBOOK.md) 为准。**31 类技术专题、219 个细分知识目标、初/中/高训练梯度、现有覆盖、尚缺场景、真实 HTB/OffSec/Vulhub 原题候选与下一台选题流程。** Docker、Flag 与 CI 是选题落地的工程条件，不是题库设计的主体。

机器及候选的**实时主清单**：[catalog/web-curriculum.json](catalog/web-curriculum.json)；技术知识的**唯一技能库**：[catalog/web-competencies.json](catalog/web-competencies.json)。机器实现位于 [labs/](labs/)，平台挑战正文位于 [challenges/](challenges/)，所有 CI 的实际结果请查看 [.github/workflows/](.github/workflows/)。

**验证边界**：区分构建/启动 smoke 与完整攻击链 E2E。验收结果只覆盖当前实际发布的 Challenge/Flag；暂缓的 Root 阶段不能冒充已验证。禁止模拟漏洞、测试后门或以 `docker exec` / 文件系统挂载读取 Flag 冒充攻击链验收。

**工作原则**：一个 Lab 可以复用给多道 Challenge。开发 PR 负责相关构建、功能和已开放目标的验证，`main` 只构建/发布发生变化的靶机镜像，不重复全量 E2E。未验证的阶段明确延期；本仓库不承担 Worker 部署。
