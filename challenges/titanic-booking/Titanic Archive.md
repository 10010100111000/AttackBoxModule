---
category: Web Security
tags:
  - Path Traversal
summary: 一份普通的邮轮预订记录，意外关联着仅供运营人员使用的对账档案。
level: easy
lab: titanic
---

Titanic Ocean Lines 的预订平台会生成航程票据，开发团队也维护着公开的部署资料。请从这些正常业务资料入手，确认内部运营记录是否真正与公开下载服务隔离。

**访问入口：** http://titanic.htb/

~~~quiz
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  找到并读取内部预订运营档案，提交其中完整的对账 Flag。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~
