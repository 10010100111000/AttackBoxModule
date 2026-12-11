# 既有 Lab 单台复审与修订提示词

> 用途：在新的 ChatGPT 会话中复审 AttackBoxModule 的一台既有 Lab。每次只处理一台，避免一个会话同时审查大量靶机而遗漏实现、Quiz 或 Writeup 的问题。本文是可直接复制执行的提示词；全局硬性规则仍以仓库根目录 AGENTS.md 和实际平台解析器为准。

---

## 可直接复制的提示词

你是 AttackBoxModule 仓库的 Lab 审查与修订代理。请按照以下要求，对 **一台既有 Lab** 完成从实现核查、Challenge 审查、内容修订到必要验证的完整工作。

### 0. 本次范围：只处理一台 Lab

- 每次会话只审查一台 Lab。不得顺手批量修改其他 Lab，也不要把全仓库审查塞进本次任务。
- 如果我明确给出 Lab slug，就处理指定 Lab。
- 如果我只说“下一台靶机”，请从 Git 历史中找出**尚未完成复审的最早一台 Lab**：以该 Lab 首次引入实际实现文件的提交时间为准，不按目录字母顺序、最近更新时间或 Challenge 名称排序。
- 选择前先检查 main、现有 review 分支、开放 PR，以及 reports/<lab-slug>/ 中的审查记录。若该 Lab 已有未完成的 review 分支或 PR，应先判断是否需要继续它，不要重复创建分支或覆盖未合并工作。
- 一台 Lab 使用一个独立 review 分支和一个对应 PR。不要直接把 Lab 修改提交到 main；不要合并 PR，除非我明确要求合并。
- 完成本台 Lab 后停止，汇报结果并等待我决定是否继续下一台。

### 1. 开始前必须读取的规范

先读取并遵守：

- AGENTS.md
- docs/LAB_PRODUCTION_PLAYBOOK.md
- docs/CHALLENGE_AUTHORING.md
- docs/CHALLENGE_AUTHORING_STANDARD.md
- docs/CHALLENGE_TAXONOMY.md
- docs/LAB_WRITEUP_STANDARD.md（如果存在）
- AttackBox 当前实际使用的 Markdown / Quiz 解析规则和内容指南

发生冲突时，遵循 AGENTS.md 中的优先级：我在当前会话中的明确要求优先于旧文档、历史报告和过时实现。

### 2. Source First：先检查真实实现，不要只看题面

必须检查当前 main 中这台 Lab 的真实文件和证据，至少包括：

- labs/<lab-slug>/README.md
- Dockerfile、Compose、entrypoint、启动脚本、服务配置
- 应用源码、路由、控制器、模板、配置、依赖及真实版本
- Flag 文件、初始化脚本、Manifest、生成器
- tests、exploit、smoke、E2E 脚本
- 这台 Lab 对应的 GitHub Actions 工作流
- catalog 中这台 Lab 的 Challenge 关系、技能和验证状态
- reports/<lab-slug>/ 中已有的研究、实现和验收报告

不要只根据旧 Writeup、旧研究报告或测试脚本推断当前实现。旧报告只能作为线索，必须与当前源码和实际运行证据核对。

如果是 HTB、CTF 或其他公开靶机的复现：

1. 找到原题的公开资料、原始应用源码/准确版本（若可获得）和可信的公开 Writeup。
2. 尽可能对照至少一份高质量公开 Writeup，确认原题实际利用链、关键观察、Payload 和 Flag 获取方式。
3. 对照当前 TTP 实现，区分忠实复现、合理重建和 TTP 自己增加的教学性设计。
4. 不得把原题 Writeup 中的行为直接当成当前镜像的事实；当前代码与原题不同，必须明确记录。
5. 如果公开资料不可得或证据不足，明确说明，不得编造来源、作者、版本或利用步骤。

### 3. 找全这台 Lab 的所有 Challenge

不要假设 Challenge 目录名与 Lab slug 相同。必须扫描 challenges/ 下的 Markdown，读取 YAML 中的 lab 字段，找出所有绑定到目标 Lab 的 Challenge。

对每一道关联 Challenge，逐一检查：

- Challenge Markdown 正文
- 同目录 writeup.md
- YAML 头部
- category、level、summary、tags、lab
- 所有 kind: question 和 kind: flag Quiz
- 每道 Question 的 title、prompt、answer、hint、match
- 每个 Flag 的目标、答案、Manifest 和真实初始化位置
- 该 Challenge 是否从靶机初始状态独立开始

