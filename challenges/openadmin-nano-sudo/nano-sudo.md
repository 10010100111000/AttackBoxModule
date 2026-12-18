---
category: Linux Privilege Escalation
tags:
  - SSH
  - Sudo
  - Credential Reuse
  - Password Cracking
summary: 主机维护账户获准以 root 身份运行文本编辑器。检查这项授权是否真正限制了编辑器的执行能力。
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
  取得维护账户访问权限后，利用 sudo 授权的编辑器完成本地权限提升，并提交 Root Flag。
answer: "TTP{5yrchfoclauxso4m}"
match: trim
hint: |
  取得维护账户访问权限后，核对 sudo 授权项与编辑器的实际运行行为，判断授权是否仅限于编辑指定文件。
~~~
