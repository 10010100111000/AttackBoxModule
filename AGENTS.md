# AI Agent 指令：Lab 制作与 Challenge 审稿

> 适用范围：在 AttackBoxModule 中**新建 Lab、继续制作尚未交付的 Lab，或按用户要求复审/修订 main 中已有 Lab 的 Challenge**。新 Lab 与旧 Challenge 复审是两种任务：旧内容复审必须按用户指定的 Lab **逐台处理**，不得默认批量改写全部题库；新 Lab 仍按独立分支和 PR 交付。全局提示词/规范文件按用户明确要求更新，不要把它们混入某台 Lab 的分支。

## 开始之前

1. 阅读 [Lab 制作流程](docs/LAB_PRODUCTION_PLAYBOOK.md)。进入正式题面阶段再阅读 [Challenge 编写规范](docs/CHALLENGE_AUTHORING.md)、[分类与 Tag 规范](docs/CHALLENGE_TAXONOMY.md)。复审 main 中的既有 Lab 时，使用可复制的 [既有 Lab 单台自动检查与修订提示词](docs/EXISTING_LAB_REVIEW_PROMPT.md)。平台 Markdown 字段以 [AttackBox 内容指南](https://github.com/10010100111000/attackbox/blob/main/docs/content-authoring.md) 与实际解析器为准。
2. 核对当前 `main`、本任务目标 Lab 目录、相关 PR 和 `catalog/web-curriculum.json`；历史计划不代表当前进度。每台靶机使用独立分支和独立 PR。只修改当前任务明确授权的文件；不得改动其他分支或无关靶机。
3. **每台 Lab 开始前必须做 Source First 检索**：先找原题应用/后端项目及其准确版本，再找可复用的前端模板、组件和静态资源。分别判断哪些代码能直接复用、哪些只是 UI 模板、哪些目标特定漏洞逻辑必须自己实现；核对许可证、版本兼容和维护状态。禁止未检索就从空白开始手写整套页面。
4. 如果文档互相矛盾：**用户当前明确要求 > 实际平台解析器/发布机制 > 本文件 > Lab 制作流程 > Challenge 编写规范 > 历史研究或规划**。冲突影响漏洞真实性、发布或资源边界时说明并求证，不私自扩大范围。


## Challenge Writeup 与内部报告规则

1. **每道 Challenge 都必须有自己的完整 Writeup。** 文件路径固定为 `challenges/<challenge-slug>/writeup.md`，与该 Challenge 的正文 Markdown 同目录。它是玩家可见的正式学习内容，会同步到 AttackBox 前端；不得因为它会展示给玩家而删除或省略。
2. **Challenge Writeup 必须针对当前 Challenge 单独编写。** 不得把整台 Lab 的通用 Walkthrough 原样复制到每道题，也不得依靠 `labs/<slug>/writeup.md` 自动截取生成。Writeup 必须严格匹配本题的考察范围，并从靶机初始状态讲清本题完整可行路径。若本题是 Web-only，只写本题 Web 路径；若本题目标是 User/Root，则必须包含从初始状态到该目标所需的全部侦察、Web/服务访问、凭据发现和权限提升步骤，不能假设玩家完成过其他 Challenge。
3. **Challenge Writeup 是教学解答，不是内部报告。** 应写清观察依据、分析推理、关键命令/请求、必要的 Payload、真实结果、答案如何得出、Flag 如何取得、关键技术原理、正常实现与当前后端行为的差异、漏洞根因和修复建议。默认使用中文，保留通用英文技术术语；命令、路径、参数和响应应与当前 Lab 真实实现一致。不得编造未验证的输出或开发者动机，也不得把测试后门当作利用过程。玩家可见正文和 Writeup 不得解释兄弟 Challenge 的关系、共享 Flag、拆分原因或平台内部约束；这些内容只放 reports/<lab-slug>/。
4. **Lab 级 Writeup 是可选的整机参考材料。** `labs/<lab-slug>/writeup.md` 可以保留一份整台 Lab 的总览/完整攻击链，也可以整理第三方作者的公开 Writeup 参考链接；它不是 Challenge Writeup 的替代品。优先提供中文内容：可以自己写中文整机 Walkthrough，也可以基于可信英文资料做有来源标注的中文整理/翻译。若引用或转载第三方内容，保留作者、标题、原文链接和许可/授权信息；不要把整篇受版权保护的文章无授权原样复制。
5. **内部研究、实现和验收报告统一放在仓库根目录的 `reports/<lab-slug>/`。** 推荐 `research.md`、`implementation.md`、`validation.md`；可以按需拆分。报告可以记录原题研究、源码审计、技术选择、实现差异、漏洞证据、测试结果、CI 链接和未完成事项，但不得合并进 Challenge 正文或 Challenge Writeup。
6. `labs/<lab-slug>/README.md` 只维护运行与维护所需的简明事实：组件/版本、端口、环境变量、构建运行方式、Flag 初始化机制和已知运行限制。详细研究和实现过程放在 `reports/<lab-slug>/`。
7. **不要把内部研究/实现/测试报告放进 `challenges/`。** 允许并要求的 `challenges/<slug>/writeup.md` 是针对本题的玩家教学解答，不属于内部报告。
8. 复审旧题时必须逐台处理：检查该 Lab 的实现、README、Flag/攻击链证据、关联 Challenge 正文、每份 Challenge Writeup、Quiz、Tag 和元数据；只修当前指定 Lab，不顺手批量改其他 Lab。旧 Writeup 若由历史母稿生成或范围不匹配，应在复审该 Challenge 时按本规则重写，不能直接视为合格。


9. **Writeup 操作完整性门槛**：每份玩家题解必须从靶机初始状态给出可执行的完整步骤。每次从侦察、资源发现、漏洞触发、身份确认、权限枚举到 Flag 读取的状态变化，都必须附有真实命令/HTTP 请求/Payload 和必要输出；明确命令是在攻击沙箱、浏览器、HTTP 请求还是目标 Shell 中执行。尚未取得目标 Shell 时，不得突然要求读者在目标终端执行命令；HTTP RCE 路径的后续枚举与取旗也必须展示 HTTP 请求。禁止用“利用成功后”“取得执行上下文后”“检查权限后读取 Flag”等空洞过渡语句代替操作。公开 Writeup 可作为来源，但必须按当前镜像校正，不能只贴链接或照搬原题路径。Flag 获取给出准确操作和执行身份，Flag 值仅用占位符。输出必须由源码、E2E 或真实验证支持，未执行示例不得伪装成实测。合并前必须以全新读者视角逐步检查，任何需要自行猜测关键命令或执行位置的 Writeup 均不合格。

## Challenge 统一规则（新题与旧题复审都必须遵守）

1. **每一道 Challenge 都必须从靶机初始状态独立开始。** 不得依赖另一道 Challenge 的完成记录、Flag、账户、凭据、Shell、Session、Token、数据库状态或其他运行时成果。User / Root 专项 Challenge 也必须包含从初始状态到目标的完整可行路径；不能要求用户先完成 Web Challenge，也不能在正文写“取得 User 后”“完成上一阶段后”等前提。如果当前 Lab 无法从初始状态独立到达某个目标，就先调整 Lab/Challenge 设计，不得把跨 Challenge 状态依赖包装成前置条件。一个 Challenge 内部的多步攻击链可以自然复用本题前面建立的状态。

2. **Web 入口按考察目标决定是否披露。**
   - 纯 Web 渗透测试 Challenge 不考察网络侦察：正文必须给一个明确的公开入口。直接 IP 访问必须写完整端口；依赖域名时必须明确域名，并说明沙箱 DNS/hosts 是否需要修改以及具体必要配置。不得让用户猜测连接方式。
   - 从 Web 入口一路考察到 User Flag，或需要通过网络侦察发现目标服务/虚拟主机的 Challenge：不要在正文给出 URL、主机名、端口、DNS/hosts 配置或其他枚举结果；侦察本身就是考点。
   - 其他类型按实际考察边界提供最少但足够的初始环境信息；不能给出本应由玩家发现的攻击面。

3. **Question 采用 HTB Labs Guided Mode 的靶机特定任务思路。** `kind: question` 必须使用中文，围绕当前 Lab 的真实细节，允许考察：(a) 侦察/操作得到的具体事实与结果；(b) 对实际响应、数据或系统行为的分析判断；(c) 当前漏洞的成因、利用条件或权限边界理解。每道 Question 都必须有可验证的标准答案，问题应简短、具体、明确，答案尽量是可自动判题的标准技术术语（通常保留英文）、数值、路径、账户或其他简短事实；禁止 Yes/No 判断题、长篇自由文本答案、泛泛理论题、空洞的“应该怎么做”、与当前攻击链无关的知识点、只能通过内部源码/开发文档获知的实现细节、重复考点或为了凑数量制造问题。Question 是过程中的检查点，不代替最终 Flag。

4. **Hint 必须针对当前靶机和当前问题。** 可以指出值得检查的具体业务区域、证据类型、响应差异、账户关系或技术概念；应帮助用户跨越当前障碍，但不能直接给出标准答案、完整命令序列、Payload、凭据、隐藏路径或完整利用链。不要因为担心剧透而一律删除 Hint，也不要用“检查 Web 服务”这类没有帮助的泛泛提示。

5. **Flag 只表示真实取旗目标。** `kind: flag` 用于提交靶机中实际存在的 Flag；新建或重新生成的 Flag 必须使用 `TTP{...}` 前缀，Flag 的目标、答案和版本 Manifest 必须与真实初始化数据一致。不要把普通知识问答伪装成 Flag，也不要用 Question 替代本应存在的真实取旗目标。

6. **Challenge 名称必须有辨识度，不使用数字编号。** Markdown 文件名是玩家看到的显示名称；Challenge slug 是唯一目录标识。名称应简洁、自然、贴合业务场景或目标对象，能区分同一 Lab 下的其他 Challenge；禁止使用 `01-`、`02-`、`Challenge 1`、`Stage 2` 等排序编号或纯阶段名，也避免“Web Challenge”“User Flag”“Root Access”等无法区分题目内容的泛名。不得为了编号排序而在显示名称或 slug 前添加数字。名称不得泄露具体漏洞利用方法。

7. **每份 Challenge 的 YAML 元数据必须完整。** 新建或修订后的 Challenge 必须包含 `category`、`tags`、`summary`、`level`、`lab`。Tag 至少 1 个、最多 8 个，使用受控词表中的规范名称，并且确实对应本题考点；不得漏写、凑数或使用自造别名。

8. **复审旧题必须逐台、以实际 Lab 为依据。** 用户指定某台 Lab 时，先检查该 Lab 的真实实现、README、Flag/攻击链证据、所有关联 Challenge、每份 Challenge Writeup、Quiz、Tag 和元数据；按本规范修订该 Lab 的相关文件，不顺手批量改其他 Lab。内部研究/实现/验收报告只写入 `reports/<lab-slug>/`。静态润色不能代替对入口、答案、漏洞、Writeup 和 Flag 的事实核对。

**CI 职责统一**：新建 Lab 或修改靶机核心实现的 PR，合并门禁必须同时通过两部分：①工程 CI（构建、启动、健康、端口、正常业务、Flag 初始化及 Manifest/Challenge 一致性）；②受影响路径的真实利用 E2E。复审 main 中的既有 Lab 时，如果本次只修改 Challenge 正文、YAML、Tag、Question/Hint、Writeup、内部报告、README 或其他不改变靶机运行行为的内容，不要求重新执行完整 E2E；仍须完成静态检查和 Flag/Manifest/Quiz 一致性检查。只修改 Flag 值、Manifest、生成器或发布/校验工作流时，执行相应的生成器/解析器/一致性检查，不因这些非核心变更自动要求完整玩家侧 E2E。只有靶机核心代码或运行行为发生变化时，才对受影响 Challenge 路径执行真实 E2E。每份 Challenge 的玩家侧 E2E 必须从全新实例/靶机初始状态执行该 Challenge 自己的完整路径，不能导入另一道 Challenge 的账户、凭据、Shell、Session 或其他运行时成果。同一 Challenge 内的多步链可以在同一测试运行中复用本题前面建立的立足点。每个实际开放的独立 Flag 获取目标，都必须由隔离、非特权的独立攻击端经玩家可达入口触发真实漏洞或权限边界并取回对应 Flag，再与版本 Manifest 和所有引用它的 Challenge `quiz.answer` 精确比对；同一 Flag 在同一完整路径中重复引用不重复计次，但不得因此省略某道 Challenge 从初始状态独立开始的验证。Flag 生成/复用、靶机初始化数据写入、Manifest 与答案同步均在 PR 准备/测试阶段完成，并随 PR 合入 `main`。各 Lab 可以保留不同 Flag 结构、攻击链和测试脚本，不要求统一 E2E 模板。`main` 的镜像工作流只构建并发布已验收镜像，不生成、检查或同步 Flag，也不修改 Challenge。

**不设置人工审查门槛**：不要求用户或第三方 reviewer 额外进行人工验收、签字或填写审查状态；`catalog/web-curriculum.json` 中不得新增 `manual_validation`、reviewer、reviewed_at 等人工验收字段。靶机运行行为由工程 CI 与真实玩家侧 E2E 验收；仅修改题面/Writeup/报告等不改变运行行为的内容时，执行静态结构与 Flag/Manifest/Quiz 一致性检查即可。代理进行的源码、题面和 Writeup 核对属于任务执行，不构成额外人工审批门槛。

## 六条不可跳过的原则

1. **先把靶机做成可正常使用、值得探索的应用，再定稿玩家题面。** 研究原题公开页面、导航、路由和可发现入口，尽可能还原；资料不完整时，主动判断 Web 是否过薄、是否只剩利用链入口，并按网站定位合理补充少量自然页面、普通内容与兔子洞（Rabbit Holes），给玩家真实探索空间。新增页面要符合业务，不伪称已证实的原题内容，也不堆砌空壳。
2. **AI 编写源码可以；伪造真实漏洞不行。** 优先复用许可允许的真实上游组件与受影响版本；原版源码不可得时可以据可信资料重建普通业务。自主设计的训练漏洞不得冒充已知 CVE。
3. **正常路径不能成为摆设。** 重要或原题真实存在的功能应可正常使用；玩家可见的可点击入口必须有合理去向，不得意外出现 404/503/500、服务器异常或空白错误页。暂不提供的入口应明确禁用或展示说明；不要用伪成功响应冒充功能，也不要为掩盖漏洞无意义扩建页面。
4. **Lab ≠ Challenge，目录平铺且名称自由。** 新 Challenge 的路径是 `challenges/<唯一 challenge-slug>/<有辨识度的显示名称>.md`，不按类别/Lab 增加中间目录；显示名称来自文件名，YAML `lab` 才决定绑定哪台靶机。显示名称和 slug 均不得添加数字序号；名称应贴合业务或目标对象，避免“Challenge 1”“Stage 2”“Web Challenge”“User Flag”等编号式或泛化名称。一台 Lab 可以有任意数量的独立 Challenge、Question 和 Flag，不设固定阶段数，也不强制 Web→User→Root 或必须包含 Root。**每道 Challenge 都从靶机初始状态独立开始**；同一 Lab 的不同 Challenge 可以引用相同 Flag，但必须各自具备从初始状态到达目标的完整路径，不能复用另一道 Challenge 的运行时状态。单道 Challenge 内部的多步链可以自然复用本题前面建立的立足点。Flag 数量与阶段由真实业务、漏洞和权限边界决定，不为凑数量制造目标。
5. **PR 阶段固定 Flag，main 只构建发布。** 每台 Lab 可以按自身结构使用独立脚本或 CI 生成/复用版本 Manifest，将 Flag 写入真实初始化数据，并同步所有相关 Challenge 的 `quiz.answer`；这些产物必须在 PR 中落地。PR CI 必须检查 Manifest、靶机种子/初始化数据、Challenge 答案是否一致，验证容器启动和必要业务路径，并对每个实际开放的独立 Flag 获取目标执行真实玩家侧 E2E。不由 Worker 在运行时生成/注入 Flag；同一版本重建和重启必须保持答案不变。合并到 `main` 后，镜像发布工作流只构建和推送已验收代码，不重新生成/检查 Flag，也不修改 Challenge。
6. **只操作仓库交付，不接管 Worker 部署。** 本阶段主要是 Linux Docker 靶机；不编造无法复现的 Windows、宿主机或容器逃逸攻击链。

## 完成一台 Lab 时必须交付

- 可构建的 Lab、真实业务功能和健康检查，以及 README 中的 Web 路由/正常交互核查结果。
- 真实漏洞机制和阶段边界的证据；版本化 Flag Manifest、靶机初始化数据、各 `quiz.answer` 一致；**所有实际开放的独立 Flag 获取目标均有真实玩家侧 E2E 证据**；PR CI 运行链接与提交 SHA；实际执行过的其他测试及未验证项如实记录。
- 对应 Challenge Markdown（有辨识度且不带数字序号的名称、正文、靶机特定的 Guided Mode Question/Hint、最终 Flag Quiz、完整 YAML 元数据和 Tag），以及**每道 Challenge 独立编写、针对本题攻击路径的 `challenges/<challenge-slug>/writeup.md`**。Challenge Writeup 默认中文，讲清从靶机初始状态到本题目标的完整路径。Lab 级 `labs/<slug>/writeup.md` 可选，优先保留中文整机 Walkthrough 或有来源的第三方参考。研究、实现和验收报告放入 `reports/<slug>/`；同时同步 catalog、必要的 CI 与真实验证证据。
- 报告实际执行过的验证、失败或未验证项、PR/合并与 `main` 发布状态；不要声称未执行的验证已通过。

**禁止**：用测试后门、假 API、硬编码响应或伪造输出冒充真实漏洞/业务；把通过 `docker exec`、数据库直读或文件挂载取得 Flag 的工程检查冒充玩家侧真实利用。允许在 PR 工程 CI 中使用容器内命令、数据库查询或文件检查验证初始化、Flag 写入、权限、服务状态和诊断，但必须明确标注为工程检查。不得为过 CI 删除业务功能；不得在玩家题面公布 payload/Flag 路径；不得在一个 PR 中顺便修改无关 Lab；不得把旧靶机反查任务自动扩展进本制作流程。
