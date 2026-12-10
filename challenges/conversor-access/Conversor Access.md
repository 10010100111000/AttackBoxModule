---
category: Linux Fundamentals
tags:
  - SQLite
  - SSH
summary: "报告服务和主机账户分属不同职责，请确认应用侧访问是否影响普通用户的安全。"
level: medium
lab: conversor
---

本题接续 Conversor 的应用服务阶段。请从已经取得的应用访问继续核对主机资料与账户的保护范围，完成普通系统用户阶段的验证。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{92280af41d90110f}"
match: trim
hint: 区分应用账户资料与主机账户的访问条件。
```
