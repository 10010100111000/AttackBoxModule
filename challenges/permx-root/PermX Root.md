---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 一个受信任的文件权限管理脚本，可能无法正确处理路径指向的真实文件。
level: easy
lab: permx
---

从 PermX 的公开入口开始，完成应用层访问并取得普通 Linux 用户权限。随后检查该账户被允许执行的管理脚本，理解它如何验证目标文件，以及 Linux 文件权限和符号链接的实际行为。

完成整个过程，依次提交 User Flag 和 Root Flag。

**访问入口：** http://<靶机IP>/

~~~quiz
title: 获取 PermX User Flag
kind: flag
prompt: |
  提交普通 Linux 用户账户持有的完整 User Flag。
answer: "TTP{ch4m1l0_c0nf1g_g1v35_ssh}"
match: trim
~~~

~~~quiz
title: 获取 PermX Root Flag
kind: flag
prompt: |
  提交通过真实本地权限边界取得的完整 Root Flag。
answer: "TTP{4cl_5ymb0l1c_l1nk_r00t}"
match: trim
~~~
