---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 审计遗留 R-Services 的认证边界，验证基于主机信任的远程访问，并区分 RSH、Rlogin 与 Rexec 的交互行为。
tags:
  - RSH
  - Rlogin
  - Rexec
  - Remote Access
  - Trust Relationship
  - Credential Auditing
---
# 旧式远程管理信任审计

Northstar 的旧备份主机仍保留着 Berkeley R-Services。维护团队需要确认远程命令执行和交互式登录是否沿用过宽的主机信任规则，同时检查密码认证型远程执行接口是否仍然可用。

识别 RSH、Rlogin 与 Rexec，比较它们的连接和认证行为；检查 `support` 账户的远程访问边界，并确认该账户能够读取哪些备份记录。

~~~quiz
title: Rlogin 默认端口
kind: question
prompt: R-Services 中提供交互式远程登录的 Rlogin 默认使用哪个 TCP 端口？
answer: "513"
hint: 区分远程登录、远程执行和远程 Shell 三种服务。
match: trim
~~~

~~~quiz
title: Rexec 默认端口
kind: question
prompt: 使用用户名和口令认证的 Rexec 默认使用哪个 TCP 端口？
answer: "512"
hint: Rexec 与 RSH 使用不同的默认端口。
match: trim
~~~

~~~quiz
title: RSH 备份标记
kind: flag
prompt: 提交你通过 RSH 远程命令读取到的完整标记值。
answer: "TTP{footprinting_rsh_6c91e4}"
hint: RSH 不使用 SSH 的密钥认证流程。检查远端账户的主机信任配置，并确认文件权限是否允许服务读取。
match: trim
~~~
