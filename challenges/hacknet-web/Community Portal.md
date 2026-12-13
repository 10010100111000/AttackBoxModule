---
category: Web Security
tags:
  - SSTI
summary: "成员主页向其他人展示了哪些资料？"
level: medium
lab: hacknet
---

# 个人主页

HackNet 的成员可以发布动态、浏览其他人的主页，也可以给感兴趣的帖子点赞。

访问入口为 `http://hacknet.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 社区成员资料
kind: flag
prompt: |
  提交社区成员账户记录中的完整 Flag。
answer: "TTP{y7rlhudjleadxyfk}"
match: trim
hint: Start with the public community workflows and observe how member-provided content is handled.
~~~