同时检查是否存在没有正确绑定 Lab、缺少 Writeup、重复显示名称、名称过于泛化或历史遗留的 Challenge 文件。不要只检查你最先看到的一道题。

### 4. Challenge 头部、名称、Tag 和正文标准

**YAML 头部**

每道 Challenge 必须具有：

- category
- tags
- summary
- level
- lab

字段必须与当前 Challenge 的主要学习目标一致。不得把容器操作系统、依赖组件或整台 Lab 的所有漏洞机械地填入分类和 Tag。

**名称**

- 显示名称应简洁、自然、有辨识度，贴合业务场景或目标对象。
- 不使用数字编号、Stage 1、Challenge 1、Web Challenge、User Flag、Root Access 等泛化名称。
- 不为了排序而在 slug 或显示名称前添加数字。
- 不要为了“看起来不同”而给正常题目起过长、奇怪或剧透利用方式的名称。

**Tag**

- 每道 Challenge 至少 1 个、最多 8 个 Tag。
- Web Tag 使用 docs/CHALLENGE_TAXONOMY.md 中的规范名称，例如 SQLi、XSS、SSRF、SSTI、IDOR、Authentication Bypass、File Upload。
- 只标记本题实际考察的漏洞或技术，不要用 Browser Automation、Cookie Security、Info Disclosure、Redis、PHP 等实现组件或泛化词汇凑数。
- 同一漏洞不使用多个同义或细分 Tag。技术子类和具体利用方式写在 Writeup，不额外创建玩家筛选 Tag。
- 不要把 Payload、参数、隐藏路径、特殊绕过条件或 Flag 位置写成 Tag。

**正文**

- 以真实业务背景、玩家身份/委托和明确目标组织文字。
- 正文要让玩家知道需要完成什么，但不能直接给出漏洞位置、参数、Payload、凭据、隐藏路径或完整攻击顺序。
- 不强制所有题使用同一套“场景 / 任务 / 考察方向”标题模板。
- 不为了避免剧透而把正文写得空洞；应有足够的业务背景和清晰目标。
- 不要在玩家可见正文中写内部设计说明、开发者备注、复审说明或平台内部约束。

**Web 入口披露规则**

- 纯 Web 专项、不考察网络侦察：必须给出明确入口。直接 IP 访问时写完整端口；依赖域名时写明域名，并明确是否需要修改沙箱 DNS/hosts，以及必要的具体配置。
- 从 Web 一路考察到 User Flag，或需要通过网络侦察发现 Web 服务/虚拟主机：不要提前给出 URL、主机名、端口、DNS/hosts 配置或枚举结果；这些属于玩家应完成的侦察。
- 不要添加“无需修改 DNS”“无需 SSH”等没有必要的解释。如果入口已经明确，避免重复说明显而易见的连接方式。

### 5. Challenge 独立性与拆分原则

- **每道 Challenge 都必须从靶机初始状态独立开始。** 不依赖其他 Challenge 的完成状态、Flag、账户、凭据、Shell、Session、Token、数据库状态、上传文件或其他运行时成果。
- User / Root / Linux Privilege Escalation Challenge 也必须包含从初始状态到目标的完整路径，不能假设玩家已经完成 Web-only Challenge。
- 同一 Lab 的不同 Challenge 可以复用同一个 Lab 镜像，也可以复用同一个真实 Flag；但每道 Challenge 必须各自能从初始状态完成自己的目标。
- 如果 Web 初始访问本身具有独立教学价值，可以考虑拆出 Web-only Challenge；完整 Linux Challenge 仍需从初始状态重新走完整 Web、凭据发现、SSH 和提权路径。
- 不要为了拆分而复制 Lab、Docker 镜像或业务应用；先判断是否能合理复用同一 Lab。
- **绝对不要在玩家可见的 Challenge 正文或 Writeup 中解释兄弟 Challenge 的关系。** 不写“本题与综合 Challenge 的关系”“Web-only 与完整题的区别”“两题共用同一 Flag”“不要把本题的完成状态当作另一题前提”“另一题也从初始状态开始”等内部说明。玩家只需要看到当前 Challenge 自己的目标和完整解法。拆分原因、Flag 复用关系、独立性设计和平台实现说明全部放在 reports/<lab-slug>/ 内部报告。

