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
title: IronPulse 网站运行账户
kind: flag
prompt: |
  请提交俱乐部网站服务账户持有的完整 Flag。
answer: "TTP{de2cdyy2sj5wop4g}"
match: trim
~~~

~~~quiz
title: 俱乐部值班人员的主机账户
kind: flag
prompt: |
  请提交 IronPulse 主机上普通系统用户持有的完整 User Flag。
answer: "TTP{4tcd7akkxxm7c2pq}"
match: trim
~~~

~~~quiz
title: IronPulse 系统管理员
kind: flag
prompt: |
  请提交 IronPulse 主机系统管理员持有的完整 Root Flag。
answer: "TTP{dpnvk674ehot4lra}"
match: trim
~~~
