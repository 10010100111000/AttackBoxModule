---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Insecure Deserialization
  - SSH
  - GPG
summary: HackNet 的社区资料、历史备份和主机账户由不同团队管理。
level: medium
lab: hacknet
---

HackNet 允许成员发布研究笔记、关注其他作者和交换消息。团队还要保存历史备份并维护服务器。

请核对社区资料和主机账户的访问范围，按下方五个目标分别提交 Flag。

~~~quiz
title: 社区网站的业务资料
kind: flag
prompt: |
  请提交 HackNet 社区网站业务资料中的完整 Web Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how the application handles member-provided content.
~~~

~~~quiz
title: 社区服务器的普通用户
kind: flag
prompt: |
  请提交 HackNet 主机上普通用户个人账户持有的完整 User Flag。
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: After establishing application access, examine the relationship between account records and normal host identities.
~~~

~~~quiz
title: 社区网站的运行账户
kind: flag
prompt: |
  请提交负责运行 HackNet 网站的服务账户持有的完整 Flag。社区业务资料中的 Web Flag 应填在单独的提交框。
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
hint: Focus on the Web process identity and the local resources available to that service.
~~~

~~~quiz
title: 社区历史备份
kind: flag
prompt: |
  请提交 HackNet 历史备份中保存的完整 Flag。
answer: "TTP{aoj3hggcpgi4p5r6}"
match: trim
hint: Review how historical backups are protected and restored, including the role of encryption material.
~~~

~~~quiz
title: 社区服务器的系统管理员
kind: flag
prompt: |
  请提交 HackNet 主机系统管理员持有的完整 Root Flag。
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
hint: Finish by examining the trust boundaries around privileged services and their configuration.
~~~
