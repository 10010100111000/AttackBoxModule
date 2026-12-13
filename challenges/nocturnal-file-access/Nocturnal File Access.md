---
category: Web Security
tags:
  - IDOR
summary: 团队文档按账户归档，普通成员能否访问职责范围之外的资料？
level: easy
lab: nocturnal
---

Nocturnal 为团队提供文档上传和查阅服务。请从普通成员的正常操作开始，核对文档的可见范围，确认是否存在未向该成员授权的业务资料。

本题目标是文档审查阶段的 Flag。

```quiz
title: 团队归档文档
kind: flag
prompt: |
  请提交 Nocturnal 受限团队文档中保存的完整 Flag。
answer: "TTP{w5mphsxgy24woo6k}"
match: trim
hint: 比较正常文档浏览时的身份与资料归属。
```
