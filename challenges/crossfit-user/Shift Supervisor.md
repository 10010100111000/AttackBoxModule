---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: 网站维护团队留下的部署资料比面向会员的文档更接近真实运行环境。
level: hard
lab: crossfit
---

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的执行权限。从公开 HTTP 入口开始，完成网站服务账户阶段的复核，再检查主机账户资料和部署流程，恢复普通系统账户凭据并取得 User Flag。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交通过 IronPulse 网站业务流程取得的完整 Web Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
hint: 先观察公开会员网站的留言与内部复核流程，确认网站服务账户的实际执行边界。
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交通过主机账户访问取得的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
hint: 完成 Web 阶段后，检查主机账户资料和部署流程，恢复普通系统账户凭据并验证 SSH 登录身份。
~~~
