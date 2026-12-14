---
category: Linux Fundamentals
tags:
  - SSH
  - Credential Reuse
summary: 从 Strutted 的公开服务开始，调查应用配置与主机账户之间的凭据关系。
level: medium
lab: strutted
---

# Strutted — SSH Foothold

Strutted 的图片服务由 Web 应用和主机账户共同维护。请从全新靶机实例的公开 Web 入口开始，完成必要的应用调查，确认服务配置与 Linux 账户之间是否存在可复用的身份凭据。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 取得 Strutted 主机普通用户的 Flag
kind: flag
prompt: |
  通过应用配置与主机账户之间的关系取得普通 Linux 用户权限，提交其主目录中的完整 Flag。
answer: "TTP{m2q7r5c4d6p3t7ab}"
match: trim
hint: 留意 Web 服务实际使用的配置文件，以及其中保存的账户信息。
~~~
