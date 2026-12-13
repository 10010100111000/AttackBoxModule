---
category: Web Security
tags:
  - SQLi
  - File Upload
summary: "新赛季开场前，球迷想确认手里的票能否入场。"
level: medium
lab: soccer
---

# 球迷票务

City League 的新赛季就要开始了。球迷可以在官网了解赛事、注册支持者账户，或查询手中球票是否有效。

访问入口为 `http://soccer.trytopwn.test:8080/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 票务账户记录
kind: flag
prompt: |
  提交票务系统数据库中账户记录里的完整 Flag。
answer: "TTP{n6x3k5v2p7q4wzya}"
match: trim
```
