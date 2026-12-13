---
category: Linux Privilege Escalation
tags:
  - Cron
summary: "谁在后台维护持续运行的监控任务？"
level: medium
lab: health
---

# 监控服务维护

运维人员用 Health Monitoring Tool 检查网站是否正常。配置好 Webhook 后，每次检查的结果就会发到指定的通知地址。

~~~quiz
title: 内部应用的账户资料
kind: flag
prompt: |
  提交内部应用的用户资料中保存的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
~~~

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{pp6pe5nie54g4cpa}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{lzcdqyhcck2pynnu}"
match: trim
~~~
