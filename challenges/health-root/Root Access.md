---
category: Linux Privilege Escalation
tags:
  - SSRF
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: 一台主机上的 Web 任务会在后台持续运行。检查普通用户与系统维护任务之间的权限边界。
level: medium
lab: health
---

# Root Access

这台主机承载着一项 Web 监控业务与后台维护任务。检查普通用户能够影响的数据，以及系统维护任务处理这些数据时的权限边界，最终取得目标系统的 root 权限。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  从 Webhook Test 的 monitoredUrl 出站请求与 webhookUrl 回调两条方向入手，观察服务器如何处理重定向。
~~~

~~~quiz
title: Retrieve the Linux user's Flag
kind: flag
prompt: |
  提交普通 Linux 用户对应的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
hint: |
  从 Gogs 返回的用户数据恢复凭据，验证 SSH 登录，并确认实际 Linux 用户身份。
~~~

~~~quiz
title: Retrieve the Root Flag
kind: flag
prompt: |
  提交目标容器 Root 阶段取得的完整 Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
hint: |
  留意系统以高权限周期执行的维护任务，检查它读取的持久化数据是否只能由受信任的流程修改。
~~~
