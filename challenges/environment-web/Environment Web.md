---
category: Web Security
tags:
  - Auth Bypass
  - File Upload
summary: 从一个环境保护倡议网站开始，检查公开业务与会员资料管理之间的访问边界。
level: medium
lab: environment
---

# 场景

一个环境保护倡议组织运营着公开网站和会员服务。近期，组织希望对账户管理与资料维护流程进行独立检查。请从对外开放的业务开始，评估应用在不同访问状态下如何处理账户资料，并提交 Web 阶段的验证结果。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: Web Foothold
kind: flag
prompt: |
  提交公开应用阶段对应的完整 Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 比较登录请求中影响应用环境的参数及其返回页面；进入管理界面后，再检查上传文件的实际内容、MIME 与文件名扩展名是否一致。
~~~
