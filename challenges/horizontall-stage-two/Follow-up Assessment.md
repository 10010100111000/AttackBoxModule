---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: "客户看到的公司首页和团队维护的业务服务共用一台主机。"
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
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员的 Flag 文件内容。
answer: "TTP{ybgllcito7riarc5}"
match: trim
~~~
