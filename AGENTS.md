# AI Agent 指令：新 Lab 制作

> 适用范围：在 AttackBoxModule 中**新建 Lab**，或**继续制作尚未交付的 Lab**。不把当前对已完成旧靶机的反查、历史 Challenge 审稿或批量清理自动纳入本流程；这些另按用户当次任务处理。

## 开始之前

1. 阅读 [Lab 制作流程](docs/LAB_PRODUCTION_PLAYBOOK.md)。进入正式题面阶段再阅读 [Challenge 编写规范](docs/CHALLENGE_AUTHORING.md)、[分类与 Tag 规范](docs/CHALLENGE_TAXONOMY.md)。平台 Markdown 字段以 [AttackBox 内容指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 与实际解析器为准。
2. 核对当前 `main`、目标 Lab 目录、相关 PR 和 `catalog/web-curriculum.json`；历史计划不代表当前进度。一次只制作一台 Lab；不要同时批量改动其他靶机。
3. 如果文档互相矛盾：**用户当前明确要求 > 实际平台解析器/发布机制 > 本文件 > Lab 制作流程 > Challenge 编写规范 > 历史研究或规划**。冲突影响漏洞真实性、发布或资源边界时说明并求证，不私自扩大范围。

## 六条不可跳过的原则

1. **先把靶机做成可正常使用的应用，再定稿玩家题面。** 真实浏览公开页面，检查实际可见的路由、导航、表单和业务闭环；不能只实现漏洞入口。
2. **AI 编写源码可以；伪造真实漏洞不行。** 优先复用许可允许的真实上游组件与受影响版本；原版源码不可得时可以据可信资料重建普通业务。自主设计的训练漏洞不得冒充已知 CVE。
3. **正常路径不能成为摆设。** 可见重要功能应可使用；确实不提供的链接要明确禁用/阻止跳转，不能留下诱导点击的 404、空白页或伪成功响应。不要为了掩盖漏洞无意义扩建页面。
4. **Lab ≠ Challenge。** 一台 Lab 可以承载多个不同 Challenge、多个阶段和 Flag，数量取决于实际学习目标；先实现并验证对应业务/Flag，再完成每份 Challenge 与题解。
5. **Flag 由版本化 CI 制作并同步题目答案。** 同一发布版本不因启动而改变；不要交给 Worker 生成或注入运行时 Flag。CI 至少验证构建、启动、健康、正常业务、关键路径和 Flag/答案一致性。完整进攻性 E2E 可以另做，但**不是默认强制发布门禁**；不能把 smoke 称为攻击链通过。
6. **只操作仓库交付，不接管 Worker 部署。** 本阶段主要是 Linux Docker 靶机；不编造无法复现的 Windows、宿主机或容器逃逸攻击链。

## 完成一台 Lab 时必须交付

- 可构建的 Lab、真实业务功能和健康检查，以及 README 中的 Web 路由/正常交互核查结果。
- 真实漏洞机制和阶段边界的证据；版本化 Flag Manifest、镜像数据、各 `quiz.answer` 一致。
- 对应 Challenge Markdown（标题、正文、Quiz、Tags）及 `writeup.md`，并同步 catalog、必要的生成报告和相关 CI。
- 报告实际执行过的验证、失败或未验证项、PR/合并与 `main` 发布状态；不要声称未执行的验证已通过。

**禁止**：仅按 Writeup 造一个攻击按钮；用假 API、静态响应或测试后门替代真实漏洞；为过 CI 删除业务功能；在玩家题面公布 payload/Flag 路径；在一个 PR 中顺便修改无关 Lab；把旧靶机反查任务自动扩展进本制作流程。
