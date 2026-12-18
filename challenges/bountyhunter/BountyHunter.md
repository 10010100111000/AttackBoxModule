---
category: Linux Privilege Escalation
tags:
  - XXE
  - Credential Reuse
  - SSH
  - Sudo
summary: Bounty Hunters 的漏洞悬赏门户仍处于 Beta 试运行阶段，外部研究人员已获邀参与测试。
level: easy
lab: bountyhunter
---

Bounty Hunters 是一支安全研究团队，最近上线了一个漏洞悬赏门户。网站还挂着 Beta 标记，团队已经邀请外部研究人员试用。

你收到了一封邀请邮件：

“欢迎帮我们测试新门户。奖励？等系统稳定了再说。”

目标主机已纳入本次评估范围。请自行调查可访问的服务与主机配置，验证相关安全边界，并取得目标系统的 root 权限。

~~~quiz
title: 应用配置中的密码值
kind: question
prompt: |
  目标应用的 PHP 配置中，`$dbpassword` 项保存的值是什么？
answer: "m19RoAU0hP41A1sTsq6K"
match: trim
hint: |
  检查公开报告门户如何处理提交内容，并核对返回结果中是否包含应用配置数据。
~~~

~~~quiz
title: development 用户的 User Flag
kind: flag
prompt: |
  取得 development 用户主目录中保存的完整 User Flag。
answer: "TTP{scs4lty64jzakfcz}"
match: trim
hint: |
  验证发现的凭据是否能用于主机远程登录，并确认登录后的账户身份及其可访问的个人目录。
~~~

~~~quiz
title: development 获准执行的程序
kind: question
prompt: |
  development 用户获准通过 sudo 以 root 身份执行的 Python 程序完整路径是什么？
answer: "/opt/skytrain_inc/ticketValidator.py"
match: trim
hint: |
  登录普通用户后检查 sudo 授权列表，确认允许以更高权限执行的程序。
~~~

~~~quiz
title: 票据验证器使用的表达式求值函数
kind: question
prompt: |
  票据验证程序使用哪个 Python 内置函数执行输入表达式？
answer: "eval"
match: trim
hint: |
  对比程序对票据编号的前置检查与后续计算过程，留意输入内容是否被当作 Python 表达式执行。
~~~

~~~quiz
title: root 用户的系统访问标记
kind: flag
prompt: |
  取得目标系统 root 权限后，提交对应的完整系统访问标记。
answer: "TTP{mdxfvplgnsjtuob3}"
match: trim
hint: |
  检查高权限程序对输入内容的验证范围，并确认验证通过后实际执行的内容是否仍受相同约束。
~~~
