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

你已经从 Outbound 的 Webmail 服务进入内部账户。现在需要完成主机权限审查，判断系统管理员为诊断工具配置的执行边界是否可靠，并取得最终系统访问证明。

**访问入口：** `http://mail.outbound.test/`  
**SSH：** `mail.outbound.test:22`

请将靶机 IP 映射到 `mail.outbound.test`。初始 Webmail 账号为 `tyler`，密码为 `LhKL1o9Nm3X2`。

~~~quiz
title: 获取邮件服务的内部审计 Flag
kind: flag
prompt: |
  提交 邮件服务中保存的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 获取 Jacob 邮箱迁移记录中的 Flag
kind: flag
prompt: |
  提交 Jacob 邮箱中迁移审计邮件正文保存的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~

~~~quiz
title: 获取 Jacob Linux 用户的 Flag
kind: flag
prompt: |
  提交 Jacob Linux 用户权限范围内的完整 Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~

~~~quiz
title: 获取系统 Root Flag
kind: flag
prompt: |
  提交只有系统最高权限才能读取的完整 Flag。
answer: "TTP{r6336uwggg6ciwgr}"
match: trim
~~~
