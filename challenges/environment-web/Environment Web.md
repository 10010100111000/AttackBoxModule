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

目标主机使用训练域名 `environment.test`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> environment.test
```

~~~quiz
title: Web Foothold
kind: flag
prompt: |
  提交公开应用阶段对应的完整 Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 先熟悉公开页面与账户功能，再比较登录前后可见内容的变化。
~~~
