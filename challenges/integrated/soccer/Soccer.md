---
summary: 从足球社区门户发现文件管理入口，调查独立票务虚拟主机与 WebSocket 票券验证服务。
level: advanced
lab: soccer
---

# 场景

一座城市的足球社区门户正在维护赛事资讯与球票服务。公开主页只展示新闻，赛事服务还有其他入口。请从正常访问和服务枚举开始，找出不同页面之间的联系，调查系统如何检验球票，并在 Web 应用的数据访问边界中找到漏洞。

# 任务

通过真实 Web 功能取得票务系统中 player 账户的目标标记。需要提交 Web Flag；无需获取 Linux root 权限。

```quiz
title: Soccer — Ticket Office
kind: flag
prompt: |
  从足球社区门户开始调查，发现票务服务并分析其 WebSocket 票券验证流程，取得 player 账户中的目标标记。
answer: "TTP{n6x3k5v2p7q4wzya}"
match: trim
hint: 观察 HTTP 页面中的脚本、请求结构与服务端返回的差异。票务服务可能使用独立的虚拟主机或协议。
```
