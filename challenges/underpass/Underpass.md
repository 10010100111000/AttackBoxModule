---
category: Linux Privilege Escalation
tags:
  - SNMP
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
summary: 调查一台 Linux 主机的实际运行环境，取得普通用户权限并完成系统提权。
level: easy
lab: underpass
---

# Underpass

目标是一台负责内部业务的 Linux 主机。检查暴露的网络服务、业务系统与本地账户之间的关系，取得普通用户访问后继续审查系统授权，最终取得 root 权限。

~~~quiz
title: User Flag
kind: flag
prompt: |
  调查目标主机，取得普通 Linux 用户权限，读取该用户主目录下的 `user.txt`，提交其中的 Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 把 UDP 也纳入枚举，留意系统描述、主机名和联系人等信息，再将这些线索与公开管理页面联系起来。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在普通用户访问建立后，审查主机配置与授权，提交系统最高权限阶段的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 取得普通用户会话后检查 sudo 授权；重点理解被允许启动的终端服务端程序，以及它如何建立独立的网络会话。
~~~
