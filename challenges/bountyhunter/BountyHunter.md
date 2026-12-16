---
category: Linux Privilege Escalation
tags:
  - XXE
  - Credential Reuse
  - SSH
  - Sudo
summary: Bounty Hunters 的漏洞报告门户还在试运行。团队忙着收集报告，却似乎没认真检查后台究竟会怎样处理这些内容。
level: easy
lab: bountyhunter
---

Bounty Hunters 是一支安全研究团队，最近上线了一个漏洞悬赏门户。网站还挂着 Beta 标记，团队已经迫不及待地邀请外部研究人员提交报告。

你收到了一封邀请邮件，内容只有一句话：

“欢迎帮我们测试新门户。奖励？等系统稳定了再说。”

看来，这家公司对测试人员倒是挺大方的，至少在承诺方面。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交本题对应的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  留意报告内容从浏览器提交后，后台是如何读取和处理它的。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交本题对应的完整 Root Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: |
  取得普通账户访问后，继续检查主机为日常管理工作提供了哪些授权。
~~~
