---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: "哪些场馆事务需要由员工处理？"
level: hard
lab: crossfit
---

# 员工账户

IronPulse 通过官网介绍健身课程，接收访客咨询。会员和工作人员还会用它处理日常训练事务。

访问入口为 `http://gym.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交 IronPulse 网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~

~~~quiz
title: 最终提交 · 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~
