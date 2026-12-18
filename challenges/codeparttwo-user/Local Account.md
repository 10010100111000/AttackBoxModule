---
category: Linux Fundamentals
tags:
  - Sandbox Escape
  - Password Cracking
  - Credential Reuse
  - SSH
level: easy
summary: "应用中的账户记录与主机本地账户之间，似乎存在不该出现的关联。"
lab: codeparttwo
---

CodePartTwo 会在本地数据存储中保存用户账户和代码片段。应用团队授权你检查这些数据的保护情况，并验证恢复出的账户凭据是否只能用于网站，还是也能访问主机上的其他服务。

请从公开服务开始检查账户资料的保护方式，确认应用账户与主机本地访问权限之间是否存在关联，并取得相应的普通用户 Flag。

~~~quiz
title: 获取 CodePartTwo 在线执行服务的 Flag
kind: flag
prompt: |
  提交运行 CodePartTwo 在线 JavaScript 代码的服务账户所持有的完整 Flag。
answer: "TTP{cxcqrb24cfk4jikh}"
match: trim
~~~

~~~quiz
title: 应用保存密码时使用的哈希算法
kind: question
prompt: |
  应用注册流程使用哪种哈希算法保存用户密码摘要？
answer: "MD5"
match: trim
hint: |
  检查公开源码包中的账户注册逻辑，并与本地数据库里的密码摘要格式交叉确认。
~~~

~~~quiz
title: 获取 CodePartTwo 普通系统用户的 Flag
kind: flag
prompt: |
  提交 CodePartTwo 主机普通系统用户所持有的完整 Flag。
answer: "TTP{yjrylkugtt6nbb7o}"
match: trim
hint: |
  检查本地账户数据中的密码摘要，验证恢复出的凭据是否也能用于主机上的远程访问。
~~~
