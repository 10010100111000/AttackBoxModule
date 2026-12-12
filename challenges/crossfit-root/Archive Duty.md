---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Cron
  - FTP
  - SSH
summary: 俱乐部的自动化维护任务持续处理会员消息，但它们的执行身份与文件权限是否匹配？
level: hard
lab: crossfit
---

IronPulse 定期将会员资料归档，另由值班人员维护文件。请评估归档任务和账户授权是否符合各自职责，按下方三项目标提交 Flag。

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交 IronPulse 网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~

~~~quiz
title: 普通系统账户
kind: flag
prompt: |
  提交普通系统账户持有的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~

~~~quiz
title: 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Root Flag。
answer: "TTP{dpnvk674ehot4lra}"
match: trim
~~~
