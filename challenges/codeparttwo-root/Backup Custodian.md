---
category: Linux Privilege Escalation
tags:
  - Sudo
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "负责备份的账户可以调用一项高权限维护工具，而最终审计证明被保存在它原本无权访问的位置。"
level: easy
lab: codeparttwo
---

# Backup Custodian

CodePartTwo 主机设有独立的维护流程，用于保护重要文件。维护账户可以请求执行高权限备份操作，但系统管理员认为，受保护的数据仍然不会被它直接读取。

请从公开服务开始完成整条评估路径，跨越本地账户边界，最后从管理员保护的数据中取回证明。

~~~quiz
title: 获取 CodePartTwo 在线执行服务的 Flag
kind: flag
prompt: |
  提交运行 CodePartTwo 在线 JavaScript 代码的服务账户所持有的完整 Flag。
answer: "TTP{cxcqrb24cfk4jikh}"
match: trim
~~~

~~~quiz
title: 获取 CodePartTwo 普通系统用户的 Flag
kind: flag
prompt: |
  提交 CodePartTwo 主机普通系统用户所持有的完整 Flag。
answer: "TTP{yjrylkugtt6nbb7o}"
match: trim
~~~

~~~quiz
title: 获取 CodePartTwo 系统管理员的 Flag
kind: flag
prompt: |
  提交 CodePartTwo 主机系统管理员保护的数据中所含的完整 Flag。
answer: "TTP{adkhtqmgy7bfo3v7}"
match: trim
~~~
