---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
summary: Shared Market 的后台维护流程出现了异常，部分任务似乎以不同于日常操作的身份运行。
level: medium
lab: shared
---

最近，运维人员发现一项后台维护任务的执行结果与预期不符。你受邀检查这台主机，看看日常任务是否真的只会影响它应该影响的账户。

~~~quiz
title: 结算系统 Flag
kind: flag
prompt: |
  提交结算流程中取得的完整 Web Flag。
answer: "TTP{xn2ydwrsgbycvbcf}"
match: trim
hint: |
  检查正常购物车结算时，浏览器提交的数据如何影响服务端查询结果。
~~~

~~~quiz
title: 获取 dan_smith 用户的 User Flag
kind: flag
prompt: |
  通过定期 IPython 任务取得 dan_smith 用户的执行上下文，并提交其主目录中保存的完整 User Flag。
hint: |
  从正常结算请求中的 custom_cart Cookie 入手，恢复 james_mason 的主机凭据并通过 SSH 登录。随后观察定期任务以哪个账户启动 IPython、从哪个目录运行，以及启动时会加载哪些 profile 内容。
answer: "TTP{5aktycwuwfiycvdf}"
match: trim
~~~
