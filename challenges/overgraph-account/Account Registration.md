---
category: Web Security
tags:
  - NoSQLi
summary: 新员工需要完成账户注册，并访问只对本人开放的入职消息。
level: hard
lab: overgraph
---

# 账户注册

OverGraph 为员工提供统一的图数据管理门户。请从目标的 Web 服务开始，调查账户注册流程，并访问新账户收到的私有业务消息。

**初始访问入口：** `http://<靶机IP>:80/`。直接访问 IP 时，先检查 HTTP 响应头中的重定向信息；确认公开站点的主机名后，再按发现结果配置域名解析。

~~~quiz
title: 新员工私有入职消息
kind: flag
prompt: |
  完成新员工账户注册，并从该账户的私有 Inbox 中提交完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  不要一开始就让浏览器自动跟随 IP 请求的重定向。先检查响应头并确认公开站点域名，再通过 Host Header 枚举其他虚拟主机。进入注册流程后，使用浏览器开发者工具或代理观察验证码请求实际发往哪个主机。
~~~
