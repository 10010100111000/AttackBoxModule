---
category: Web Security
tags:
  - Path Traversal
summary: 一份内部工程记录被公开业务资料引用，运营团队需要确认两者之间的访问边界。
level: easy
lab: titanic
---

Titanic Ocean Lines 运营着一个预订服务和独立的工程工作空间。请检查普通业务流程能够访问的信息，并确认内部运营与工程资料是否受到适当保护。

**访问入口：** http://titanic.trytopwn.test/

~~~quiz
title: 船票预订运营档案
kind: flag
prompt: |
  请提交 Titanic Ocean Lines 预订运营档案中保存的完整 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 私有工程仓库
kind: flag
prompt: |
  请提交工程团队私有仓库中保存的完整 Flag。预订档案中的标记属于另一项记录。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~
