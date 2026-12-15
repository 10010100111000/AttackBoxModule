---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
  - Nano
  - GTFOBins
summary: 主机维护账户获准以管理员身份运行文本编辑器。检查这项授权是否真正限制了编辑器的执行能力。
level: easy
lab: openadmin
---

# Restricted Editor

OpenAdmin 主机上的维护账户可以执行一项免密系统维护操作。请从公开服务开始，独立调查应用、账户和本地权限配置，确认该授权是否会突破普通用户与系统管理员之间的权限边界。

**访问入口：** http://<靶机IP>/ona/

从全新公开入口开始，独立完成 Web 利用和凭据恢复，再通过靶机 IP 的 TCP/22 登录 SSH，切换至 Joanna 并验证 sudo nano 权限边界。本题不依赖其他 Challenge 的完成记录或预先取得的会话。Root 目标是靶机容器内 root。

~~~quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  从公开入口独立完成必要的前置路径，利用系统维护授权取得 root 权限并提交 Root Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: |
  进入 Joanna 账户后，检查 sudo -l 的完整授权命令。不要只看被允许打开的文件，还要了解 nano 本身支持哪些交互功能，以及 sudo 运行时这些功能继承的身份。
~~~
