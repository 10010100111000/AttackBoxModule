---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: 网站维护团队留下的部署资料比面向会员的文档更接近真实运行环境。
level: hard
lab: crossfit
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的执行权限。从公开 HTTP 入口调查会员站点与内部复核流程，完成必要的 Web 服务访问，再检查主机账户资料和部署流程，恢复普通系统账户凭据并取得 User Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交通过主机账户访问取得的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~
