---
category: Linux Fundamentals
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
summary: "应用中的账户记录与主机本地账户之间，似乎存在不该出现的关联。"
lab: codeparttwo
---

# Local Account

CodePartTwo 会在本地数据存储中保存用户账户和代码片段。应用团队授权你检查这些数据的保护情况，并验证恢复出的账户凭据是否只能用于网站，还是也能访问主机上的其他服务。

从公开在线服务开始，先检查应用如何保存账户资料，再验证恢复出的凭据是否也能通过 SSH 访问主机。此题包含应用执行阶段与本地账户阶段，不要求先完成另一道 Challenge。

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
