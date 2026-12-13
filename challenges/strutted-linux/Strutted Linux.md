---
category: Linux Privilege Escalation
tags:
  - Sudo
  - SSH
  - Linux Privesc
summary: "设计团队每天都要分享预览图，维护人员还要照看存放这些图片的服务器。"
level: medium
lab: strutted
---

# 图片服务维护

设计师把产品预览图上传到 Strutted，就能看到图片和分享按钮。把链接发给同事，对方也能查看这张图。

~~~quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
~~~

~~~quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{n4v6s2h5k7c3p6rd}"
match: trim
~~~
