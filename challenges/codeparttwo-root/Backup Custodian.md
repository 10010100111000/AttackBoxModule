---
category: Linux Privilege Escalation
tags:
  - Sandbox Escape
  - Sudo
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "CodePartTwo 的在线开发服务与主机维护流程共用一套运行环境，服务之间的权限边界仍需验证。"
level: easy
lab: codeparttwo
---

CodePartTwo 为开发者提供在线 JavaScript 工作区，主机还承载着相关业务数据。请从平台提供的初始目标开始完成安全评估，最终取得目标系统的 root 权限。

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
title: sudo 授权的备份工具
kind: question
prompt: |
  当前普通系统用户获准通过 sudo 执行的备份工具，其完整路径是什么？
answer: "/usr/local/bin/npbackup-cli"
match: trim
hint: |
  检查当前账户的 sudo 授权列表，确认无需额外认证即可运行的程序。
~~~

~~~quiz
title: root 用户的备份数据标记
kind: flag
prompt: |
  取得目标主机 root 权限后，提交完整 Root Flag。
answer: "TTP{adkhtqmgy7bfo3v7}"
match: trim
hint: |
  检查备份工具读取的配置及其权限边界，确认普通账户能否影响高权限备份的范围。
~~~
