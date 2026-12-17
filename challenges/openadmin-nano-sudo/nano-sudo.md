---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
  - Command Injection
  - Credential Reuse
  - Password Cracking
summary: 主机维护账户获准以管理员身份运行文本编辑器。检查这项授权是否真正限制了编辑器的执行能力。
level: easy
lab: openadmin
---

# Restricted Editor

这台主机的维护账户拥有一项免密系统维护授权。检查授权命令及其运行环境，判断交互式工具是否会突破账户权限边界，最终取得目标系统的 root 权限。

~~~quiz
title: 获取普通系统用户 Flag
kind: flag
prompt: |
  提交通过应用访问与凭据恢复取得的普通系统用户完整 Flag。
answer: "TTP{m4wmvwiyzucaj6ip}"
match: trim
hint: |
  确认从 Web 服务取得的账户凭据是否会在其他服务上复用，并通过实际登录验证对应的系统身份。
~~~

~~~quiz
title: 获取 root Flag
kind: flag
prompt: |
  从公开入口独立完成必要的前置路径，利用系统维护授权取得 root 权限并提交 Root Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: |
  取得具有维护授权的账户后，检查完整 sudo 授权命令与工具的交互能力，尤其是它是否能够启动其他程序或访问授权范围之外的文件。
~~~
