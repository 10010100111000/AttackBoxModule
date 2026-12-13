---
summary: "报告从研究员手里交到团队后，还要经过哪些人处理？"
level: easy
lab: bountyhunter
---

# 报告平台

Bounty Hunters 的新报告系统还在测试。提交前，研究员可以预览报告标题、漏洞编号、评分和预估赏金。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: 检查浏览器实际提交的数据格式，以及服务端解析 XML 时会访问哪些外部资源。
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: 留意主机上的日常管理任务与普通账户的权限范围。
~~~
