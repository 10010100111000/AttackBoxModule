---
category: Linux Fundamentals
tags:
  - LFI
  - SSH
summary: 宣传网站承载公开业务内容，站点服务与主机账户之间是否保持了应有的隔离？
level: medium
lab: trick
---

Trick 通过宣传网站发布业务资讯。请核对站点功能与主机个人账户的权限划分，提交普通系统用户的 Flag。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: 观察正常页面内容的加载方式，以及站点服务的访问范围。
```
