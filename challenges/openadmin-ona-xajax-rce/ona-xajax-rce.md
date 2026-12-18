---
category: Web Security
tags:
  - Command Injection
  - Credential Reuse
  - SSH
summary: 网络资产平台提供设备诊断功能。检查诊断参数如何进入系统命令，以及应用凭据是否与主机账户复用。
level: easy
lab: openadmin
---

# Network Diagnostics

OpenNetAdmin 为运维人员提供网络资产管理与设备诊断功能。请检查网络资产管理平台的设备诊断功能，确认请求参数如何影响服务端执行，并调查应用凭据是否会被其他服务复用。最终取得普通 Linux 用户的访问权限。

**访问入口：** `http://<靶机 IP>/ona/`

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
