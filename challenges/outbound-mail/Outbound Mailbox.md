---
category: Web Security
tags:
  - Insecure Deserialization
summary: "同事交接工作时，哪些资料会留在收件箱里？"
level: easy
lab: outbound
---

# 邮件往来

Outbound 的员工通过网页邮箱处理日常往来。邮件里既有同事间的工作交接，也有发给支持团队的请求。

请在 `hosts` 中将 `mail.outbound.test` 指向靶机 IP，然后打开 `http://mail.outbound.test/`。

~~~quiz
title: 邮件审计记录
kind: flag
prompt: |
  提交邮件系统内部审计记录中的完整 Flag。
answer: "TTP{4uckdd2bwoek2h67}"
match: trim
~~~

~~~quiz
title: 最终提交 · 邮箱迁移记录
kind: flag
prompt: |
  提交员工邮箱迁移记录中的完整 Flag。
answer: "TTP{ukazt5koihnwrw3v}"
match: trim
~~~
