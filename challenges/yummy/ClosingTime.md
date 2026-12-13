---
category: Linux Privilege Escalation
tags:
  - Path Traversal
  - JWT
  - SQLi
  - Credential Reuse
  - SSH
  - Sudo
  - Cron
summary: 餐厅员工、服务账户和主机管理员各自保管哪些资料？
level: hard
lab: yummy
---

Yummy 的顾客可以预订餐位、设置日历提醒，餐厅员工在后台管理订座。负责网站和数据库的服务账户与维护服务器的人员各有自己的职责。

本题有四枚 Flag。其中两枚分别由网站和数据库的服务账户保管，另两枚属于质量保障人员和系统管理员。

~~~quiz
title: 预订网站的运行账户
kind: flag
prompt: |
  请提交负责运行 Yummy 预订网站的服务账户所持有的完整 Web Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  顾客和餐厅员工都能登录网站，这两类业务账户都不属于网站运行账户。
~~~

~~~quiz
title: MySQL 服务账户
kind: flag
prompt: |
  请提交由 Yummy 的 MySQL 服务账户保管的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  这枚 Flag 属于运行数据库的系统账户。订单号、顾客编号等业务数据不符合要求。
~~~

~~~quiz
title: 质量保障人员的个人账户
kind: flag
prompt: |
  请提交 Yummy 主机上质量保障人员（QA）个人账户持有的完整 User Flag。
answer: "TTP{422f0d97dbf9fb1a}"
match: trim
hint: |
  本项对应工作人员的个人账户，区别于负责网站和数据库的服务账户。
~~~

~~~quiz
title: 预订服务器的系统管理员
kind: flag
prompt: |
  请提交 Yummy 服务器上由系统管理员（root）保管的完整 Root Flag。
answer: "TTP{9d5a3f4c4831e805}"
match: trim
hint: |
  餐厅后台管理员负责管理预订，本项指负责整台服务器的管理员。
~~~
