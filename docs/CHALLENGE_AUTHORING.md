# Challenge Authoring — 新 Lab 的玩家题面规范

> **适用范围**：在一台**新制作或仍在制作**的 Lab 已完成普通业务功能核查、考核目标与 Flag 对应关系明确后，编写/定稿随该 Lab 交付的 Challenge。**不是既有 Challenge 批量复审任务**。新靶机制作顺序见 [Lab Production Playbook](LAB_PRODUCTION_PLAYBOOK.md)。

## 1. 先看 Lab，再写 Challenge

- 阅读已实现的业务功能、真实漏洞机制、可访问入口、实际 Flag 数据与有关证据；不要只读原版 Writeup 然后发明当前镜像没有的服务。
- 一个 Lab 可以有任意数量的 Challenge、Flag 阶段和 Quiz，不设固定数量或 Web→User→Root 顺序。先列出各 Challenge 的**考察边界、目标、对应 Quiz/Flag**，分别写题面。Web 专项可以不包括同一 Lab 的 SSH/Root 阶段，也可以包含多个独立 Web/业务 Flag。
- **每道 Challenge 从靶机初始状态独立开始**：不得依赖其他 Challenge 的完成记录、Flag、账户、凭据、Shell、Session、Token、数据库状态或其他运行时成果。User/Root 专项题也必须从初始状态提供完整可行路径；单道 Challenge 内部可以有多步攻击链，并在本题内自然复用已经建立的立足点。
- **Flag 标记真实、可独立验证的业务或权限边界**。若某个知识节点没有自然、可信的独立取旗位置，不要为了凑阶段植入假 Flag，改用 `kind: question` 的 Guided Mode 问题检查理解。Flag 和 Question 都应服务于学习过程，而不是单纯增加数量。
- **Challenge 的目录与名称独立于 Lab**：新题采用 `challenges/<challenge-slug>/<有辨识度的自定义显示名称>.md` 平铺路径。Challenge slug 是唯一目录标识，显示名称来自文件名；不得使用 `01-`、`02-`、`Challenge 1`、`Stage 2` 等数字序号，也避免 `Web Challenge`、`User Flag`、`Root Access` 等无法区分内容的泛化名称。实际靶机关联以 YAML `lab` 为准。
- Challenge 对玩家提供的是**业务场景和任务目标**。完整利用过程不写入 Challenge，也不以附件或链接形式混入玩家题面；需要保存的内部研究、实现和验证过程放在 `reports/<lab-slug>/`。每台 Lab 的 `labs/<lab-slug>/writeup.md` 只放第三方公开 Writeup 参考链接。不要通过措辞或 Tag 暴露隐藏页面、精确参数、漏洞 payload 或真实 Flag 文件。
- 可以有奇怪、鼓励、挑战、轻微嘲讽等不同文风，但应符合该业务背景；**不要所有题都照搬“这是一个网站，请你寻找漏洞”的模板**。

## 2. 各字段只负责一件事

| 字段 | 写什么 | 避免什么 |
|---|---|---|
| `summary` | 区分于其他题目的简短背景、悬念或故事 | 泛泛“寻找漏洞获得 Flag”，重复 Quiz 标题 |
| 正文 | 根据业务自然组织背景、玩家身份或任务委托、明确目标，以及必要的公开访问入口/端口与 hosts 设置；不强制章节模板 | 固定套用“场景／任务／考察方向／提示”标题、重复 Tag 中的技术分类、编造功能或提前暴露隐藏枚举成果 |
| `quiz.title` | Question：描述当前靶机具体考察任务；Flag：明确目标身份/业务区域 | 数字序号、泛化标题、隐藏路径或利用方法 |
| `quiz.prompt` | Question：提出具体、可验证的靶机问题；Flag：要求提交对应完整 Flag | 泛泛理论题、空洞“应该怎么做”、提前给出操作顺序 |
| `quiz.hint` | 针对当前问题的靶机特定方向提示 | 直接答案、完整命令链、Payload、凭据、隐藏路径或完整利用顺序 |
| `quiz.answer` | Question：真实验证的标准答案；Flag：CI 当前发布版本生成并同步的精确 Flag | 猜测答案、占位符、运行时变化值 |
| `kind` / `match` | 用平台实际支持的合法值，和题目类型/匹配规则一致 | 编造解析器不认识的字段 |
| `category` | 以这份 Challenge 的主要训练方向选一个分类 | 直接用容器 OS 或整台 Lab 的所有漏洞决定分类 |
| `tags` | **新 Challenge 必填 1–8 个**，每个 1–32 字符；Web 漏洞用受控的唯一名称（如 SQLi/XSS/SSRF），前 4 个按核心漏洞优先 | 自造宽泛名称、细分同一漏洞的多个别名、按运行依赖贴标签、剧透特定绕过条件 |
| `lab` | 实际绑定的 Lab slug；同一 Lab 的多道 Challenge 可填写相同值 | 依据 Challenge 目录名或显示名称猜测 Lab，误以为一台 Lab 只能绑定一道 Challenge |

