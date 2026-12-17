---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: 一份本地账户迁移记录，可能隐藏着继续深入主机所需的线索。
level: easy
lab: perfection
---

# 从 Susan 到 Root

Perfection Learning Services 的 Web 应用与 Linux 主机使用不同的账户和权限体系。请调查成绩计算功能、应用凭据和本地账户权限，取得普通用户访问权限并进一步提升至 root。

~~~quiz
title: 普通 Linux 用户的 Flag
kind: flag
prompt: |
  通过应用漏洞恢复 Susan 的 SSH 登录凭据，取得该账户访问权限并提交 User Flag。
answer: "TTP{p4n6d2f7k3m5qvta}"
match: trim
hint: |
  检查成绩计算表单中类别字段的处理方式，确认模板执行上下文。取得应用执行能力后，调查 Susan 的本地凭据存储，注意日志中的密码摘要格式和密码生成规则。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  使用 Susan 的 SSH 身份检查本地权限配置，取得 root 权限并提交 Root Flag。
answer: "TTP{c5r7h2m4w6k3nqpa}"
match: trim
hint: |
  登录 Susan 后，检查本地邮件中有关凭据生成方式的说明，再对照迁移目录中的 SQLite 用户记录。恢复密码并通过 SSH 验证身份后，检查 sudo -l，确认该账户是否拥有不必要的完整 root 权限。
~~~
