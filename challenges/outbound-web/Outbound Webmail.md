---
category: Web Security
tags:
  - Insecure Deserialization
summary: "员工通过浏览器就能处理自己的邮件。"
level: easy
lab: outbound
---

# 网页邮箱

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
