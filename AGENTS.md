# AI Agent 指令：新 Lab 制作

> 适用范围：在 AttackBoxModule 中**新建 Lab**，或**继续制作尚未交付的 Lab**。不把当前对已完成旧靶机的反查、历史 Challenge 审稿或批量清理自动纳入本流程；这些另按用户当次任务处理。

## 开始之前

1. 阅读 [Lab 制作流程](docs/LAB_PRODUCTION_PLAYBOOK.md)。进入正式题面阶段再阅读 [Challenge 编写规范](docs/CHALLENGE_AUTHORING.md)、[分类与 Tag 规范](docs/CHALLENGE_TAXONOMY.md)。平台 Markdown 字段以 [AttackBox 内容指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 与实际解析器为准。
2. 核对当前 `main`、目标 Lab 目录、相关 PR 和 `catalog/web-curriculum.json`；历史计划不代表当前进度。一次只制作一台 Lab；不要同时批量改动其他靶机。
3. 如果文档互相矛盾：**用户当前明确要求 > 实际平台解析器/发布机制 > 本文件 > Lab 制作流程 > Challenge 编写规范 > 历史研究或规划**。冲突影响漏洞真实性、发布或资源边界时说明并求证，不私自扩大范围。

**CI 术语统一**：本文所称的「逐阶段真实利用 E2E」是新 Lab 的**强制合并验收**，要求真正完成各开放阶段的漏洞利用及取旗验证；工程 smoke、静态检查和仅读取 Flag 数据不能替代该验收。

## 六条不可跳过的原则

1. **先把靶机做成可正常使用的应用，再定稿玩家题面。** 真实浏览公开页面，检查实际可见的路由、导航、表单和业务闭环；不能只实现漏洞入口。
2. **AI 编写源码可以；伪造真实漏洞不行。** 优先复用许可允许的真实上游组件与受影响版本；原版源码不可得时可以据可信资料重建普通业务。自主设计的训练漏洞不得冒充已知 CVE。
3. **正常路径不能成为摆设。** 可见重要功能应可使用；确实不提供的链接要明确禁用/阻止跳转，不能留下诱导点击的 404、空白页或伪成功响应。不要为了掩盖漏洞无意义扩建页面。
4. **Lab ≠ Challenge，目录平铺且名称自由。** 新 Challenge 的路径是 `challenges/<唯一 challenge-slug>/<自定义显示名>.md`，不按类别/Lab 增加中间目录；显示名称来自文件名，YAML `lab` 才决定绑定哪台靶机。一台 Lab 可以有多道名称不同的 Challenge、多枚 Flag；后面的综合题可复用前置 Flag 和已通过的阶段 E2E，不必生成新 Flag 或重复验收。先实现并验证真实目标，再完成各题面与题解。
5. **版本化 Flag + 逐阶段真实利用 E2E 是合并门禁。** CI 生成或复用版本 Manifest，烘焙到镜像并同步所有 `quiz.answer`，不由 Worker 在运行时生成/注入。CI 必须同时通过工程检查和本 Lab 每个**实际开放的不同取旗阶段**的真实利用验证（不按重复出现的 Quiz 计次）：从玩家可访问的接口/权限出发，实际跨越当前阶段的漏洞或权限边界并取回 Flag，与 Manifest、各 Challenge 答案逐一比对。可从**已验证的前置立足点**开始后续阶段，不要求每阶段重复全链；不可跳过当前阶段、直接读目标数据或用 smoke 冒充 E2E。**任一开放阶段 E2E 未通过不得合并 Lab PR。**
6. **只操作仓库交付，不接管 Worker 部署。** 本阶段主要是 Linux Docker 靶机；不编造无法复现的 Windows、宿主机或容器逃逸攻击链。

## 完成一台 Lab 时必须交付

- 可构建的 Lab、真实业务功能和健康检查，以及 README 中的 Web 路由/正常交互核查结果。
- 真实漏洞机制和阶段边界的证据；版本化 Flag Manifest、镜像数据、各 `quiz.answer` 一致；**每个开放阶段的真实利用 E2E PASS、前置立足点证据、CI 运行链接与提交 SHA**。
- 对应 Challenge Markdown（标题、正文、Quiz、**至少 1 个真实考点的 Tag；Web 漏洞统一使用规范表的唯一名称（如 SQLi、XSS，不得自造别名）**）及 **原理驱动的题解**：先在 `labs/<slug>/writeup.md` 按 Flag 阶段写完整、经证据验证的唯一母稿，**每拿到一枚 Flag 就紧接着解释其概念、漏洞根因和修复**；再通过 [Lab Writeup 生成规范](docs/LAB_WRITEUP_STANDARD.md) 的 `scripts/sync_challenge_writeups.py` 逐阶段提取为各 `challenges/<challenge-slug>/writeup.md`，禁止为每道 Challenge 单独重写技术解释。采用专业技术书籍风格，杜绝空泛 AI 套话；同时同步 catalog、必要的报告和 CI。
- 报告实际执行过的验证、失败或未验证项、PR/合并与 `main` 发布状态；不要声称未执行的验证已通过。

**禁止**：用容器内文件读取、直连后台数据库、Docker exec、挂载目标目录、伪造利用输出或测试后门替代阶段 E2E；仅按 Writeup 造一个攻击按钮；用假 API、静态响应或测试后门替代真实漏洞；为过 CI 删除业务功能；在玩家题面公布 payload/Flag 路径；在一个 PR 中顺便修改无关 Lab；把旧靶机反查任务自动扩展进本制作流程。
