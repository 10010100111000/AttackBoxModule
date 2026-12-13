---
category: Web Security
tags:
  - Deserialization
summary: "开发者准备在 Artificial 上试跑一个新模型。"
level: easy
lab: artificial
---

# 模型测试

Artificial 让开发者在浏览器里测试模型。登录工作区后，开发者可以上传模型、运行测试并查看结果。

访问入口为 `http://artificial.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 模型服务
kind: flag
prompt: |
  提交模型服务对应的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: 先熟悉模型上传、推理和账户管理的正常流程，留意用户提交内容在服务端如何被处理。
```

```quiz
title: 最终提交 · 应用数据库
kind: flag
prompt: |
  提交应用数据库中的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: 从正常业务中观察应用保存的账户和模型资料，留意不同数据之间的关联。
```
