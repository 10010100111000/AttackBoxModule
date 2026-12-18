---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Cron
  - FTP
  - SSH
summary: 俱乐部的自动化维护流程持续处理会员消息，请评估相关操作的权限边界。
level: hard
lab: crossfit
---

IronPulse Performance Club 使用自动化流程处理会员消息与日常归档。请从目标初始状态开始，独立完成必要的侦察与安全评估，最终取得目标主机的 root 权限。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交通过 IronPulse 网站业务流程取得的完整 Web Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
hint: 从会员留言和内部复核流程入手，观察目标内浏览器如何处理被记录的请求信息。
match: trim
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交通过主机账户访问取得的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
hint: 检查网站服务账户能够读取的部署资料，恢复普通账户凭据并确认 SSH 登录身份。
match: trim
~~~

~~~quiz
title: root 用户的访问标记
kind: flag
prompt: |
  请提交目标主机最高权限下取得的完整 Flag。
answer: "TTP{dpnvk674ehot4lra}"
hint: 检查自动化消息处理与归档流程，关注外部输入如何影响程序执行和文件操作，并确认相关权限边界。
match: trim
~~~
