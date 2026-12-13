---
category: Linux Privilege Escalation
tags:
  - Sudo
summary: 网络资产管理平台和内部运维应用共享一台主机，请核对不同职责的账户权限。
level: medium
lab: openadmin
---

运维团队使用 OpenNetAdmin 维护网络设备，主机上还有其他内部管理业务。请从公开页面和正常操作开始，核对业务服务、普通系统账户和系统管理员之间的权限边界。

本题包含主机普通用户和系统管理员两个目标。

~~~quiz
title: 资产管理服务器的普通用户
kind: flag
prompt: |
  请提交 OpenAdmin 主机上普通用户持有的完整 User Flag。
answer: "TTP{m4wmvwiyzucaj6ip}"
match: trim
hint: 先了解实际组件和公开功能，再检查不同业务的访问条件。
~~~

~~~quiz
title: 资产管理服务器的管理员
kind: flag
prompt: |
  请提交 OpenAdmin 主机系统管理员持有的完整 Root Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: 检查普通用户参与系统维护时被授予的权限。
~~~
