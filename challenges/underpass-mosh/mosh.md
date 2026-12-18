---
category: Linux Privilege Escalation
tags:
  - SNMP
  - Password Cracking
  - Credential Reuse
  - SSH
  - Sudo
  - Mosh
summary: 调查普通用户的本地权限配置，确认 Mosh 服务端的授权边界并取得 root 权限。
level: easy
lab: underpass
---

# Underpass — Linux 权限审计

一台 Linux 主机为内部人员提供远程终端服务。运维人员希望确认相关服务与本地权限配置是否安全。

~~~quiz
title: User Flag
kind: flag
prompt: |
  提交普通 Linux 用户主目录中保存的完整 User Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: |
  从 UDP 服务枚举开始，留意系统描述与联系人信息是否暴露管理入口。进入管理界面后，检查普通用户记录中的认证属性，判断其摘要是否适合离线验证。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  在同一台目标主机中，从普通用户访问继续审查系统授权，提交系统最高权限阶段的完整 Flag。
answer: "TTP{347kuig7xm626qdx}"
match: trim
hint: 从 sudo -l 的允许命令入手，研究 Mosh 服务端如何创建独立终端会话，以及会话数据如何通过 UDP 传输。
~~~
