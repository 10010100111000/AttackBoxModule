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

从在线服务的立足点继续调查，找到对应本地账户保存的证明。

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
