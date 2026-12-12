---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: Down 的值班账户能否执行超出日常维护范围的操作？
level: medium
lab: down
---

Down 将部分维护职责交给普通用户。请检查这些职责对应的系统权限，提交管理员的 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  通过目标上的真实 sudo 授权获得 root 权限，提交 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 先用当前账户检查 sudo 权限及其认证要求。
~~~
