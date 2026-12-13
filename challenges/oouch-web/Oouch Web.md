---
category: Web Security
tags:
  - CSRF
  - OAuth
summary: Oouch 的社区门户允许成员连接外部身份，管理员也会处理站内提交的消息。检查这套身份关联流程是否真的只会影响发起操作的用户。
level: hard
lab: oouch
---

# Oouch Web

Oouch Community Services 为成员提供账户管理和外部身份连接功能。站点管理员会审阅成员提交的消息，并维护一组内部资料。

从公开服务开始调查，理解普通账户与外部身份之间的关联方式。最终目标是取得管理员资料区中保存的 Flag。

两个应用分别通过 `http://<靶机IP>:5000/`（Consumer）和 `http://<靶机IP>:8000/`（Authorization）访问。

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~
