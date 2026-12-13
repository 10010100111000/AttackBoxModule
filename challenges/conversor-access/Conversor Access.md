---
category: Linux Fundamentals
tags:
  - SSH
summary: 报告服务和主机账户分属不同职责，请确认应用侧访问是否影响普通用户的安全。
level: medium
lab: conversor
---

Conversor 将用户提交的报告转换为可读文档。平台希望确认，报告处理服务是否能接触主机用户的私人资料。请提交普通系统用户的 Flag。

```quiz
title: 报告服务器的普通用户
kind: flag
prompt: |
  请提交 Conversor 主机上普通用户的完整 Flag。此项属于个人账户，不属于报告转换服务。
answer: "TTP{92280af41d90110f}"
match: trim
hint: 区分应用账户资料与主机账户的访问条件。
```
