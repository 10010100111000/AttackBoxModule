---
summary: 通过 SSH 隧道访问仅监听本机的 ISPConfig 3.2.10p1，利用 CVE-2023-46818 的语言编辑器 PHP 代码注入取得 Root。
level: medium
lab: nocturnal
---

# 场景

你已经以 Tobias 身份登录目标。服务枚举发现一个没有对外监听的管理面板。你需要通过 SSH 本地端口转发访问它，并检查其版本和管理功能。

# 任务

使用 SSH 本地端口转发访问 ISPConfig。利用已恢复的管理员凭据登录，确认语言编辑器可用，并验证 CVE-2023-46818。最终必须通过真实 ISPConfig 语言编辑器代码注入取得 root 身份并读取 /root/root.txt。

```quiz
title: Nocturnal ISPConfig
kind: flag
prompt: 利用真实 ISPConfig 3.2.10p1 的 CVE-2023-46818 取得 Root，提交 /root/root.txt 中的 Flag。
answer: "TTP{dddddddddddddddd}"
match: trim
hint: 漏洞需要 admin 权限，且 admin_allow_langedit 必须启用；不要直接连接目标的 8080 端口。
```
