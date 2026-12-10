# TryToPwn Challenge 编写与题解规范

本规范记录平台导入路径与 Quiz 格式合约；**未来新 Lab 的写作、Writeup 深度和统一 Tag 选择以 [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) 与 [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) 为准**。平台解析语法始终以 attackbox/main 的实际解析器和 docs/content-authoring.md 为准。若字段规则变化，应同步更新相关文档与测试。

## 路径与文件职责

- labs/<lab-slug>/README.md：靶机服务、组件版本、普通业务、Flag 放置、测试证据及限制，不作为学员挑战正文。
- `labs/<lab-slug>/writeup.md`：**新 Lab 的唯一完整技术题解母稿**，按 Flag 阶段写发现、利用与取旗验证，随后解释原理和修复；平台不会自动同步它，具体格式见 [Lab Writeup 规范](LAB_WRITEUP_STANDARD.md)。
- `challenges/<challenge-slug>/<自定义挑战名称>.md`：Challenge 目录**直接位于 `challenges/` 下**，目录名是全仓唯一的 Challenge slug；Markdown 文件名（去掉 `.md`）是前端显示名称，**可根据每道题自由命名，不要求等于靶机 slug、漏洞类别或 Challenge slug**。每个 Challenge 目录只放一篇正文。
- `labs/<lab-slug>/writeup-challenges.json`：声明每个 Challenge slug 选取哪些 Lab 母稿阶段。
- `challenges/<challenge-slug>/writeup.md`：由 `scripts/sync_challenge_writeups.py` 从唯一 Lab 母稿**直接截取**的官方题解，平台会在同步该 Challenge 时读取。新 Lab 不分别撰写多份彼此独立的 Writeup。
- **平铺目录结构**：有效例子为 `challenges/code-editor/一行不差.md`；无效例子为 `challenges/web/code/editor.md`、`challenges/<分类>/<lab-slug>/<标题>.md`。分类仅由 YAML `category` 表达，Lab 通过 YAML `lab` 绑定；新题不增加分类或 Lab 中间目录，也不因这次规范修订自动迁移历史文件。
- **一台 Lab 可以关联多道 Challenge**：各自使用唯一 Challenge slug、自由选择显示名称、考察范围与 Quiz；多道题的 YAML 可以都写 `lab: code`，并按学习目标复用 Flag、前置阶段与同一靶机镜像。
- 分类属于 YAML 的 category，不属于目录层级。正式发布前确认内容仓库扫描配置指向 AttackBoxModule 正确分支和 challenges 根目录。

## YAML 头部

必须使用独立的前后 --- 包围配置字段。本仓库新挑战至少填写：