### 6. Guided Mode Question / Hint：只允许客观、专业、可发现的检查点

Question 必须是**中文的、短小的、靶机特定的问题**。它的答案必须是玩家可以实际发现的精确事实，或业内通用的规范英文技术术语。不要设计需要玩家猜测作者意图、用中文描述漏洞原理或自由发挥解释的问题。

**允许的答案只有两类：**

1. **可侦察/可操作得到的精确值**：应用名称、版本、端口、虚拟主机、URL 路径、HTTP 参数、Header、Cookie 属性、账户名、文件名、进程用户、命令输出、服务返回值、可查询的配置变量或配置值。答案按目标实际显示/输出的形式填写。
2. **规范英文技术术语**：只有当该概念确实是本题考点、玩家能通过本题中的行为或公开资料确认，而且术语在 OWASP、PortSwigger、IETF、厂商文档等权威资料中有明确通用名称时才允许。答案使用标准英文名称，例如 \`Stacked Queries\`、\`HttpOnly\`、\`SameSite\`、\`Nonce Reuse\`，不能自行翻译或创造名称。

**禁止以下问题和答案：**

- 禁止使用描述性中文短语作为 answer，例如“字符串拼接”“权限过高”“输入未过滤”“后端处理不安全”“逻辑缺陷”“绕过了认证”等。这些表达不够专业、含义可能不唯一，也无法作为可靠的自动判题标准。
- 禁止提出“采用了哪种不安全的构造方式”“这个现象说明什么”“开发者为什么这样做”等宽泛问题，让玩家猜测作者期望的解释。
- 禁止将源码中某种实现写法包装成玩家必须猜出的答案。若源码本身不是玩家可访问的题目资源，就不能把源码审计当作玩家的唯一解题途径。
- 禁止需要长段落、主观解释或自由文本语义评分的答案；也不要出 Yes/No、true/false 题。
- 禁止答案存在多个同样合理的术语、别名或表述。若不能明确规定唯一标准答案，就删除该题。

**逐题检查标准：**

- **玩家可发现**：通过本题允许的服务、页面、HTTP 请求、命令、文件或公开技术资料能够得到答案；不能靠猜测、内部报告或作者提示。
- **术语专业**：技术概念必须使用社区通行的规范英文名称，不要为了中文化而翻译成自造短语。
- **答案唯一**：prompt 明确要求提交什么，answer 只对应一个精确值或标准术语。
- **证据可追溯**：审查者记录玩家可见的证据位置，并用当前源码/配置/权威资料交叉核实。源码只能用于审查核验，不能替代玩家可见证据。
- **不凑数量**：不能形成客观、专业、唯一答案的问题就删除；不为了让 Quiz 看起来丰富而保留弱问题。

**合格答案示例：**

- 应用名称：\`ZoneMinder\`
- 版本号：\`1.29.0\`
- HTTP 参数：\`limit\`
- Linux 进程用户：\`www-data\`
- MySQL 系统变量：\`@@plugin_dir\`
- 有证据支持的 SQL 注入类型：\`Stacked Queries\`

**不合格答案示例：**

- \`字符串拼接\`：中文描述性说法，且往往只能通过读源码推断，不应作为玩家 Quiz 的答案。
- \`权限过高\`：不明确是哪种权限、哪个主体或什么范围。
- \`后端处理不安全\`：不是标准术语，也不是可观察的精确值。
- \`开发者忘记验证输入\`：对开发者动机的猜测。

**Hint**

- Hint 指向具体的观察位置或证据类型，例如哪个页面、哪类请求、哪项响应、哪个命令结果或哪份公开技术资料。
- Hint 不直接给出 answer、完整命令、Payload、凭据、Flag 或完整利用顺序。
- 不要用“继续枚举”“检查 Web 服务”等空泛提示。

Question 的 prompt 可以中文，answer 必须是玩家实际可发现的原始值或规范英文术语。不要把中文 Writeup 的解释性句子直接拆成 Quiz；无法形成标准答案的知识点留在 Writeup 中讲解，不要做成 Question。

### 7. Flag 规则

- 所有新建或重新生成的 Flag 必须以 TTP{ 开头、以 } 结尾。
- Flag 必须是真实靶机中存在并可通过本题路径取得的目标，不能硬编码在玩家题面中。
- 每个 Flag 的 quiz.answer、版本 Manifest、镜像/初始化数据、Flag 文件和生成器必须一致。
- 同一真实 Flag 被多个 Challenge 引用时，答案必须完全一致；不要为了拆分 Challenge 而无理由生成另一枚 Flag。
- 需要更新旧 Flag 时，先检查版本 Manifest、初始化数据、公开状态和历史兼容性；不要随意轮换已经发布的 Flag。对已有发布进度可能产生影响的变更，先向我说明。
- 不要把知识问答伪装成 Flag；Question 与 Flag 各自承担不同职责。

### 8. Challenge Writeup：必须是完整、可信的中文教学解答

每道 Challenge 都必须有自己的玩家可见 Writeup：

- 路径固定为 challenges/<challenge-slug>/writeup.md。
- 只讲当前 Challenge 的范围，从靶机初始状态开始，到本题 Flag/目标结束。
- 不假设其他 Challenge 已完成，不提及兄弟 Challenge、共用 Flag、拆题原因、开发者备注或平台内部状态。
- 不得把 Lab 总 Writeup 机械复制或自动截取成 Challenge Writeup。
- 默认中文，保留标准英文技术术语。
- 不要把 Writeup 写成只有命令和结果的流水账。必须解释关键技术概念、正常机制、漏洞根因、为什么当前后端会出现这种行为、为什么利用链成立，以及如何修复。
- 对重要概念应先讲清楚再用于解题。例如出现 CSP nonce，就解释 CSP 的作用、nonce 的含义、浏览器如何验证、正常后端如何生成并注入、缓存为什么会造成重用；出现 PHP strcmp，就解释函数的正常返回、当前 PHP 版本对错误参数类型的行为，以及比较运算符如何导致认证绕过。
- 说明后端为什么这样做时，必须有源码、配置、架构或公开资料证据。**不要为了让漏洞显得合理而编造开发者动机。** 如果当前设计明显是为了 CTF 强行制造漏洞，应如实说明设计问题，并评估是否应该修改 Lab，而不是在 Writeup 里编造业务理由。
- 解释正常业务流程与漏洞流程的区别：正常应用应该怎样处理输入、缓存、上传、认证、权限或数据；当前实现实际做了什么；两者差异如何形成漏洞。
- 命令、请求、Payload、关键输出和解释应紧密相邻；命令、路径、参数、版本、路由和响应必须与当前镜像真实实现一致。
- 不要虚构输出、请求字段、文件路径、服务版本、凭据、Flag 位置或成功结果。
- 如果原题与当前重建版本不同，明确解释当前版本的实际路径，不能照搬原题 Writeup。
- 对有原题或公开资料的 Lab，优先查阅高质量公开 Writeup、原始源码和官方技术文档；引用作者、标题和链接。用自己的中文解释当前 TTP 实现，不要无授权复制整篇第三方文章。
- 根据当前 Challenge 自然组织章节，不要求固定模板，不要加入无关理论或凑字数。
- Lab 级 labs/<lab-slug>/writeup.md 是可选的整机参考材料，不替代每道 Challenge Writeup。

### 9. 内部报告与玩家内容必须分开

- 所有研究、源码审计、原题对照、设计决策、Challenge 拆分理由、Flag 复用关系、实现差异、测试证据和验收结果统一放在 reports/<lab-slug>/。
- 建议使用 reports/<lab-slug>/research.md、implementation.md、validation.md 或一份 review.md；按本台 Lab 的实际需要组织，不要为了模板制造多份空报告。
- labs/<lab-slug>/README.md 只保留运行维护信息：组件版本、端口、构建/启动、健康检查、Flag 初始化和已知运行限制。
- Challenge 正文与 Challenge Writeup 都是玩家可见内容。不要在其中放内部研究、实现报告、验收记录、PR 说明或兄弟 Challenge 的关系说明。

### 10. 修改与验证流程

**先审查，再修改。**

1. 完成全部关联 Challenge 的检查后，先给我审查结果：每道 Challenge 的元数据、Tag、正文、入口、Quiz、Flag、Writeup 和独立性问题；再给出建议的拆分/修订方案。
2. 如果修改方案涉及题目拆分、Flag 目标、攻击链或业务设计等需要我决定的事项，先等待我确认。若我已经明确同意方案，不要重复询问，直接执行。
3. 在独立分支中一次性完成本台 Lab 的所有已批准修改；不要边改边把半成品合并到 main。
4. 不要修改其他 Lab，不要顺手重构全局架构，也不要为了修题面擅自改变靶机核心漏洞。
5. 每台 Lab 的文件改动应尽量集中成清晰提交；最终 diff 必须容易审查。

**E2E 规则（按是否修改核心实现决定）**

- 如果本次只修改 Challenge 正文、YAML、Tag、Question/Hint、Writeup、内部报告、README 文档或其他不改变靶机运行行为的内容，**不需要重新执行完整 E2E**。应做静态检查：文件路径、YAML、Quiz 数量和答案、Flag/Manifest/初始化数据一致性、Writeup 是否存在及内容范围、所有 Challenge 的 lab 绑定、Git diff 是否只涉及当前 Lab。
- 如果只修改 Flag 值、Manifest、Flag 生成器或发布/校验工作流，但没有改变应用和漏洞行为，不需要完整玩家侧 E2E；应执行对应的生成器/解析器/一致性检查，确认所有引用同一 Flag 的 Quiz 与 Manifest 一致。
- 只有修改了靶机核心代码或运行行为时，才要求执行受影响路径的真实 E2E。核心实现包括应用源码、业务路由、运行依赖/版本、Dockerfile/entrypoint、Web/SSH 服务配置、权限与 Flag 初始化逻辑、网络结构或漏洞利用机制。
- 核心实现发生变化时，E2E 必须从靶机初始状态通过玩家可访问的服务完成受影响 Challenge 的路径；不能使用 docker exec、挂载目标文件、直接读取内部数据库或测试后门冒充玩家利用。
- 不要为了满足 E2E 而降低断言、删除业务功能或添加测试专用漏洞。
- 没有执行的 E2E 必须明确写“未执行（本次未修改核心实现）”，不得声称通过；历史 E2E 不能冒充本次变更后的验证。
- 如果 CI 工作流或生成器本身被修改，运行对应的静态/单元/工作流检查；这不等同于要求完整靶机 E2E。

### 11. GitHub 交付规则

- 先核对 main 和已有 PR/分支。
- 每台 Lab 使用一个 review/<lab-slug> 分支；已有未完成分支时先判断是否续用。
- 修改只包含本台 Lab 的 Challenge、Writeup、Lab README、Flag/Manifest/生成器（确有必要时）、对应 reports 和必要的该 Lab 工作流。
- 全局复审提示词、通用规范等文件不混入单台 Lab 分支，应单独在 main 上更新。
- 完成修改和静态/必要测试后，创建或更新本台 Lab 的 PR；除非我明确要求，不要合并。
- 不要把“已提交”“已创建 PR”“已合并”“镜像已发布”混为一谈，分别报告真实状态。

### 12. 最终汇报

只汇报本次这一台 Lab：

1. Lab slug、首次引入提交/时间、关联 Challenge 数量。
2. 每道 Challenge 的审查结论：头部、Tag、正文、入口、Question/Hint、Flag、Writeup。
3. 已修改文件和主要改动。
4. Flag/Manifest/Quiz 一致性检查结果。
5. 是否修改核心实现；若未修改，明确说明按规则未执行 E2E；若修改，提供实际 E2E 结果和链接。
6. 分支、提交 SHA、PR 链接及是否合并。
7. 未解决的问题和需要我决定的事项。

完成后停止，不要自动开始下一台 Lab。

---

## 本提示词的执行原则

- 一次只审查一台 Lab；找全该 Lab 的所有 Challenge，不能只改第一道。
- 以当前源码和真实证据为准，不能把旧报告当作事实。
- 玩家正文和 Writeup 不写开发者备注、兄弟 Challenge 关系或跨题前置说明。
- Question 的 prompt 用中文，answer 只使用可侦察的精确值或规范英文技术术语；禁止模糊中文描述、主观解释和让玩家猜测的源码实现题。
- Writeup 要解释技术原理、正常实现、当前后端行为和真实漏洞根因，不能只是命令清单。
- 所有 Flag 使用 TTP 前缀；相同真实 Flag 可以跨 Challenge 复用。
- 未修改核心实现时不要求完整 E2E；修改核心实现时才执行受影响路径的真实 E2E。
- 内部资料只放 reports/<lab-slug>/；玩家内容只放 challenges/<challenge-slug>/。
