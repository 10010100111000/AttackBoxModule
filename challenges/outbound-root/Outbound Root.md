---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
  - SSH
  - Sudo
summary: Outbound 的系统监控工具被授予了比日常诊断更宽泛的文件系统权限。
level: easy
lab: outbound
---

Outbound 的邮件服务正在迁移。请核对邮件审计资料、迁移记录、个人账户和主机管理权限，按下方四个目标提交 Flag。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交邮件服务阶段对应的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  提交员工邮箱记录阶段对应的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~

~~~quiz
title: 获取 Jacob Linux 用户的 Flag
kind: flag
prompt: |
  提交普通 Linux 用户阶段对应的完整 Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段对应的完整 Flag。
answer: "TTP{r6336uwggg6ciwgr}"
match: trim
~~~
