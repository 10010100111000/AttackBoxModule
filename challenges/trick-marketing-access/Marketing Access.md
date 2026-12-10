---
summary: "宣传网站承载公开业务内容，站点服务与主机账户之间是否保持了应有的隔离？"
level: medium
lab: trick
---

本题接续 Trick 的运营资料调查。请使用已经发现的宣传站点开展审查，确认其业务功能是否会影响主机普通用户的访问边界。

访问前，将实际发现的本地业务主机名映射到当前目标 IP。提交主机普通用户阶段的 Flag。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: 观察正常页面内容的加载方式，以及站点服务的访问范围。
```
