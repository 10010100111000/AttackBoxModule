---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
  - Password Cracking
  - SSH
  - Command Injection
summary: Artificial 团队准备向外部用户开放模型平台。对整台主机进行安全评估，检查应用与主机权限之间的安全边界。
level: easy
lab: artificial
---

Artificial 团队正在准备扩大模型平台的使用范围。研究人员已经可以通过平台提交模型并查看预测结果，团队也在使用这台主机处理日常维护工作。

负责人希望在正式开放前确认整套环境是否安全。你受邀对目标主机进行一次完整评估，从公开服务开始，最终取得主机的 root 权限。

目标主机使用训练域名 `artificial.trytopwn.test`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> artificial.trytopwn.test
```

~~~quiz
title: 模型服务会话签名密钥
kind: flag
prompt: |
  提交 Flask 用于签署用户会话的密钥前缀中包含的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: |
  模型推理功能会在服务端处理用户上传的模型。留意应用运行环境中与会话签名有关的配置。
~~~

~~~quiz
title: 模型审核账户记录
kind: flag
prompt: |
  提交 SQLite 用户表中模型审核账户用户名所包含的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: |
  留意应用如何保存用户账户，以及模型记录与账户之间的关联。
~~~

~~~quiz
title: gael 用户的 Flag
kind: flag
prompt: |
  提交 gael 用户的完整 User Flag。
answer: "TTP{u3uetsczviatmbas}"
match: trim
hint: |
  检查应用账户记录，确认恢复出的凭据能否用于目标主机上的其他访问服务。
~~~

~~~quiz
title: Backrest JWT 签名密钥
kind: flag
prompt: |
  提交 Backrest JWT 签名密钥前缀中包含的完整 Flag。
answer: "TTP{lamlmne6tfxromsz}"
match: trim
hint: |
  普通用户登录后，检查其能够读取的备份资料及其中保存的服务配置。
~~~

~~~quiz
title: 备份快照审计标记
kind: flag
prompt: |
  通过 Backrest 的备份与恢复功能取得 root 备份配置中的 audit_reference，并提交其中的完整 Flag。
answer: "TTP{xiu4uog7m2tgwsp4}"
match: trim
hint: |
  Backrest 不仅能创建备份，也提供浏览、恢复和下载功能。留意这些操作分别允许你取得什么内容。
~~~

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得目标主机 root 权限后，提交 root 用户的完整 Flag。
answer: "TTP{q2r5q7okmbukhbgi}"
match: trim
hint: |
  检查备份任务的执行身份，以及任务配置中哪些输入由用户控制。
~~~
