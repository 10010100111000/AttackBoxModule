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
title: 邮件服务的内部审计记录
kind: flag
prompt: |
  请提交 Outbound 邮件服务内部审计记录中的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: Jacob 的邮箱迁移记录
kind: flag
prompt: |
  请提交 Jacob 邮箱迁移记录中的完整 Flag。邮件服务的内部审计记录有单独的提交项。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~

~~~quiz
title: Jacob 的主机账户
kind: flag
prompt: |
  请提交 Jacob 的 Linux 账户持有的完整 User Flag，注意与同一员工的邮箱迁移记录区分。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~

~~~quiz
title: 邮件服务器的系统管理员
kind: flag
prompt: |
  请提交 Outbound 主机系统管理员持有的完整 Root Flag。
answer: "TTP{r6336uwggg6ciwgr}"
match: trim
~~~
