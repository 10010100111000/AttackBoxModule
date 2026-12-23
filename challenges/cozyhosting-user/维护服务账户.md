---
category: Linux Fundamentals
level: easy
lab: htb-cozyhosting
summary: 一项例行维护请求未能按预期完成。请检查维护流程，确认服务端实际执行的身份，并取得维护人员可用的普通系统访问权限。
tags:
  - Command Injection
  - Password Cracking
  - Credential Reuse
  - SSH
---

运维团队发现自动维护任务出现异常。请独立调查这项功能的实际行为，确认服务端执行上下文，并取得能够继续处理维护工作的普通系统账户访问权限。

~~~quiz
title: 后台维护说明中的核验标记
kind: flag
prompt: |
  进入运维工作区后，提交后台维护说明中记录的完整核验标记。
answer: "TTP{cozyweb4r7m2q5xk}"
match: trim
hint: |
  阅读维护表单上方的说明信息，留意其中的核验标记。
~~~

~~~quiz
title: 维护命令的执行账户
kind: question
prompt: |
  维护连接功能触发系统命令时，服务端进程使用的本地账户名称是什么？
answer: "app"
match: trim
hint: |
  通过命令执行结果确认当前身份，不要根据 Web 登录账户推断系统账户。
~~~

~~~quiz
title: 数据库账户哈希算法
kind: question
prompt: |
  数据库中的管理员口令哈希使用哪一种算法？
answer: "bcrypt"
match: trim
hint: |
  检查哈希格式，并用离线工具识别其算法类型。
~~~

~~~quiz
title: 主机维护账户的 User Flag
kind: flag
prompt: |
  使用恢复出的系统账户凭据建立 SSH 登录后，提交该账户主目录中的完整 User Flag。
answer: "TTP{cozyuser6p2v4n7q}"
match: trim
hint: |
  确认数据库中恢复的凭据是否也用于本地系统账户，再检查成功登录后的用户目录。
~~~
