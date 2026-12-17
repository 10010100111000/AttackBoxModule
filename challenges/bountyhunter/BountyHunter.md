---
category: Linux Privilege Escalation
tags:
  - XXE
  - Credential Reuse
  - SSH
  - Sudo
summary: 一家安全研究团队邀请你对新上线的业务环境进行一次安全评估。
level: easy
lab: bountyhunter
---

Bounty Hunters 是一支安全研究团队，最近上线了一个漏洞悬赏门户。网站还挂着 Beta 标记，团队已经迫不及待地邀请外部研究人员提交报告。

你收到了一封邀请邮件，内容只有一句话：

“欢迎帮我们测试新门户。奖励？等系统稳定了再说。”

看来，这家公司对测试人员倒是挺大方的，至少在承诺方面。

目标主机已纳入本次评估范围。请从现有信息开始调查，了解这套服务与主机之间的信任边界。

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交 development 用户主目录中保存的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  比较报告提交内容与服务端返回结果，确认应用处理外部数据时是否暴露了不应公开的信息。再核对发现的账户信息能否用于主机访问。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: |
  取得普通用户会话后，检查该账户获准执行的高权限操作，并验证相关程序对输入内容的检查是否覆盖了后续实际处理的数据。
~~~
