---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Insecure Deserialization
summary: 已取得的用户级访问权限只覆盖了主机的一部分；请继续评估内部服务与本地权限边界。
level: easy
lab: horizontall
---

# Follow-up Assessment

上一阶段的评估已经建立了用户级访问。请在同一目标实例中继续检查内部服务与本地权限边界，并保留已有的实例状态。

完成后提交此前取得的用户级 Flag，以及本阶段要求的系统级 Flag。

~~~quiz
title: Horizontall 用户账户的 Flag
kind: flag
prompt: |
  提交上一阶段取得的完整用户级 Flag。此处答案与前一阶段相同。
answer: "TTP{o7hj2vairvcsl52q}"
match: trim
~~~

~~~quiz
title: Horizontall 系统级访问的 Flag
kind: flag
prompt: |
  提交通过本阶段主机权限评估取得的完整系统级 Flag。
answer: "TTP{ybgllcito7riarc5}"
match: trim
~~~
