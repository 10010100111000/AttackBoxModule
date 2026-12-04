---
category: Web Security
tags:
  - Deserialization
summary: 从一个公开的 AI 模型评估平台开始，检查模型加载与应用业务数据之间的安全边界。
level: easy
lab: artificial
---

# 场景

一个 AI 模型平台允许研究人员注册账户、上传训练好的模型并查看推理结果。近期平台正在开放新的模型评估服务，请检查上传模型和推理流程是否安全。

目标主机使用训练域名 `artificial.htb`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> artificial.htb
```

# 任务

从公开应用开始，调查模型上传、推理和应用数据。完成两个独立学习目标并提交对应 Flag。

```quiz
title: 获取模型服务的会话密钥 Flag
kind: flag
prompt: |
  通过模型平台取得服务端执行能力，提交应用会话签名密钥中对应的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
```

```quiz
title: 获取应用数据库记录中的 Flag
kind: flag
prompt: |
  检查应用 SQLite 数据库中的模型审阅账户及其关联记录，提交其中对应的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
```
