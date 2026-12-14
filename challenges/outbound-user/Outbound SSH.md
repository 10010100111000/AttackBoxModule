---
category: Linux Fundamentals
tags:
  - SSH
summary: 邮件系统中的身份信息与主机账户并非总是使用同一套凭据。
level: easy
lab: outbound
---

Outbound 的邮件服务与 Linux 主机由不同的认证流程管理。请从分配的靶机初始状态开始，自行侦察对外服务与 Webmail 入口，完成邮件应用和邮箱调查，再继续验证主机账户的访问边界。题面不预先提供域名、端口清单、SSH 服务信息或账户凭据。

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
