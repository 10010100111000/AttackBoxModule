---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - SSH
  - su
  - Linux Users and Groups
summary: 竞拍服务账户可以管理拍卖规则，但远程登录策略与本地账户权限并不相同。
level: medium
lab: gavel
---

# Gavel — Auctioneer

Gavel 的竞拍管理服务使用独立的 Linux 账户和本地维护工具。请从靶机初始状态开始，检查 Web 服务与主机账户之间的权限边界，取得库存审计记录、应用服务账户和普通系统用户的 Flag。

**访问入口：** `http://<靶机 IP>:80/`。Apache 只有一个 HTTP 虚拟主机，直接通过目标 IP 访问即可，无需配置 hosts 或额外域名。

~~~quiz
title: 识别被 SSH 拒绝的账户
kind: question
prompt: |
  sshd_config 中，哪个用户名被 DenyUsers 指令明确禁止通过 SSH 登录？
answer: "auctioneer"
match: ignore-case
hint: |
  检查 SSH 服务的 DenyUsers 配置，并区分账户存在与账户允许远程登录这两件事。
~~~

~~~quiz
title: 选择本地账户切换方式
kind: question
prompt: |
  已取得 auctioneer 的口令后，在本地从 Web 服务账户切换到该用户，应使用哪个标准 Linux 命令？
answer: "su"
match: trim
hint: |
  SSH 被拒绝不代表本地账户切换也被禁止。检查系统提供的用户切换工具。
~~~

~~~quiz
title: 识别维护工具的授权组
kind: question
prompt: |
  哪个 Linux 组允许 auctioneer 使用 /usr/local/bin/gavel-util？
answer: "gavel-seller"
match: ignore-case
hint: |
  切换到 auctioneer 后检查 id 输出，并查看 gavel-util 的文件属主、属组和权限。
~~~

~~~quiz
title: 获取库存审计记录的 Flag
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: |
  从靶机初始状态开始，先完成库存审计目标。
~~~

~~~quiz
title: 获取竞拍应用服务的 Flag
kind: flag
prompt: |
  提交竞拍网站运行账户持有的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: |
  检查竞拍规则执行时的 Linux 身份，并读取该服务账户可访问的 Flag。
~~~

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交竞拍系统普通用户账户持有的完整 Flag。
answer: "TTP{gavelcusr2m4p7xy}"
match: trim
hint: |
  从 Web 服务执行上下文切换到 auctioneer，确认该用户的家目录和 Flag 文件权限。
~~~
