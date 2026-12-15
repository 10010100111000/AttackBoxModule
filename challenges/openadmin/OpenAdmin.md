---
category: Linux Privilege Escalation
tags:
  - OpenNetAdmin
  - Command Injection
  - Credential Reuse
  - SSH
  - Sudo
summary: 网络资产管理平台与内部运维应用共享一台主机。检查 Web 服务、系统账户和管理员权限之间的安全边界。
level: medium
lab: openadmin
---

# OpenAdmin

运维团队使用 OpenNetAdmin 管理网络资产，主机上还运行着内部管理应用。请从公开服务开始，调查应用功能、账户凭据和本地权限配置，完成普通用户与系统管理员两个目标。

**访问入口：** http://<靶机IP>/ona/

本题包含 User 和 Root 两个阶段。每个阶段都从全新的公开入口独立起步，不依赖其他 Challenge 的完成记录。Root 目标是靶机容器内 root。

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
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  从公开入口重新完成必要的前置路径，取得系统管理员权限并提交 Root Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: |
  取得普通用户后，检查本机回环地址上的内部 Web 服务与 SSH 身份切换。进入 Joanna 后，再检查 sudo 授权的程序是否具有交互式命令执行功能。
~~~
