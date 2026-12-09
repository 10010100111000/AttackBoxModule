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

你已经取得 Outbound 主机上的普通用户访问权限。现在需要完成主机权限审查，判断系统维护工具与高权限操作之间的边界是否可靠，并取得最终系统访问证明。

**访问入口：** `http://mail.outbound.test/`
**SSH：** `mail.outbound.test:22`

请将靶机 IP 映射到 `mail.outbound.test`。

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
