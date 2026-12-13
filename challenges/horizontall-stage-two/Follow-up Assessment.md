---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: "展示页面背后还有需要日常维护的应用服务。"
level: easy
lab: horizontall
---

# 平台维护

Horizontall 在官网展示团队提供的数字服务和客户评价。访客可以浏览项目介绍，联系团队洽谈合作。

~~~quiz
title: 确认内部 Web 应用的监听端口
kind: question
prompt: |
  提交通过现有服务访问内部 Web 应用时对应的 TCP 端口号。
answer: "8000"
match: trim
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交 Horizontall 普通用户账户对应的完整 Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{ybgllcito7riarc5}"
match: trim
~~~
