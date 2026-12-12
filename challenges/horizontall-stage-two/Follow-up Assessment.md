---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: Horizontall 希望核对内部应用与系统管理权限。
level: easy
lab: horizontall
---

Horizontall 在同一台主机上运行对外业务和内部应用。请独立评估两类应用涉及的主机权限，分别提交用户和系统管理员的 Flag。

~~~quiz
title: 确认内部 Web 应用的监听端口
kind: question
prompt: |
  提交通过现有服务访问内部 Web 应用时对应的 TCP 端口号。
answer: "8000"
match: trim
~~~

完成后提交此前取得的用户级 Flag，以及本阶段要求的系统级 Flag。

~~~quiz
title: 获取 Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交 Horizontall 普通用户的完整 Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~

~~~quiz
title: 获取 Horizontall 系统级访问的 Flag
kind: flag
prompt: |
  提交本阶段取得的完整系统级 Flag。
answer: "TTP{ybgllcito7riarc5}"
match: trim
~~~
