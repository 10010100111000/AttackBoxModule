---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: 一台 Linux 主机为内部运维提供远程终端服务。请从外部信息调查开始，验证账户权限边界。
level: easy
lab: underpass
---

# Operations Terminal

目标是一台承载内部业务的 Linux 主机。请从靶机初始状态开始，调查对外提供的服务与业务账户，取得可验证的普通用户访问，然后审查该账户能够调用的系统程序，最终取得管理员权限。

~~~quiz
title: 识别授权程序
kind: question
prompt: |
  sudo 授权列表中，允许以 root 身份执行的 Mosh 服务端程序绝对路径是什么？
answer: "/usr/bin/mosh-server"
match: trim
hint: 登录目标主机后检查 sudo 允许执行的命令，留意程序的完整路径。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得系统管理员权限，读取 \`/root/root.txt\` 并提交其中的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 检查授权程序的启动参数、连接信息，以及客户端建立会话所需的数据。
~~~
