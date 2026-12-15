---
category: Web Security
tags:
  - IDOR
  - Username Enumeration
  - Sensitive File Disclosure
summary: 团队文档按账户归档。检查文档查看功能是否真正验证了文件归属。
level: easy
lab: nocturnal
---

Nocturnal 为团队提供文档上传和查阅服务。请从普通成员的正常操作开始，核对文档的可见范围，确认是否存在未向当前成员授权的业务资料。

**访问入口：** http://靶机IP:80/

先注册普通账户并上传一份自己的文档，熟悉正常的文件查看流程；再独立调查其他账户的文档访问边界。本题只提交文档越权访问阶段的 Flag。

```quiz
title: 获取团队文档中的 Flag
kind: flag
prompt: |
  提交从越权可访问的团队文档中确认的完整 Flag。
answer: "TTP{w5mphsxgy24woo6k}"
match: trim
hint: |
  捕获正常打开自己文档时的请求，关注请求如何指定文件所有者和文件名。比较一个不存在的用户名与一个真实用户但不存在的文件所返回的响应。
```