- category：六个可扩展主分类之一，如 Web Security、Linux Privilege Escalation；不要通过文件夹名推断。
- level：easy、medium 或 hard。
- lab：已规划的单台靶机 slug；提交前核对 Lab 绑定。
- summary：卡片简介，可以是世界观、广告、角色台词、调侃、悬念；应真实对应题目场景，不泄露技术路径。平台限制最多 500 字。
- tags：平台解析器层面可选，但本题库**新 Challenge 必须填写 1–8 个**、每个 1–32 字符，必须采用 [统一漏洞 Tag 名称](CHALLENGE_TAXONOMY.md#tag-规范以筛选质量为准)（例如 SQLi、XSS），按真实考点标注；不为凑数罗列无关技术、子类型别名或透露解法。

YAML 配置头不接受随意添加的字段。**Challenge 显示名称来自文件名**，不要添加 YAML 顶层 `title`；`quiz.title` 仅表示取旗阶段的身份和标题，**不是 Challenge 的显示名称**。

## 场景写作：可以放肆，提示方向但不泄露解法

鼓励每道题选择不同的叙事口吻，例如招聘考试、机房值班记录、故障通报、荒诞广告、内部审计、冷幽默、鼓励或适度挖苦；不要每篇都用“你是一名安全研究人员，请分析目标系统”的固定模板。

**Challenge 正文不强制「场景」「任务」「考察方向」「提示」等标题或固定章节结构。** 可以使用自然段、通知、委托或故事等符合实际业务的方式写作；`category` 和 `tags` 已负责技术分类，正文不必重复列出考察知识点。只需清楚说明业务背景、玩家应达成的目标及必要的公开访问条件（如端口、hosts），不得编造未实现的功能或透露隐藏入口与利用步骤。以 [新 Lab 的 Challenge 编写规范](CHALLENGE_AUTHORING.md) 为准。

正文和 summary 可以介绍与原版相符的普通业务功能、受测范围、背景和需要取得 Flag 的业务角色或权限身份。不要直接公开内部文件的绝对路径；若某道题确实要求玩家操作指定公开文件，可以例外明确文件名。禁止写出利用方法、操作顺序、内部组件的隐藏位置、可直接使用的账户/口令或“请检查某某配置”的引导。不能为丰富故事编造实际没有实现的 Web 功能。

## Quiz 固定约定

每道需要交 Flag 的题目，在正文顶层写独立的 ~~~quiz 围栏，内容使用 YAML 字段：

~~~~text
~~~quiz
title: 获取在线编辑器服务账户的 Flag
kind: flag
prompt: |
  提交在线编辑器运行账户持有的完整 Flag。
answer: "TTP{exampleonly}"
match: trim
~~~
~~~~

- title：**指出 Flag 的归属和目标区域**，例如“获取审阅后台的 Flag”“获取在线编辑器服务账户的 Flag”“获取系统管理员的 Flag”；既不能笼统写“User Flag”，也不应把隐藏目录、绝对文件路径和利用方式告诉玩家。只有公开业务本身要求指定路径时，才按题目需要注明。
- prompt：清楚告知提交完整 Flag，并在必要时补充一小句业务背景；与 title 指向同一目标，不提供漏洞位置、命令、步骤或暗示。
- kind：flag。
- answer：镜像实际写入的同版本 Flag；由版本化生成器与题目同步，不能手工随意更改，不能在运行时随机化。
- match：一般填写 trim。
- `hint` 是可选字段，可以提供简短、渐进的方向提示，例如提醒玩家观察某类业务功能、信息来源或权限边界。不要因为担心剧透而直接删除已有提示；应将过于具体的提示改写为方向性提示。提示不得包含精确路由、参数、Payload、命令、凭据、Flag 路径、绕过细节或完整利用顺序。
- 一个 Challenge 可包含任意数量的 Quiz；平台按出现顺序解锁，不设固定 Quiz 数量上限。不同 Challenge 复用同一 Lab 时，可以重复同一枚 Flag 作为不同训练范围；重复引用不产生新的独立 Flag 获取目标。
- 已发布题目的 quiz.title 是阶段身份（matchKey），一旦有学员记录，不能为文案润色而修改标题；创建新阶段需遵循平台的历史完成记录规则。

平台实际支持 ~~~quiz 和三个反引号开头的 quiz fence，必须闭合且处于顶层；不要放到缩进代码块里。题解写在同级 writeup.md，不写在玩家正文里。

## 发布前校验

1. 验证新题路径采用 `challenges/<唯一 challenge-slug>/<任意挑战名>.md`，目录直接位于 `challenges/` 下；同目录不得含两篇挑战正文，不按类别或 Lab 再嵌套。
2. 检查 YAML category、level、lab、summary，验证 quiz 的 title/prompt/answer/match 与目标一致；如有 hint，确认它只提供方向性帮助，不泄露精确解法。
3. 检查 `labs/<lab-slug>/writeup.md` 母稿及阶段映射是否齐全，并运行 `python3 scripts/sync_challenge_writeups.py --lab <lab-slug> --check` 核实同目录派生 `writeup.md` 与母稿一致；平台只导入 Challenge 题解，不会导入 Lab 母稿。
4. 对齐全部 Flag 的版本 Manifest、镜像种子、quiz.answer 和 Challenge/Quiz 绑定；工程 CI 核对普通业务与初始化一致性，逐阶段真实利用 E2E 必须覆盖每个实际开放的独立 Flag 获取目标。未跑通的阶段不能标为验证通过。
5. 新 Challenge 的路径、同级 writeup 和阶段标题在发布前固定；发布后的更名需评估进度兼容性。

Code 的合法多题示例：`challenges/code/Code.md`、`challenges/code-editor/一行不差.md`、`challenges/code-night-shift/夜班守则.md`。三道题的 Challenge slug 和显示名称各自独立，都可以绑定 `lab: code`，并按需复用同一 Lab 的 Flag。


## 无 Flag 的知识问答 Quiz

不需要独立 Flag 的知识目标可以使用 kind: question，不要为了填充阶段而制造虚假 Flag：

~~~~text
~~~quiz
title: 确认 Web 服务的执行身份
kind: question
prompt: |
  提交处理请求的 Linux 账户名称。
answer: "www-data"
match: trim
hint: |
  关注实际处理请求的服务进程身份。
~~~
~~~~

此类 Quiz 可以对应 Lab 母稿中的普通学习阶段 ID，并由 writeup-challenges.json 单独映射；题解说明证据与判断过程，不生成或复用 Flag。