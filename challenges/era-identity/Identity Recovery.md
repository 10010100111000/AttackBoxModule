---
category: Web Security
tags:
  - Authentication Bypass
summary: 文件平台如何区分普通成员和管理员的业务资料？
level: medium
lab: era
---

工作室通过文件平台管理成员和项目。请核对后台管理资料的访问范围，提交 Identity Flag。

将平台分配的目标 IP 映射到本地实验域名 `era.test` 和 `file.era.test`。公开网站入口为 `http://era.test/`。

~~~quiz
title: Identity Recovery Flag
kind: flag
prompt: |
  提交文件平台管理员业务区域中的完整 Identity Flag。
answer: "TTP{v474xfgkr6kn7sou}"
match: trim
hint: 观察账户维护操作与身份之间的关联。
~~~
