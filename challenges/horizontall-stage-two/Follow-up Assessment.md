---
category: Linux Privilege Escalation
tags:
  - Authentication Bypass
  - Command Injection
  - SSH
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
hint: |
  登录后检查主机监听的 TCP 端口，区分对外服务与仅绑定本地地址的应用。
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
  确认 Web 服务进程的实际系统身份，并检查该身份能够读取的主机文件范围。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标主机 root 主目录中的完整 Root Flag。
answer: "TTP{ybgllcito7riarc5}"
match: trim
hint: |
  检查内部应用在异常时返回的调试信息，并关注错误处理组件如何处理可写日志与修复方案。
~~~
