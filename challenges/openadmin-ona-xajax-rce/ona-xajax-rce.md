---
category: Linux Basics
tags:
  - OpenNetAdmin
  - xajax
  - Command Injection
  - Credential Reuse
  - SSH
summary: 网络资产平台提供设备诊断功能。检查诊断参数如何进入系统命令，以及应用凭据是否与主机账户复用。
level: medium
lab: openadmin
---

# Network Diagnostics

OpenNetAdmin 为运维人员提供网络资产管理与设备诊断功能。请从公开站点开始，检查实际运行的组件及其诊断功能，进一步确认应用账户与 Linux 用户之间的权限边界。

**访问入口：** http://<靶机IP>/ona/

从全新的公开入口开始，不依赖其他 Challenge 的会话或已取得的权限。完成 Web 初始访问和凭据调查后，通过靶机 IP 的 TCP/22 登录普通系统用户，提交 User Flag。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  通过公开的 OpenNetAdmin 服务取得普通 Linux 用户权限，提交 User Flag。
answer: "TTP{m4wmvwiyzucaj6ip}"
match: trim
hint: |
  先确认 OpenNetAdmin 的精确版本，再检查设备诊断请求如何传递参数。取得应用执行能力后，关注真实配置文件中的数据库凭据及其是否被其他服务复用。
~~~
