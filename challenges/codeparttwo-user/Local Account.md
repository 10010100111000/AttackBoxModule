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

请从分配的靶机初始状态开始，自行侦察对外服务并识别在线代码执行应用。沿着正常业务与账户数据调查路径，恢复并验证普通 Linux 用户的访问权限。题面不预先提供域名、端口清单、SSH 服务信息或已有 Web 立足点。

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
