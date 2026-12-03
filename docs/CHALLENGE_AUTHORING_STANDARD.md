# TryToPwn Challenge 编写与题解规范

本规范记录平台导入路径与 Quiz 格式合约；**未来新 Lab 的写作、Writeup 深度和统一 Tag 选择以 [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) 与 [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) 为准**。平台解析语法始终以 attackbox/main 的实际解析器和 docs/content-authoring.md 为准。若字段规则变化，应同步更新相关文档与测试。

## 路径与文件职责

- labs/<lab-slug>/README.md：靶机服务、组件版本、普通业务、Flag 放置、测试证据及限制，不作为学员挑战正文。
- labs/<lab-slug>/writeup.md：可保存整台 Lab 的内部技术研究和完整链路记录；平台当前不会自动同步这个文件。
- challenges/<challenge-slug>/<显示标题>.md：每道 Challenge 只有一个 Markdown 正文；文件名直接用作列表显示名称，目录名就是唯一 slug。
- challenges/<challenge-slug>/writeup.md：与该 Challenge 对应的官方题解，平台会在同步此题时一并读取。
- 一台 Lab 允许对应多道 Challenge，但不得通过更深的分类子目录模拟一级分类。错误示例：challenges/web/code/editor.md；正确示例：challenges/code-editor/一行不差.md。
- 分类属于 YAML 的 category，不属于目录层级。正式发布前确认内容仓库扫描配置指向 AttackBoxModule 正确分支和 challenges 根目录。

## YAML 头部

必须使用独立的前后 --- 包围配置字段。本仓库新挑战至少填写：

- category：六个可扩展主分类之一，如 Web Security、Linux Privilege Escalation；不要通过文件夹名推断。
- level：easy、medium 或 hard。
- lab：已规划的单台靶机 slug；提交前核对 Lab 绑定。
- summary：卡片简介，可以是世界观、广告、角色台词、调侃、悬念；应真实对应题目场景，不泄露技术路径。平台限制最多 500 字。
- tags：平台解析器层面可选，但本题库**新 Challenge 必须填写 1–8 个**、每个 1–32 字符，必须采用 [统一漏洞 Tag 名称](CHALLENGE_TAXONOMY.md#tag-规范以筛选质量为准)（例如 SQLi、XSS），按真实考点标注；不为凑数罗列无关技术、子类型别名或透露解法。

YAML 配置头不接受随意添加的字段。标题来自文件名，不要把 title 当作新的 YAML 字段。

## 场景写作：可以放肆，但不要提示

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
- 不添加 hint 字段，不写“提示”“思路”“从哪儿入手”之类段落。平台解析器虽然支持可选 hint，但本题库不使用。
- 一个 Challenge 可包含多段 quiz；平台按出现顺序解锁。不同 Challenge 复用同一 Lab 时，可以重复同一枚 Flag 作为不同训练范围。
- 已发布题目的 quiz.title 是阶段身份（matchKey），一旦有学员记录，不能为文案润色而修改标题；创建新阶段需遵循平台的历史完成记录规则。

平台实际支持 ~~~quiz 和三个反引号开头的 quiz fence，必须闭合且处于顶层；不要放到缩进代码块里。题解写在同级 writeup.md，不写在玩家正文里。

## 发布前校验

1. 验证路径只有 challenge-slug/标题.md 两段；同目录不得含两篇挑战正文。
2. 检查 YAML category、level、lab、summary，验证 quiz 的 title/prompt/answer/match 与目标一致，无 hint 或明示的解题路径。
3. 检查同目录 writeup.md 是否对应当前 Challenge，不把 labs/<slug>/writeup.md 误认为已被平台导入。
4. 对齐 Flag 版本 Manifest、镜像种子、quiz.answer 和 Challenge 数量；CI 核对普通业务与真实可达性，未跑通的阶段不能标为验证通过。
5. 新 Challenge 的路径、同级 writeup 和阶段标题在发布前固定；发布后的更名需评估进度兼容性。

当前 Code 的合法示例：challenges/code/Code.md、challenges/code-editor/一行不差.md、challenges/code-night-shift/夜班守则.md，三者都绑定 lab: code。
