---
category: Web Security
tags:
  - JWT
summary: 季度权限复核即将结束，安全团队仍缺少一份管理审计记录。
level: medium
lab: principal
---

Principal 的员工门户已经恢复运行，但安全团队还缺少季度审计记录。请核对记录的访问范围，提交其中的 Flag。

**员工门户** http://<靶机IP>:8080/

~~~quiz
title: 获取身份安全审计记录中的 Flag
kind: flag
prompt: |
  完成对受保护审计记录的访问验证，提交其中的完整 Web Flag。
answer: "TTP{principal_jwe_plainjwt_admin_2026}"
match: trim
~~~
