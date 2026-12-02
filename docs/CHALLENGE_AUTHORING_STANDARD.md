# TryToPwn Challenge 编写与题解规范

本规范以 attackbox/main 的真实解析器和 docs/content-authoring.md 为依据；如格式规则变化，应先更新平台解析器与测试，再同步本文件。分类体系见 CHALLENGE_TAXONOMY.md。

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
- tags：可选，最多 8 个，每个 1–32 字符；按实际考察知识点选取，简单题不凑数，不在 Tag 中泄露解法或具体账户。

YAML 配置头不接受随意添加的字段。标题来自文件名，不要把 title 当作新的 YAML 字段。

## 场景写作：可以放肆，但不要提示

鼓励每道题选择不同的叙事口吻，例如招聘考试、机房值班记录、故障通报、荒诞广告、内部审计、冷幽默、鼓励或适度挖苦；不要每篇都用“你是一名安全研究人员，请分析目标系统”的固定模板。

正文和 summary 可以介绍与原版相符的普通业务功能、受测范围、背景和目标文件。禁止写出利用方法、操作顺序、内部组件的隐藏位置、可直接使用的账户/口令或“请检查某某配置”的引导。不能为丰富故事编造实际没有实现的 Web 功能。

## Quiz 固定约定

每道需要交 Flag 的题目，在正文顶层写独立的 ~~~quiz 围栏，内容使用 YAML 字段：

~~~~text
~~~quiz
title: 获取 /home/example/user.txt
kind: flag
prompt: |
  提交目标机器中 /home/example/user.txt 的完整 Flag。
answer: "TTP{exampleonly}"
match: trim
~~~
~~~~

- title：**明确说明要取得哪个文件/页面/业务记录上的 Flag**，但不得说明如何获取。路径性 Flag 通常写“获取 /具体/路径/文件名”；DB 或页面 Flag 写清楚业务目标，不给漏洞入口。
- prompt：清楚告知交什么，与 title 指向同一个目标；不要重复教学、命令或暗示。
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
