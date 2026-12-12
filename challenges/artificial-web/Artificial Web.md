---
category: Web Security
tags:
  - Insecure Deserialization
summary: 从一个公开的 AI 模型评估平台开始，检查模型加载与应用业务数据之间的安全边界。
level: easy
lab: artificial
---

# 场景

一个 AI 模型平台允许研究人员注册账户、上传训练好的模型并查看推理结果。近期平台正在开放新的模型评估服务，请检查上传模型和推理流程是否安全。

目标主机使用训练域名 `artificial.trytopwn.test`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> artificial.trytopwn.test
```

# 任务

从公开应用开始，调查模型上传、推理和应用数据。完成两个独立学习目标并提交对应 Flag。

```quiz
title: 获取模型服务的会话密钥 Flag
kind: flag
prompt: |
  提交模型平台 Web 服务阶段对应的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: 先熟悉模型上传、推理和账户管理的正常流程，留意用户提交内容在服务端如何被处理。
```

```quiz
title: 获取应用数据库记录中的 Flag
kind: flag
prompt: |
  提交应用数据访问阶段对应的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: 从正常业务中观察应用保存的账户和模型资料，留意不同数据之间的关联。
```
