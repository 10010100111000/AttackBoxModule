---
category: Linux Privilege Escalation
tags:
  - SSH Tunneling
  - ISPConfig
  - CVE-2023-46818
  - PHP Code Injection
summary: 主机内部运行着未直接对外开放的管理面板。检查内部服务的可达性、账户复用和管理功能的代码执行边界。
level: medium
lab: nocturnal
---

# Nocturnal ISPConfig

请从全新靶机的公开站点开始，独立重做文档越权访问、备份命令执行和普通系统用户凭据恢复。取得 Tobias 的 SSH 访问后，再检查主机内部运行的管理服务及其授权边界。

**访问入口：** http://靶机IP:80/

本题不要求先完成其他 Challenge。需要从公开入口重新取得所需凭据，通过 SSH 访问主机，并调查只能从内部访问的管理面板。最终目标是取得 root 权限并提交 Root Flag。

```quiz
title: Nocturnal ISPConfig
kind: flag
prompt: |
  利用内部 ISPConfig 管理功能中的代码注入漏洞取得 root 权限，并提交主机上的完整 Root Flag。
answer: "TTP{wargz3fx4rtsbav6}"
match: trim
hint: |
  SSH 登录后检查本机监听的服务，区分对外端口与仅绑定 loopback 的服务。确认管理面板版本、登录凭据的来源，以及语言编辑功能是否启用；再对照对应版本的官方安全公告。
```
