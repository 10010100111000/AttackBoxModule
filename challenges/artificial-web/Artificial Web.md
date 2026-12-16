---
category: Web Security
tags:
  - Insecure Deserialization
summary: Artificial 团队正在开放模型评估平台，研究人员可以上传模型并查看预测结果。检查这项服务是否做好了迎接外部用户的准备。
level: easy
lab: artificial
---

Artificial 团队正在开放模型评估平台，研究人员可以注册账户、上传模型并查看预测结果。平台准备向更多外部用户开放，团队希望在上线前确认这项服务是否能够妥善处理访客提交的内容。

你受邀参与这次上线前评估。请从公开平台开始，完成本题的两个学习目标。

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
