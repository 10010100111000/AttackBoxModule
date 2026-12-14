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

IronPulse Performance Club 的自动化维护任务会定期处理会员消息和归档文件。请从靶机初始状态开始，自行侦察公开业务与对外服务，沿着真实的网站、账户和文件传输流程取得普通系统账户访问权限，再审计自动化维护任务、文件传输服务与归档流程，确认这些组件之间的权限边界是否可靠。题面不预先提供服务清单、端口、FTP 或 SSH 入口，也不要求先完成其他 Challenge。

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
