---
category: Linux Privilege Escalation
level: easy
lab: stocker
summary: "商店开发环境与主机维护账户之间的权限关系需要重新核对。检查进入主机后的本地权限配置，确认维护程序的执行边界。"
tags:
  - Sudo
  - Credential Reuse
  - SSH
---

请先将平台分配的目标 IP 映射为 `stocker.ttp`。从公开站点和开发商店开始，独立完成进入主机所需的发现与访问步骤，再检查普通账户的本地维护权限，确认系统级程序的执行边界。

~~~quiz
title: 应用使用的数据库
kind: question
prompt: |
  开发应用连接的数据库服务是什么？
answer: "MongoDB"
match: trim
hint: |
  观察登录与订单数据的存储行为，并结合应用响应中的技术线索。
~~~

~~~quiz
title: 远程主机访问协议
kind: question
prompt: |
  通过应用配置发现的本地维护账户，使用哪一种远程登录服务建立主机访问？
answer: "SSH"
match: trim
hint: |
  检查主机公开的远程管理服务，并验证凭据是否被复用。
~~~

~~~quiz
title: 普通主机用户的验证记录
kind: flag
prompt: |
  提交进入普通主机账户后取得的 User Flag。
answer: "TTP{stocker_user_6c2e9a41}"
match: trim
hint: |
  确认远程登录账户及其家目录，再检查该账户的验证记录。
~~~

~~~quiz
title: 系统维护权限标记
kind: flag
prompt: |
  提交完成系统级权限核查后取得的 Root Flag。
answer: "TTP{stocker_root_91d4b7e3}"
match: trim
hint: |
  检查当前账户允许执行的系统维护程序及其参数匹配规则。
~~~
