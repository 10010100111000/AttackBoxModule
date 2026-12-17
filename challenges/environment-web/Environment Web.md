---
category: Web Security
tags:
  - Authentication Bypass
  - File Upload
summary: 从一个环境保护倡议网站开始，检查公开业务与会员资料管理之间的访问边界。
level: medium
lab: environment
---

一个环境保护倡议组织运营着公开网站和会员服务。近期，组织希望对账户管理与资料维护流程进行独立检查。请从对外开放的业务开始，评估应用在不同访问状态下如何处理账户资料，并提交 Web 阶段的验证结果。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 公开应用的访问标记
kind: flag
prompt: |
  提交公开应用阶段取得的完整 Web Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 比较登录请求与页面响应在不同请求条件下的差异，确认应用是否始终执行相同的身份验证流程；再检查资料维护功能对上传内容的处理方式。
~~~
