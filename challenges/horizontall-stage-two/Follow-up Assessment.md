---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: 已取得的用户级访问权限只覆盖了主机的一部分；请继续评估内部服务与本地权限边界。
level: easy
lab: horizontall
---

# Follow-up Assessment

上一阶段的评估已经建立了用户级访问。请在同一目标实例中继续检查内部服务与本地权限边界，并保留已有的实例状态。

~~~quiz
title: 确认内部 Web 应用的监听端口
kind: question
prompt: |
  通过现有服务访问内部 Web 应用时，目标服务监听的 TCP 端口号是多少？
answer: "8000"
match: trim
hint: |
  在已经获得的服务端会话中查看 TCP 监听列表，找到内部 Web 服务对应的端口；不要把对外网站端口当成内部服务端口。
~~~

完成后提交此前取得的用户级 Flag，以及本阶段要求的系统级 Flag。

~~~quiz
title: 获取 Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交上一阶段取得的完整用户级 Flag。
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
