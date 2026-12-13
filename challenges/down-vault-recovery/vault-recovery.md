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
title: 监测服务器的系统管理员
kind: flag
prompt: |
  请提交 Down 主机系统管理员持有的完整 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 先用当前账户检查 sudo 权限及其认证要求。
~~~
