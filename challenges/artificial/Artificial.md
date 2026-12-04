---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Service Pivot
  - Command Injection
summary: 从 Artificial 的模型平台开始，恢复系统凭据，审计本机备份服务并取得系统管理员权限。
level: easy
lab: artificial
---

# 场景

一个 AI 模型平台与内部备份服务运行在同一台 Linux 主机上。请从公开应用开始，逐步检查模型处理、应用数据、系统账户和本机备份服务之间的关系，最终取得系统管理员权限。

目标主机使用训练域名 `artificial.htb`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> artificial.htb
```

# 任务

按顺序完成六个学习目标。每个阶段对应一个独立 Flag；后续阶段建立在前序访问能力之上。

```quiz
title: 获取模型服务的会话密钥 Flag
kind: flag
prompt: |
  通过模型平台取得服务端执行能力，提交应用会话签名密钥中对应的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
```

```quiz
title: 获取应用数据库记录中的 Flag
kind: flag
prompt: |
  检查应用 SQLite 数据库中的模型审阅账户及其关联记录，提交其中对应的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
```

```quiz
title: 获取系统用户的 Flag
kind: flag
prompt: |
  恢复系统账户凭据并建立 gael 的 SSH 用户级访问，提交该阶段的完整 Flag。
answer: "TTP{u3uetsczviatmbas}"
match: trim
```

```quiz
title: 获取备份服务认证密钥中的 Flag
kind: flag
prompt: |
  检查备份服务的配置归档，提交其中真实认证密钥对应的完整 Flag。
answer: "TTP{lamlmne6tfxromsz}"
match: trim
```

```quiz
title: 获取备份快照配置中的 Flag
kind: flag
prompt: |
  使用备份服务的正常计划、快照和恢复功能，取得配置记录中的完整 Flag。
answer: "TTP{xiu4uog7m2tgwsp4}"
match: trim
```

```quiz
title: 获取系统管理员的 Flag
kind: flag
prompt: |
  利用备份服务的执行边界取得系统管理员权限，提交最终阶段的完整 Flag。
answer: "TTP{q2r5q7okmbukhbgi}"
match: trim
```
