---
category: Linux Fundamentals
tags:
  - SSTI
  - Credential Reuse
  - SSH
summary: 从社区应用的数据访问到初始 Linux 账户，完成普通用户阶段的验证。
level: medium
lab: hacknet
---

HackNet 的社区应用允许成员发布研究笔记、关注其他研究者并交换消息。请从公开社区业务开始，检查应用账户信息与主机访问之间的边界，完成初始 Linux 用户阶段的验证。

**访问入口：** `http://hacknet.trytopwn.test/`

在 AttackBox 的 hosts 文件中，将目标 IP 映射到 `hacknet.trytopwn.test`。

~~~quiz
title: Recover the Web assessment marker
kind: flag
prompt: |
  Submit the complete Flag associated with the Web application assessment.
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Review the public community workflows and consider how the application renders information supplied by its members.
~~~

~~~quiz
title: Retrieve the initial Linux user's Flag
kind: flag
prompt: |
  Submit the complete Flag associated with the ordinary Linux user stage.
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: Follow the identity trail from application data to the host's ordinary account boundary.
~~~
