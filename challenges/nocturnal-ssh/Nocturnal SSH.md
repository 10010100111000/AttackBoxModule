---
category: Linux Fundamentals
tags:
  - SSH
summary: 应用服务和系统账户分属不同身份，站点侧访问是否会影响普通用户的账户安全？
level: easy
lab: nocturnal
---

Nocturnal 分别管理文档平台和主机账户。请检查站点访问权是否影响用户的个人资料，提交普通系统用户的 Flag。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{azxwrmwta65iiez3}"
match: trim
hint: 区分应用身份与系统身份，留意相关账户资料的保护方式。
```
