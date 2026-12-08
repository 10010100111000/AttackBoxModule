---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: The reservation team is reviewing the security of its online service and the records it manages.
level: hard
lab: yummy
---

Yummy is a restaurant reservation application with customer accounts, calendar reminders and a staff reservation dashboard.

Review the public application and the data boundaries used by its reservation workflows. Complete the web-facing review and submit the associated service-stage Flags.

**Access:** HTTP. Add yummy.trytopwn.test to your hosts file, pointing it to the target IP.

~~~quiz
title: 获取 Web Flag
kind: flag
prompt: |
  提交预订服务 Web 阶段的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
~~~

~~~quiz
title: 获取 MySQL Flag
kind: flag
prompt: |
  提交数据库服务阶段的完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
~~~
