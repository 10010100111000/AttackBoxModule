---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: Horizontall 的内部服务与主机维护权限需要进一步核对。
level: easy
lab: horizontall
---

# Follow-up Assessment

Horizontall 的开发团队最近发现内部维护服务存在异常行为。你受邀继续检查这台主机，确认内部服务与本地权限配置是否安全。

~~~quiz
title: 确认内部 Web 应用的监听端口
kind: question
prompt: |
  提交通过现有服务访问内部 Web 应用时对应的 TCP 端口号。
answer: "8000"
match: trim
~~~

完成评估后提交系统级 Flag。

~~~quiz
title: Horizontall 用户 Flag
kind: flag
prompt: |
  提交普通 Linux 用户主目录中保存的完整 User Flag。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
hint: |
  检查 Web 应用配置与主机账户之间是否存在凭据复用，并确认发现的凭据能否用于主机登录。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标主机 root 主目录中的完整 Root Flag。
answer: "TTP{ybgllcito7riarc5}"
match: trim
hint: |
  取得普通账户访问后，检查内部服务的监听范围及其本地授权关系。
~~~
