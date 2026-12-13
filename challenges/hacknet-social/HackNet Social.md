---
category: Linux Fundamentals
tags:
  - SSTI
  - Credential Reuse
  - SSH
summary: 社区成员可以查看哪些资料？请同时核对普通主机用户的权限。
level: medium
lab: hacknet
---

HackNet Social 允许成员分享研究笔记、关注作者并交换消息。请检查会员资料和主机用户资料是否分别受到保护，提交 Web Flag 和 User Flag。

~~~quiz
title: 社区网站的业务资料
kind: flag
prompt: |
  请提交 HackNet 社区网站业务资料中的完整 Web Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how member-provided content is handled.
~~~
~~~quiz
title: 社区服务器的普通用户
kind: flag
prompt: |
  请提交 HackNet 主机上普通用户个人账户持有的完整 User Flag。
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: After understanding the application data, follow how that identity relates to the host's ordinary account access.
~~~


