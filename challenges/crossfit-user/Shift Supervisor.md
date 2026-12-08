---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: 网站维护团队留下的部署资料比面向会员的文档更接近真实运行环境。
level: insane
lab: crossfit
---

你已经取得 IronPulse 网站服务账户的访问能力。现在请继续审计主机上的账户资料与部署流程，确认哪一个普通系统账户承担日常维护工作。

完成前置的网站阶段后，取得该普通系统账户的 Flag。

**初始入口：** http://gym.trytopwn.test/

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交 IronPulse 网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交通过主机账户访问取得的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~
