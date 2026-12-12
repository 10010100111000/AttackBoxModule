---
category: Web Security
tags:
  - SQLi
  - Code Injection
summary: 核对 Gavel 的库存浏览和竞拍规则处理权限。
level: medium
lab: gavel
---

# Gavel — Auction Rules

Gavel 的访客可以注册账户、浏览库存并参与竞拍。运营团队希望了解，普通业务操作能够接触到哪些记录和权限。

从公开站点开始调查。完成库存审计与网站运行身份两个目标。各提交框对应不同业务区域或账户身份，请按其要求提交。

```quiz
title: 获取库存业务记录的 Flag
kind: flag
prompt: |
  提交竞拍库存审计记录中的完整 Flag。
answer: "TTP{gavelasqli2m4p7x}"
match: trim
hint: 比较正常库存浏览时各项功能的业务表现。
```


```quiz
title: 获取竞拍应用服务的 Flag
kind: flag
prompt: |
  提交竞拍网站运行账户持有的完整 Flag。
answer: "TTP{gavelbweb2m4p7xy}"
match: trim
hint: 留意竞拍管理操作何时影响实际业务结果。
```
