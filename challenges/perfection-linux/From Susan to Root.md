---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Password Cracking
  - SSH
  - Sudo
summary: 成绩计算服务暴露的应用执行能力，可能进一步影响本地账户和系统权限。
level: easy
lab: perfection
---

# 本地账户权限审查

Perfection Learning Services 的成绩计算应用与 Linux 主机账户共用部分维护资料。请调查应用执行上下文、凭据存储和本地权限配置，取得目标主机的 root 权限。

~~~quiz
title: 取得普通 Linux 用户的 Flag
kind: flag
prompt: |
  通过应用执行上下文读取普通 Linux 用户主目录中的完整 User Flag。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
hint: |
  检查成绩计算表单中类别字段的处理方式，确认模板执行上下文。取得应用执行能力后，调查本地凭据存储，留意日志中的密码摘要格式和密码生成规则。
~~~

~~~quiz
title: 取得 root 用户的 Flag
kind: flag
prompt: |
  恢复本地账户的 SSH 登录凭据，检查其 sudo 权限并取得完整 Root Flag。
answer: "TTP{c5r7h2m4w6k3nqpa}"
match: trim
hint: |
  检查本地邮件中有关凭据生成方式的说明，再对照迁移目录中的 SQLite 用户记录。恢复密码并通过 SSH 验证身份后，检查 sudo 权限是否超出该账户的实际工作需要。
~~~
