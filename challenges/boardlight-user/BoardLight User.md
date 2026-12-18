---
category: Linux Fundamentals
tags:
  - PHP Code Injection
  - Credential Reuse
  - SSH
summary: 一家安全公司的基础设施即将接受检查，客户给出的资料却少得可怜。
level: easy
lab: boardlight
---

客户发来的委托只有一句话：

“我们的业务系统和服务器是分开管理的，两边应该没什么关系。”

你拿到目标地址后开始检查。客户没有提供账户，也没有说明这台主机运行着什么。看来这次得自己找答案。


~~~quiz
title: CRM 服务账户 Flag
kind: flag
prompt: |
  取得 Web 应用服务账户可读取的完整 Flag。
answer: "TTP{zpiaxxbtwbg62g4g}"
match: trim
hint: |
  从目标主机的公开服务开始调查。发现 CRM 应用后，检查其后台内容管理功能如何处理页面内容。
~~~

~~~quiz
title: larissa 用户 Flag
kind: flag
prompt: |
  通过目标主机上的账户访问取得 larissa 主目录中的完整 User Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
hint: |
  在取得 Web 阶段的访问能力后，检查应用实际使用的配置与主机账户之间是否存在凭据复用。
~~~
