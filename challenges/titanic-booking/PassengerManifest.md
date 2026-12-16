---
category: Web Security
tags:
  - Path Traversal
summary: 一份普通的邮轮预订记录，意外关联着仅供运营人员使用的对账档案。
level: easy
lab: titanic
---

Titanic Ocean Lines 的预订平台会生成航程票据，开发团队也维护着公开的部署资料。请从这些正常业务资料入手，确认内部运营记录是否真正与公开下载服务隔离。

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
