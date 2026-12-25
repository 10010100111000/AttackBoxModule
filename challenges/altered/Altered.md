---
category: Web Security
tags:
  - Web Security
  - Authentication
  - SQLi
  - PHP Type Juggling
summary: UHC March Finals 的工作人员门户仍在运行。账户恢复和选手资料接口沿用了赛事期间的旧实现，几个看似独立的功能可能共享着同一条信任边界。
level: hard
lab: altered
---

UHC March Finals 结束后，工作人员门户一直没有下线。账户恢复流程依赖浏览器会话和请求头，选手资料接口则把客户端提交的数据带入数据库查询。

检查登录、账户恢复和选手资料功能，确认应用服务账户能够访问的内容，并提交 Web Flag。

~~~quiz
title: UHC Staff Dashboard
kind: flag
prompt: |
  取得应用服务账户能够读取的完整 Web Flag 并提交。
answer: "TTP{f6k2m8v4q9x3d7pn}"
match: trim
hint: |
  从登录与密码恢复流程开始，留意 PIN 验证的会话状态和请求头处理方式。进入选手资料页面后，再检查资料接口如何处理 JSON 输入与数据库查询。
~~~
