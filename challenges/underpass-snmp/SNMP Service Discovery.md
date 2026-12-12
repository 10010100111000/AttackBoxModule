---
category: Linux Fundamentals
tags:
  - Password Cracking
  - SSH
summary: 一台内部服务主机公开了可读取的网络管理信息。请追踪这些信息与业务账户之间的联系。
level: easy
lab: underpass
---

# SNMP Service Discovery

目标是一台提供内部业务服务的 Linux 主机。请从网络服务调查开始，识别管理信息中暴露的业务线索，确认业务账户与主机登录身份之间的关系，并取得普通用户访问。

~~~quiz
title: 识别业务管理平台
kind: question
prompt: |
  SNMP 系统名称字段指出目标运行哪一种 RADIUS 管理应用？
answer: "daloRADIUS"
match: trim
hint: 检查 UDP 管理服务返回的系统信息，重点留意 sysName。
~~~

~~~quiz
title: 识别主机账户
kind: question
prompt: |
  daloRADIUS 用户列表中，与目标 Linux 登录凭据对应的账户名称是什么？
answer: "svcMosh"
match: trim
hint: 对比用户列表中的账户名称与密码属性，并确认哪条记录具有可恢复的口令。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  恢复业务账户对应的 Linux 登录凭据，通过 SSH 登录目标主机，并提交该用户主目录中 \`user.txt\` 的完整 Flag。
answer: "TTP{hgbqh6etktab5ixl}"
match: trim
hint: 取得口令后，使用大小写完全一致的账户名称验证 SSH 登录。
~~~
