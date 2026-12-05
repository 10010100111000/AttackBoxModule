---
category: Web Security
tags:
  - Cypher Injection
summary: Graph ASM 的受保护工作区保存着当前资产环境的识别信息。
level: medium
lab: cypher
---

Graph ASM 为安全团队提供资产发现与关系分析工作区。公开首页可以了解产品功能，但实际的工作区信息只对已登录用户开放。

请检查应用的身份验证流程，进入工作区，并提交页面中显示的工作区识别信息。

**访问入口：** http://<靶机IP>/

~~~quiz
title: 获取 Graph ASM 工作区的 Flag
kind: flag
prompt: |
  提交登录后 Graph ASM 工作区中显示的完整 Flag。
answer: "TTP{l0g1n_byp4ss_w0rk5}"
match: trim
~~~
