---
category: Linux Privilege Escalation
level: medium
lab: broscience
summary: 一台 Linux 主机定期执行证书维护任务。维护人员希望确认普通账户能否影响这些自动化任务的执行结果。
tags:
  - Command Injection
  - Cron
---

从公开站点开始，独立完成必要的 Web 与普通用户访问路径。取得 bill 的主机访问后，继续检查系统自动化维护任务、任务使用的文件以及相关数据的处理方式，最终取得 root 权限并提交 Root Flag。

~~~quiz
title: Web 服务端执行 Flag
kind: flag
prompt: |
  完成前置 Web 利用并取得服务端执行能力后，提交 Web Flag。
answer: "TTP{m7q2v5n6c4r6x7kp}"
match: trim
hint: |
  从图片资源处理和账户偏好逻辑开始调查，确认 Web 服务端执行能力。
~~~

~~~quiz
title: bill 用户 Flag
kind: flag
prompt: |
  完成数据库凭据恢复并通过 SSH 取得 bill 用户访问后，提交 User Flag。
answer: "TTP{b4n7q2v6m3r5x7kp}"
match: trim
hint: |
  确认应用的密码摘要算法与 Salt，再验证恢复出的凭据是否可用于 SSH。
~~~

~~~quiz
title: 证书有效期检查
kind: question
prompt: |
  维护脚本使用 OpenSSL 的哪个选项检查证书是否会在 24 小时内到期？
answer: "-checkend 86400"
match: trim
hint: |
  检查 root 周期性执行的脚本，留意它对证书有效期的判断，以及后续如何处理证书中的 Subject 字段。
~~~

~~~quiz
title: Root 命令执行边界
kind: question
prompt: |
  证书 Subject 中提取的 CN 最终被传入哪个 Shell 命令解释器调用？
answer: "/bin/bash -c"
match: trim
hint: |
  不要把问题归因于 OpenSSL；检查证书字段进入 Shell 之前的字符串拼接与二次解析。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限，并提交完整 Root Flag。
answer: "TTP{r7k3m6v2q5n4x7cp}"
match: trim
hint: |
  重点检查自动化任务是否把普通用户能够控制的证书内容带入后续 Shell 命令。
~~~
