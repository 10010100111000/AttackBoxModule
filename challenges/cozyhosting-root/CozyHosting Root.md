---
category: Linux Privilege Escalation
level: easy
lab: htb-cozyhosting
summary: 维护人员的权限配置需要复核。请从公开服务开始完成必要的访问验证，并判断现有授权是否真的限制了维护操作的执行范围。
tags:
  - Sudo
  - SSH
---

Cozy Hosting 正在复核一项长期使用的维护授权。请从靶机初始状态开始，完成到达维护账户所需的调查，再验证该授权能否被用于超出预期的操作，并取得最高权限的证明。

~~~quiz
title: 后台维护说明中的核验标记
kind: flag
prompt: |
  进入运维工作区后，提交后台维护说明中记录的完整核验标记。
answer: "TTP{cozyweb4r7m2q5xk}"
match: trim
hint: |
  阅读维护表单上方的说明信息，留意其中的核验标记。
~~~

~~~quiz
title: 维护服务账户的 User Flag
kind: flag
prompt: |
  建立普通系统账户的 SSH 会话后，提交该账户主目录中的完整 User Flag。
answer: "TTP{cozyuser6p2v4n7q}"
match: trim
hint: |
  确认当前 SSH 会话的账户身份，再检查该账户能够读取的用户资料。
~~~

~~~quiz
title: 维护账户获准执行的程序
kind: question
prompt: |
  本地授权规则明确允许该账户以 root 身份执行哪个程序？
answer: "/usr/bin/ssh *"
match: trim
hint: |
  检查维护账户的 sudo 授权清单，留意命令后是否还允许附加参数。
~~~

~~~quiz
title: SSH 客户端的代理执行选项
kind: question
prompt: |
  SSH 客户端中，哪个选项会在建立连接前执行本地代理命令？
answer: "ProxyCommand"
match: trim
hint: |
  查看该账户被 sudo 允许执行的程序，并查阅 SSH 客户端对代理连接的说明。
~~~

~~~quiz
title: 系统最高权限标记
kind: flag
prompt: |
  突破远程维护命令的本地权限边界后，提交完整的 Root Flag。
answer: "TTP{cozyroot5m3x7k2p}"
match: trim
hint: |
  关注 SSH 客户端在建立网络连接前执行的本地命令，以及该命令实际使用的身份。
~~~
