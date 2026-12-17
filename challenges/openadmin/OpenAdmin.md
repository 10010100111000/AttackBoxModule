---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Command Injection
  - Credential Reuse
  - SSH
  - Sudo
summary: 网络资产管理平台与内部运维应用共享一台主机。检查 Web 服务、系统账户和管理员权限之间的安全边界。
level: easy
lab: openadmin
---

# OpenAdmin

运维团队使用网络资产管理平台维护主机信息，服务器上还运行着一套内部管理应用。检查应用功能、账户凭据和本地权限配置之间的信任边界，最终取得目标系统的 root 权限。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  完成从公开 Web 服务到普通 Linux 用户的利用路径，提交 User Flag。
answer: "TTP{m4wmvwiyzucaj6ip}"
match: trim
hint: |
  先识别 /ona/ 中运行的真实网络资产管理组件及版本。取得 Web 服务执行能力后，检查应用自身的数据库连接配置，并确认其中的凭据是否只用于数据库。
~~~

~~~quiz
title: 获取 root Flag
kind: flag
prompt: |
  从公开入口重新完成必要的前置路径，取得系统管理员权限并提交 Root Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: |
  取得普通用户访问后，继续调查本机仅在内部开放的管理服务及账户切换条件；对高权限账户可执行的管理程序，检查其交互行为和文件访问边界。
~~~
