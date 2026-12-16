---
category: Linux Privilege Escalation
tags:
  - Credential Reuse
  - SSH
  - SUID
summary: 客户只给了你一台服务器的地址，并表示他们的网站和主机都运行正常。至于这份保证有多可靠，还得亲自看看。
level: easy
lab: boardlight
---

客户发来一封很短的邮件：

“我们是一家网络安全公司，自己的系统当然也很安全。最近准备做一次例行检查，麻烦你帮忙确认一下。”

邮件末尾只有一个目标地址，没有账户，也没有其他说明。对方似乎觉得这已经足够了。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限，并提交完整 Root Flag。
answer: "TTP{g5lz4un5hot7pp2y}"
match: trim
~~~
