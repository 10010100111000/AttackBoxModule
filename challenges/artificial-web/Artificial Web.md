---
category: Web Security
tags:
  - Deserialization
summary: "开发者上传了一个训练好的模型，准备在浏览器里试跑一次预测。"
level: easy
lab: artificial
---

# 模型测试

在 Artificial，开发者可以上传训练好的模型，在网页上运行预测。登录后，每个人的面板里只列出自己上传的模型。

访问入口为 `http://artificial.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 模型平台的会话配置
kind: flag
prompt: |
  提交模型平台登录会话配置中的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: |
  这里要求的是会话配置对应的 Flag，不要提交浏览器中的会话值。
```

```quiz
title: 最终提交 · 模型审核账户
kind: flag
prompt: |
  请核对应用数据库中的模型审核账户记录，提交其中的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: |
  模型的提交者和负责审核模型的账户承担不同职责。
```
