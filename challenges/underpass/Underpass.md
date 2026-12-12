---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - Sudo
summary: 一台内部服务主机把网络管理信息、业务账户和系统维护权限串联在同一条运维链路中。
level: easy
lab: underpass
---

# Underpass

目标是一台承载内部业务的 Linux 主机。请从靶机初始状态开始，调查它对外提供的服务，理解业务账户与系统账户之间的关系，并完成从普通用户到系统管理员的权限验证。

~~~quiz
title: 识别业务管理平台
kind: question
prompt: |
  SNMP 系统信息中的业务线索指向哪个 RADIUS 管理应用？
answer: "daloRADIUS"
match: trim
hint: 查看 UDP 管理服务返回的系统名称字段，并将线索与 HTTP 服务结合起来。
~~~

~~~quiz
title: 确认 Linux 服务账户
kind: question
prompt: |
  daloRADIUS 用户列表中，哪个账户关联着可用于 Linux 登录的凭据？
answer: "svcMosh"
match: trim
hint: 在经过认证的用户列表中，比较账户名称与凭据字段；不要把 Operator 账户和 RADIUS 用户记录混为一谈。
~~~

~~~quiz
title: 识别授权程序
kind: question
prompt: |
  sudo 授权列表中，允许以 root 身份执行的 Mosh 服务端程序绝对路径是什么？
answer: "/usr/bin/mosh-server"
match: trim
hint: 建立普通用户访问后，检查 sudo 允许执行的命令，并提交完整程序路径。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  取得普通 Linux 用户权限，读取该用户主目录中的 \`user.txt\`，提交其中的完整 Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 确认当前 SSH 会话的 Linux 用户身份，再检查该账户的主目录。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  完成系统权限审计并取得 root 权限，提交 \`/root/root.txt\` 中的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 关注 sudo 授权程序的工作方式，以及它如何建立远程终端会话。
~~~
