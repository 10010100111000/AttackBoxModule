---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: 已公开的业务入口只是主机的一部分；请从初始状态重新评估外部服务，并继续检查内部服务与本地权限边界。
level: easy
lab: horizontall
---

# Follow-up Assessment

请从分配的靶机初始状态开始，独立侦察对外服务并识别公开应用入口。通过真实应用路径取得普通 Linux 用户访问权限后，再检查内部服务与本地权限边界。题面不预先提供域名、端口清单、SSH 服务信息或已有 Shell。

~~~quiz
title: 确认内部 Web 应用的监听端口
kind: question
prompt: |
  取得普通用户的主机访问权限后，内部 Web 应用实际监听的 TCP 端口号是多少？
answer: "8000"
match: trim
hint: |
  在通过公开应用取得的普通用户会话中查看 TCP 监听列表，找到内部 Web 服务对应的端口；不要把对外网站端口当成内部服务端口。
~~~

完成本阶段评估后，提交本次独立攻击路径中取得的用户级 Flag，以及本阶段要求的系统级 Flag。

~~~quiz
title: 获取 Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交通过本次攻击路径取得的完整用户级 Flag。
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
