# AI Agent 指令：新 Lab 制作

> 适用范围：在 AttackBoxModule 中**新建 Lab**，或**继续制作尚未交付的 Lab**。不把当前对已完成旧靶机的反查、历史 Challenge 审稿或批量清理自动纳入本流程；这些另按用户当次任务处理。

## 开始之前

1. 阅读 [Lab 制作流程](docs/LAB_PRODUCTION_PLAYBOOK.md)。进入正式题面阶段再阅读 [Challenge 编写规范](docs/CHALLENGE_AUTHORING.md)、[分类与 Tag 规范](docs/CHALLENGE_TAXONOMY.md)。平台 Markdown 字段以 [AttackBox 内容指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 与实际解析器为准。
2. 核对当前 `main`、本任务目标 Lab 目录、相关 PR 和 `catalog/web-curriculum.json`；历史计划不代表当前进度。每台靶机使用独立分支和独立 PR。只修改当前任务明确授权的文件；不得改动其他分支或无关靶机。
3. **每台 Lab 开始前必须做 Source First 检索**：先找原题应用/后端项目及其准确版本，再找可复用的前端模板、组件和静态资源。分别判断哪些代码能直接复用、哪些只是 UI 模板、哪些目标特定漏洞逻辑必须自己实现；核对许可证、版本兼容和维护状态。禁止未检索就从空白开始手写整套页面。
4. 如果文档互相矛盾：**用户当前明确要求 > 实际平台解析器/发布机制 > 本文件 > Lab 制作流程 > Challenge 编写规范 > 历史研究或规划**。冲突影响漏洞真实性、发布或资源边界时说明并求证，不私自扩大范围。

**CI 职责统一**：每台 Lab 的 PR 合并门禁必须同时通过两部分：①工程 CI（构建、启动、健康、端口、正常业务、Flag 初始化及 Manifest/Challenge 一致性）；②逐阶段真实利用 E2E。每个实际开放的独立 Flag 获取目标，都必须由隔离、非特权的独立攻击端经玩家可达入口触发真实漏洞或权限边界并取回对应 Flag，再与版本 Manifest 和所有引用它的 Challenge `quiz.answer` 精确比对。后续阶段可以复用已验证的前置立足点；同一枚 Flag 在多个 Quiz/Challenge 中重复引用不重复计次，但不能省略任何独立取旗目标。Flag 生成/复用、靶机初始化数据写入、Manifest 与答案同步均在 PR 准备/测试阶段完成，并随 PR 合入 `main`。各 Lab 可以保留不同 Flag 结构、攻击链和测试脚本，不要求统一 E2E 模板。`main` 的镜像工作流只构建并发布已验收镜像，不生成、检查或同步 Flag，也不修改 Challenge。

## 六条不可跳过的原则

1. **先把靶机做成可正常使用、值得探索的应用，再定稿玩家题面。** 研究原题公开页面、导航、路由和可发现入口，尽可能还原；资料不完整时，主动判断 Web 是否过薄、是否只剩利用链入口，并按网站定位合理补充少量自然页面、普通内容与兔子洞（Rabbit Holes），给玩家真实探索空间。新增页面要符合业务，不伪称已证实的原题内容，也不堆砌空壳。
2. **AI 编写源码可以；伪造真实漏洞不行。** 优先复用许可允许的真实上游组件与受影响版本；原版源码不可得时可以据可信资料重建普通业务。自主设计的训练漏洞不得冒充已知 CVE。
3. **正常路径不能成为摆设。** 重要或原题真实存在的功能应可正常使用；玩家可见的可点击入口必须有合理去向，不得意外出现 404/503/500、服务器异常或空白错误页。暂不提供的入口应明确禁用或展示说明；不要用伪成功响应冒充功能，也不要为掩盖漏洞无意义扩建页面。
4. **Lab ≠ Challenge，目录平铺且名称自由。** 新 Challenge 的路径是 `challenges/<唯一 challenge-slug>/<自定义显示名>.md`，不按类别/Lab 增加中间目录；显示名称来自文件名，YAML `lab` 才决定绑定哪台靶机。一台 Lab 可以有任意数量的独立 Flag 和多道 Challenge，不设两枚、三枚或固定阶段数上限，也不强制 Web→User→Root 或必须包含 Root。一个 Challenge 可以包含多个 Quiz；多个 Challenge 可以复用前置 Flag 和已通过的阶段 E2E。同一枚 Flag 被重复引用不算新增取旗目标。Flag 数量与阶段由真实业务、漏洞和权限边界决定，不为凑数量制造目标。
5. **PR 阶段固定 Flag，main 只构建发布。** 每台 Lab 可以按自身结构使用独立脚本或 CI 生成/复用版本 Manifest，将 Flag 写入真实初始化数据，并同步所有相关 Challenge 的 `quiz.answer`；这些产物必须在 PR 中落地。PR CI 必须检查 Manifest、靶机种子/初始化数据、Challenge 答案是否一致，验证容器启动和必要业务路径，并对每个实际开放的独立 Flag 获取目标执行真实玩家侧 E2E。不由 Worker 在运行时生成/注入 Flag；同一版本重建和重启必须保持答案不变。合并到 `main` 后，镜像发布工作流只构建和推送已验收代码，不重新生成/检查 Flag，也不修改 Challenge。
6. **只操作仓库交付，不接管 Worker 部署。** 本阶段主要是 Linux Docker 靶机；不编造无法复现的 Windows、宿主机或容器逃逸攻击链。

## 完成一台 Lab 时必须交付

- 可构建的 Lab、真实业务功能和健康检查，以及 README 中的 Web 路由/正常交互核查结果。
- 真实漏洞机制和阶段边界的证据；版本化 Flag Manifest、靶机初始化数据、各 `quiz.answer` 一致；**所有实际开放的独立 Flag 获取目标均有真实玩家侧 E2E 证据**；PR CI 运行链接与提交 SHA；实际执行过的其他测试及未验证项如实记录。
- 对应 Challenge Markdown（标题、正文、Quiz、**至少 1 个真实考点的 Tag；Web 漏洞统一使用规范表的唯一名称（如 SQLi、XSS，不得自造别名）**）及 **原理驱动的题解**：先在 `labs/<slug>/writeup.md` 按 Flag 阶段写完整、经证据验证的唯一母稿，**每拿到一枚 Flag 就紧接着解释其概念、漏洞根因和修复**；再通过 [Lab Writeup 生成规范](docs/LAB_WRITEUP_STANDARD.md) 的 `scripts/sync_challenge_writeups.py` 逐阶段提取为各 `challenges/<challenge-slug>/writeup.md`，禁止为每道 Challenge 单独重写技术解释。采用专业技术书籍风格，杜绝空泛 AI 套话；同时同步 catalog、必要的报告和 CI。
- 报告实际执行过的验证、失败或未验证项、PR/合并与 `main` 发布状态；不要声称未执行的验证已通过。

**禁止**：用测试后门、假 API、硬编码响应或伪造输出冒充真实漏洞/业务；把通过 `docker exec`、数据库直读或文件挂载取得 Flag 的工程检查冒充玩家侧真实利用。允许在 PR 工程 CI 中使用容器内命令、数据库查询或文件检查验证初始化、Flag 写入、权限、服务状态和诊断，但必须明确标注为工程检查。不得为过 CI 删除业务功能；不得在玩家题面公布 payload/Flag 路径；不得在一个 PR 中顺便修改无关 Lab；不得把旧靶机反查任务自动扩展进本制作流程。
