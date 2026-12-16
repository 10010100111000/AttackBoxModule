---
category: Web Security
tags:
  - Path Traversal
  - Gitea
  - SQLite
  - Authentication
summary: 一份内部工程记录被公开业务资料引用，运营团队需要确认两者之间的访问边界。
level: easy
lab: titanic
---

Titanic Ocean Lines 运营着一个预订服务和独立的工程工作空间。请检查普通业务流程能够访问的信息，并确认内部运营与工程资料是否受到适当保护。

**访问入口：** `http://<靶机 IP>:80/`

~~~quiz
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  提交预订运营档案阶段的完整 Flag。
hint: |
  预订页面生成的 JSON 票据由下载接口提供。观察下载接口如何处理客户端提供的票据标识，并结合公开部署资料确认实际归档位置。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 获取私有运维仓库的 Flag
kind: flag
prompt: |
  提交受保护工程资料阶段的完整 Flag。
hint: |
  公开的工程配置可能揭示独立服务的地址与数据存储位置。区分公开仓库和需要登录的仓库，确认身份验证后能否读取内部运维记录。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~
