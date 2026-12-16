---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: 一家安全公司的公开网站看起来平平无奇，但客户给出的检查范围不止于网页本身。
level: easy
lab: boardlight
---

客户发来的委托只有一句话：

“我们的业务系统和服务器是分开管理的，两边应该没什么关系。”

你拿到目标地址后开始检查。客户没有提供账户，也没有说明这台主机运行着什么。看来这次得自己找答案。


~~~quiz
title: larissa 的 User Flag
kind: flag
prompt: |
  通过目标主机上的账户访问取得 larissa 主目录中的完整 User Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
hint: |
  留意 Web 应用实际使用的配置文件，以及其中保存的账户信息。
~~~
