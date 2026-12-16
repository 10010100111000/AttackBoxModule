---
category: Linux Privilege Escalation
tags:
  - XXE
  - Credential Reuse
  - SSH
  - Sudo
summary: 漏洞报告门户会解析外部提交的 XML，主机还保留着一项票据审核工具。请检查两处输入处理与权限边界。
level: easy
lab: bountyhunter
---

Bounty Hunters 是一支安全研究团队，最近上线了一个漏洞悬赏门户。网站还挂着 Beta 标记，团队已经迫不及待地邀请外部研究人员提交报告。

你收到了一封邀请邮件，内容只有一句话：

“欢迎帮我们测试新门户。奖励？等系统稳定了再说。”

看来，这家公司对测试人员倒是挺大方的，至少在承诺方面。

本题从全新靶机实例开始，完成报告处理、普通 Linux 账户访问和系统权限审查。两个 Flag 都在同一台目标主机上取得。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 获取 User Flag
kind: flag
prompt: |
  提交 development 用户主目录中保存的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  观察报告提交请求中 data 参数的编码方式，再检查后台 XML 解析是否会展开外部实体。取得 PHP 配置内容后，确认其中的凭据是否也被主机账户复用。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中保存的完整 Root Flag。
answer: "TTP{bountyhunter_root_default}"
match: trim
hint: |
  取得 development 账户后，检查 sudo 授权的票据验证程序。重点比较票据编号前缀的校验方式与完整票据表达式的后续处理。
~~~
