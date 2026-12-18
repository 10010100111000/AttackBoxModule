---
category: Linux Fundamentals
tags:
  - SSRF
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 从 Web 服务中发现的线索，是否能帮助你取得这台 Linux 主机的普通用户访问权限？
level: medium
lab: health
---

# SSH Access

这台主机同时运行着服务监控应用与内部代码托管服务。调查它们之间的访问边界和凭据管理方式，取得普通 Linux 用户的访问权限。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  先完成 Webhook 重定向与内部 Gogs 用户搜索，再检查 API 返回的用户资料字段。
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
hint: |
  从 Gogs 返回的密码摘要和盐值恢复账户口令后，验证该凭据是否被 Linux SSH 账户复用；登录后确认身份并读取该用户的 Flag。
~~~
