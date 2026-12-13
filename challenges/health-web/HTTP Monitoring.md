---
category: Web Security
tags:
  - SSRF
  - SQLi
summary: Health 的 URL 检查会替运维人员访问目标地址；一次测试结果却包含了不属于目标站点的账户资料。
level: medium
lab: health
---

Health Monitoring Tool 为运维人员提供 URL 检查和 Webhook 通知。请以外部测试人员身份使用监控页面的检查功能，确认服务端实际能够读取哪些响应内容，并取得内部用户资料中 `description` 字段保存的完整内容。

**访问地址：** `http://health.test/`

在 AttackBox 的 hosts 文件中添加靶机映射：

```text
TARGET_IP health.test
```

~~~quiz
title: 内部用户资料的描述内容
kind: flag
prompt: |
  请提交 Health 内部用户资料中 `description` 字段保存的完整内容。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  留意 URL 检查请求由谁发起，以及检查结果是否完全来自你提交的目标站点。
~~~
