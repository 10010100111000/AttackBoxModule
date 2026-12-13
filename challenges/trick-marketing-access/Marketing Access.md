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
title: 宣传站点的主机用户
kind: flag
prompt: |
  请提交 Trick 主机上普通用户持有的完整 User Flag。
answer: "TTP{x4onlgicwazpqipo}"
match: trim
hint: 观察正常页面内容的加载方式，以及站点服务的访问范围。
```
