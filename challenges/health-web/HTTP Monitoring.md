---
category: Web Security
tags:
  - SSRF
  - SQLi
summary: 一项看似普通的服务监控功能，可能触及主机上不该被外部访问的数据。
level: medium
lab: health
---

# HTTP Monitoring

Health Monitoring Tool 为运维人员提供 URL 检查和 Webhook 通知功能。请从公开业务入口开始，调查服务实际能够访问的数据，并取得内部应用保存的第一枚 Flag。

**访问入口：** `http://health.test/`

在 AttackBox 的 hosts 文件中添加目标映射：

```text
TARGET_IP health.test
```

将 `TARGET_IP` 替换为当前靶机实例的 IP。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
~~~
