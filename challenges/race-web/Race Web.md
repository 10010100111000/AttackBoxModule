---
category: Web Security
tags:
  - Info Disclosure
  - SSTI
summary: 从公开站点与系统信息入口开始，调查 CMS 的账户、备份和内容管理流程，最终取得 Web 服务端执行能力。
level: hard
lab: race
---

# Race Web

## 场景

一个内容管理站点同时提供公开页面、管理入口和系统信息页面。站点保留了历史备份功能与账户恢复流程。请从公开服务开始调查，理解这些功能之间的信息流与信任边界。

## 任务

调查站点暴露的信息和正常业务功能，找到进入内容管理系统的方法，并验证服务器端执行能力。取得 Web 服务端执行权限后，读取并提交 Web Flag。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  完成 Web 应用的初始访问与服务器端执行，读取目标主机上的 Web Flag 并提交。
answer: "TTP{pending_ci_release}"
match: trim
hint: 从公开系统信息入口和站点正常管理功能入手，留意备份与账户恢复之间的信息流。
~~~
