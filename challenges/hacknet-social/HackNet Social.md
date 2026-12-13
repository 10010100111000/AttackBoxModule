---
category: Linux Fundamentals
tags:
  - SSTI
  - Credential Reuse
  - SSH
summary: "一条动态收到了几个赞，谁能看到这些互动？"
level: medium
lab: hacknet
---

# 成员动态

HackNet 的成员可以发布动态、浏览其他人的主页，也可以给感兴趣的帖子点赞。

~~~quiz
title: 社区成员资料
kind: flag
prompt: |
  提交社区成员账户记录中的完整 Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how member-provided content is handled.
~~~

~~~quiz
title: 最终提交 · 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户的 Flag 文件内容。
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: After understanding the application data, follow how that identity relates to the host's ordinary account access.
~~~
