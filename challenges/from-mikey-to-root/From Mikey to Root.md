---
category: Linux Privilege Escalation
tags:
  - SSTI
  - Insecure Deserialization
  - SSH
  - GPG
summary: "社区成员在前台互动，平台团队在后台维护服务。"
level: medium
lab: hacknet
---

# 社区运维

HackNet 的成员可以发布动态、浏览其他人的主页，也可以给感兴趣的帖子点赞。

访问入口为 `http://hacknet.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 社区网站
kind: flag
prompt: |
  提交社区网站对应的完整 Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how the application handles member-provided content.
~~~

~~~quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户对应的完整 Flag。
answer: "TTP{m7x4q2k6v5n3p7ra}"
match: trim
hint: After establishing application access, examine the relationship between account records and normal host identities.
~~~

~~~quiz
title: 网站服务账户
kind: flag
prompt: |
  提交网站服务账户对应的完整 Flag。
answer: "TTP{bd5arylrndjvuvj2}"
match: trim
hint: Focus on the Web process identity and the local resources available to that service.
~~~

~~~quiz
title: 历史备份
kind: flag
prompt: |
  提交历史备份对应的完整 Flag。
answer: "TTP{aoj3hggcpgi4p5r6}"
match: trim
hint: Review how historical backups are protected and restored, including the role of encryption material.
~~~

~~~quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员对应的完整 Flag。
answer: "TTP{r5n2k7v4m6q3xapb}"
match: trim
hint: Finish by examining the trust boundaries around privileged services and their configuration.
~~~
