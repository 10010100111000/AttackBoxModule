---
category: Linux Fundamentals
tags:
  - SSH
summary: 邮件系统中的身份信息与主机账户并非总是使用同一套凭据。
level: easy
lab: outbound
---

Outbound 正在核对员工邮件迁移后的资料归属。请分别提交邮件服务审计记录、Jacob 的邮箱迁移记录和普通主机用户的 Flag。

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
