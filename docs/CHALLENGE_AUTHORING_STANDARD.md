# TryToPwn Challenge 文件与 Quiz 格式规范

本文件记录平台导入路径与 Quiz 格式合约。Challenge 的玩家视角、Guided Mode Question/Hint、入口披露、命名、元数据、Tag 和 Writeup 内容规范以 [CHALLENGE_AUTHORING.md](CHALLENGE_AUTHORING.md) 为准；平台语法仍以 AttackBox 的实际解析器和内容指南为准。

## 路径与文件职责

- `labs/<lab-slug>/README.md`：靶机运行与维护所需的简明事实，例如组件版本、端口、启动方式、环境变量、Flag 初始化方式和运行限制。
- `labs/<lab-slug>/writeup.md`：可选的 Lab 级整机 Writeup/概览或第三方参考链接；优先提供中文内容。它不替代每道 Challenge 的独立 Writeup。
- `reports/<lab-slug>/`：内部专用目录，保存研究报告、实现报告、源码审计、测试/验收报告和内部技术记录。
- `challenges/<challenge-slug>/<自定义挑战名称>.md`：玩家可见的 Challenge 正文，直接位于 `challenges/` 下。
- **`challenges/<challenge-slug>/writeup.md`：每道 Challenge 必须提供的独立玩家可见 Writeup。** 必须针对当前 Challenge，从靶机初始状态讲清到达本题目标的完整路径；不得由 Lab 级 Writeup 自动截取，也不得依赖其他 Challenge 的完成状态。
- Challenge 目录不得放置研究报告、实现报告、源码审计或测试/验收报告。Challenge Writeup 是教学内容，不属于内部报告。
- Challenge 目录不按类别或 Lab 增加中间层级。分类由 YAML `category` 表达，Lab 通过 YAML `lab` 绑定。

## YAML 头部

必须使用独立的前后 `---` 包围配置字段。本仓库每份新建或复审后的 Challenge 必须填写：

- `category`：主要学习方向，例如 `Web Security`、`Linux Privilege Escalation`。
- `level`：`easy`、`medium` 或 `hard`。
- `lab`：实际绑定的 Lab slug。
- `summary`：卡片简介，真实对应题目背景，不泄露技术路径；平台最多 500 字。
- `tags`：必填 1–8 个，每个 1–32 字符；采用 [CHALLENGE_TAXONOMY.md](CHALLENGE_TAXONOMY.md) 中的规范名称，按真实考点填写。

YAML 不添加平台不认识的自定义字段。Challenge 显示名称来自文件名，不添加顶层 `title`。

## Quiz 固定约定

每道 Question 或 Flag 在正文顶层使用独立的 `~~~quiz` 围栏：

~~~~text
~~~quiz
title: 识别目标应用版本
kind: question
prompt: |
  当前运行的应用版本是什么？
answer: "经实际验证的版本"
hint: |
  提示应针对当前靶机的具体页面、响应或配置线索。
match: trim
~~~
~~~~

- `kind: question`：HTB Labs Guided Mode 风格的靶机特定检查问题。必须有可验证的标准答案，可考察操作结果、分析判断或漏洞/技术理解。
- `kind: flag`：真实靶机目标，要求提交实际 Flag；Flag 由版本化 Manifest 与靶机初始化数据同步。
- `title`：简洁说明当前问题或 Flag 目标，不使用数字序号和泛化标题。
- `prompt`：Question 写具体任务问题；Flag 写清楚需要提交的目标 Flag。
- `answer`：Question 为真实验证的标准答案；Flag 为当前版本精确 Flag。
- `hint`：可选的靶机特定方向提示，不得直接给出标准答案、完整命令链、Payload、凭据或完整利用顺序。
- `match`：通常使用 `trim`；仅使用解析器支持的匹配模式。

Quiz 必须处于 Challenge 正文顶层并正确闭合，不得嵌套在代码块或 HTML 容器中。不要把研究/实现报告放进 Quiz 字段。

## 发布前校验

1. Challenge 路径为 `challenges/<唯一 slug>/<自定义显示名称>.md`，每个目录恰好有一份玩家可见的 Challenge 正文。
2. 每个 Challenge 目录必须同时有 `writeup.md`；Writeup 必须与当前题目范围一致、中文优先、从靶机初始状态讲清完整路径。
3. Challenge Writeup 不得假设其他 Challenge 已完成，也不得由 Lab 级 Writeup 机械截取；专项题只写当前专项的完整路径。
4. Challenge 目录不得存在研究报告、实现报告、源码审计或测试/验收报告。
5. YAML 的 `category`、`level`、`lab`、`summary`、`tags` 完整且准确。
6. Question 的答案必须经当前 Lab 的实际行为或源码/配置证据验证；Flag 答案必须与版本 Manifest 和靶机初始化数据一致。
7. Lab 级 `labs/<slug>/writeup.md` 可以保留一份整机中文 Walkthrough 或第三方 Writeup 参考，不得代替各 Challenge Writeup。
8. 研究、实现和验收报告只放在 `reports/<slug>/`。
