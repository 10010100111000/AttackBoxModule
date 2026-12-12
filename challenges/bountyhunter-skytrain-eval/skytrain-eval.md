---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: Skytrain 的票据审核员能否执行超出审核职责的操作？
level: medium
lab: bountyhunter
---

Skytrain 的工作人员用票据验证工具核对乘车凭证。公司希望确认，允许员工审核票据是否也会授予额外的主机权限。

请评估票据审核流程，提交系统管理员的 Root Flag。

~~~quiz
title: Skytrain Ticket Validation
kind: flag
prompt: |
  审计 sudo 授权的 Python 票据验证器，利用其真实表达式求值行为取得 root 权限并提交 Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: 不要只检查票据编号的格式；继续追踪验证器如何计算票据总额。
~~~