**正文写作不强制任何章节模板。** 不必固定使用「场景」「任务」「考察方向」「提示」等标题，也不要求每篇 Challenge 都写「考察方向」段落。可以用自然段、业务通知、委托说明、故障通报、人物对话或其他符合真实业务的形式表达；篇幅和结构随题目变化，不把所有题写成同一套模板。`category` 与 `tags` 已承担学习方向和漏洞类型的分类筛选职责，正文不需要为了凑结构重复介绍技术知识点。**无论采用哪种文风，都必须让玩家知道要完成什么目标、如何进入公开业务（必要时说明端口/hosts），并且不能编造实际不存在的功能或泄露漏洞入口、操作顺序和隐藏枚举结果。** 非 Web 靶机按实际服务说明访问方式，不强行添加 Web URL。

### Tag 选择流程（新 Challenge 必须执行）

**Web 漏洞 Tag 必须采用 [Challenge 分类与标签规范](CHALLENGE_TAXONOMY.md#tag-规范以筛选质量为准) 定义的唯一名称**，依据 PortSwigger Web Security Academy 和 OWASP WSTG 的通行漏洞术语。不能把 `SQLi` 改写成 `SQL Injection` / `Blind SQLi`，不能把 `XSS` 改写成 `Stored XSS` / `DOM XSS`。技术子类、Payload、表现形式和运行依赖留在内部报告与 catalog，不拆成新筛选项。

1. **先从 Quiz 和真实利用阶段确定主要漏洞**，再按规范词表查找唯一标签。典型名称：`SQLi`、`XSS`、`SSRF`、`SSTI`、`XXE`、`IDOR`、`CSRF`、`Path Traversal`、`Command Injection`。
2. **同一漏洞只贴一个 Tag**；多个独立漏洞都真正参与考核时，才贴多个。不要添加笼统的 `Browser Security`、`Cookie Security`、`Info Disclosure` 或 `RCE` 来凑数。 `CSP` 等机制型 Tag 只有它确实被单独考察时才可作辅 Tag。
3. **每份新 Challenge 至少 1 个、最多 8 个**；前 4 个按用户筛选价值排序，不强行凑满。综合/渐进题可以覆盖自身确实考察的前序阶段漏洞，但不因 Flag 在多个 Quiz 中重复出现而制造新名称。
4. **新类别必须有行业名称依据**，先扩充规范表的唯一名称与别名，再用于 Challenge；不由 AI 在 YAML 中自由起词。玩家只按某个 Tag 筛题，应当能练习到它所代表的漏洞类型。
5. **不剧透精确解法**：漏洞类别名用于教学筛选，可以公开；具体漏洞参数、Payload、隐藏路径、特殊绕过条件和 Flag 存放地点不得写成 Tag。

`tags` 在平台解析器层面允许省略，但本仓库的**新 Challenge 制作规范要求非空**；后台覆盖标签时需单独核对实际线上筛选结果。

## 3. Guided Mode：靶机特定的 Question 与 Hint

`kind: question` 用于类似 **HTB Labs Guided Mode** 的逐步任务问题，不是泛泛的知识问答，也不是 Writeup 的章节标题。每道 Question 必须锚定当前 Lab 中一个真实、可观察、可操作或可验证的细节，并配有标准答案。允许覆盖三类考察，且三类可以混合：

1. **操作/事实结果**：侦察或操作后得到的具体事实，例如开放端口数量、虚拟主机名、应用版本、账户名称、文件属性或服务返回值。
2. **分析/推理结果**：根据当前靶机的响应、数据或行为作出的判断，例如某个响应差异说明什么、某项输入如何影响缓存行为、某种访问控制是否有效。
3. **漏洞/技术理解**：针对当前靶机的漏洞成因、利用前提、信任边界或权限机制提出具体问题，而不是脱离靶机的理论考试。

### 问题设计要求

- 问题应当像一个具体任务：要求用户查明某个事实、解释某个已观察现象，或判断当前漏洞成立的具体条件。
- 问题必须由当前靶机的真实实现支撑，且有明确、可验证的标准答案；答案必须经过实际操作、源码/配置核对或 E2E 证据确认。
- 按真实攻击路径和学习节奏组织问题；问题之间应推动用户理解当前目标，不重复考察同一事实，不为数量凑题。
- 不要求每台 Lab 或每道 Challenge 使用固定数量、固定阶段或固定题型。没有必要的检查点就不添加 Question。
- Question 不得泄露本题之外的 Challenge 前置状态，也不能假设用户完成过另一道题。
- Question 可以要求用户提交端口数、主机名、版本、用户名、文件属性、配置值、漏洞条件或分析结论；具体答案形式依实际问题决定。

### Hint 设计要求

- Hint 必须对应当前 Question，提供能推动当前调查的具体方向，例如应关注哪类响应差异、业务记录、账户关系、配置资料或权限信息。
- Hint 不应只是重复问题，也不能是“继续枚举”“检查 Web 服务”等没有信息量的泛泛提示。
- Hint 不直接给出标准答案、完整命令序列、Payload、凭据、Flag、隐藏文件路径或完整攻击链。
- 不要一律省略 Hint；只有确实没有额外提示价值时才不设置。

### Question 与 Flag 的边界

- `kind: question` 是 Guided Mode 过程检查点，答案来自当前靶机的具体细节。
- `kind: flag` 是真实靶机最终目标或独立业务/权限目标，必须提交实际 Flag。
- Question 不得伪装成 Flag；Flag 也不得用普通知识问答替代。
- Question/Hint 只提供 Guided Mode 的过程检查与方向提示，不承载完整利用过程。Challenge 目录中不得包含 Writeup；完整研究和实现记录放在 `reports/<lab-slug>/`，外部第三方 Writeup 链接放在 `labs/<lab-slug>/writeup.md`。

### 问题质量示例（仅示意，不代表具体靶机答案）

- 目标主机开放了多少个 TCP 端口？
- 目标 Web 应用实际使用的虚拟主机名称是什么？
- 当前运行的应用版本是什么？
- 在发现的配置资料中，哪个账户存在可复用的凭据？
- 哪个本地程序具有特殊的 Linux capability？
- 某个请求与正常请求的响应差异说明了什么？结合当前应用逻辑解释原因。
- 当前漏洞成立需要满足哪些具体条件？这些条件在靶机的哪个实际行为中得到验证？

不要把以上示例机械套用到每台 Lab。问题和答案必须由当前靶机事实决定。

## 4. 示例（语法示意，不是可直接发布的实际答案）

示例文件可命名为 `challenges/review-night-shift/夜间审阅.md`；目录 slug 是 `review-night-shift`，前端显示「夜间审阅」，YAML 中的 `lab: example-lab` 则关联另一个名称的靶机。同一 `example-lab` 可以同时被其他名称的 Challenge 绑定。

```markdown
---
category: Web Security
tags:
  - XSS
  - CSP
summary: 一套自称严格的审阅流程，真的能分清访客与管理员吗？
level: hard
lab: example-lab
---

CSP Analyser 为开发人员提供安全策略检查和内容审阅服务。
普通访客可以测试页面配置并提交审阅内容，但无法直接进入后台。请确认审阅后台所保存的目标记录。

**访问入口：** http://<靶机IP>:8000/

~~~quiz
title: 获取审阅后台的 Flag
kind: flag
prompt: |
  提交审阅后台持有的完整 Flag。
answer: "TTP{此处必须替换为CI生成并绑定的真实值}"
match: trim
~~~
```

此例不代表必须为所有题添加相同内容或测试域名。**不得把示例答案作为真实 Challenge 交付**。格式与字段以平台解析器为准；特别注意 YAML、顶层 Quiz 围栏、多阶段顺序和文件 slug。

## 4. 玩家内容与内部资料的边界

- Challenge 目录只包含一份玩家可见的 Challenge 正文，以及该正文实际引用的玩家可见资源。
- **禁止创建、复制或保留 `challenges/<challenge-slug>/writeup.md`**。平台会把 Challenge 目录中的 Markdown 内容作为学习内容导入；不能把完整利用说明、研究报告或实现报告放在这里。
- 不在 Challenge 正文、Question、Hint、Quiz 或 Tag 中粘贴靶机研究报告、源码审计、实现记录、测试报告、CI 诊断或完整攻击链。
- Lab 专属研究报告、实现报告和验收记录统一放在 `reports/<lab-slug>/`。
- `labs/<lab-slug>/README.md` 只记录运行和维护所需的简明事实；`labs/<lab-slug>/writeup.md` 只记录第三方已经发布的公开 Writeup 链接，不撰写本仓库自己的完整题解。
- 第三方参考 Writeup 必须记录作者/站点、标题和可访问 URL。优先使用原题作者或可信社区作者的 walkthrough；不要把官方机器介绍页、源码仓库或本仓库内部报告当成 Writeup。
- 旧 Lab 中的内部完整 walkthrough 在逐台复审时迁入 `reports/<lab-slug>/`；不要批量改动其他 Lab，也不要将迁移后的文件继续放在 Challenge 目录。

## 5. 提交前检查（全部回答）

1. 新 Challenge 是否使用 `challenges/<独立 slug>/<自由命名的标题>.md` 的平铺目录，且 YAML `lab` 实际绑定正确？没有因一台 Lab 多题而加上额外目录层级？
2. 这份题面描述的应用和公开入口真的在当前 Lab 中存在吗？必要的 hosts 修改说明是否够用？
3. `summary` 与正文是否有区分度？正文是否根据真实业务自然组织，而非机械重复「场景／任务／考察方向」等固定章节或照抄其他 Challenge？
4. `quiz.title` 是否明确目标区域或身份、`prompt` 是否清楚要求提交完整 Flag？如果使用 `hint`，它是否只提供轻量方向，而没有给出精确入口、参数、Payload、命令、凭据、路径或完整利用顺序？
5. 是否透露了隐藏后台、漏洞位置、payload、精确 Flag 路径或不必要的利用技术？
6. **Tags 是否使用规范表的唯一漏洞名称（SQLi/XSS/SSRF 等）、合法（1–8 个）且与本题实际漏洞对应？** 是否删除了同一漏洞的细分别名、自造宽泛名称、纯技术栈标签和直接剧透？
7. 当前 `quiz.answer`、阶段顺序和 `lab` 绑定是否与版本化 Manifest/镜像一致？第三方 Writeup 参考链接是否真实、可访问且与当前 Lab 对应？
8. 这份 Challenge 是否建立在已实现并检查过普通业务的 Lab 上，而不是靠文案弥补 Web 空页面、死链接和未实现功能？
9. **本题是否从靶机初始状态独立执行完整路径，并在真实利用 E2E 中取得对应 Flag？** 是否与 CI Manifest、`quiz.answer` 匹配？不得复用其他 Challenge 的运行时成果。
10. **资料边界是否合规？** 内部研究、实现和验收记录是否只放在 `reports/<lab-slug>/`？`labs/<lab-slug>/writeup.md` 是否只含第三方公开参考链接？Challenge 目录是否完全没有 `writeup.md` 或内部报告？
