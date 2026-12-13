---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
  - SSH
  - Sudo
summary: "除了收发邮件，团队还要维护整套邮件系统。"
level: easy
lab: outbound
---

# 邮件系统维护

Outbound 的员工通过网页邮箱处理日常往来。邮件里既有同事间的工作交接，也有发给支持团队的请求。

~~~quiz
title: 邮件审计记录
kind: flag
prompt: |
  提交邮件系统内部审计记录中的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 邮箱迁移记录
kind: flag
prompt: |
  提交员工邮箱迁移记录中的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{ie36nxbueaxhz7he}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{r6336uwggg6ciwgr}"
match: trim
~~~
