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

**访问入口：** `http://health.test/`，HTTP 服务位于 TCP 80。

在 AttackBox 的 hosts 文件中将靶机 IP 映射到 `health.test`：

```text
TARGET_IP health.test
```

将 `TARGET_IP` 替换为当前靶机实例的 IP。无需先进行端口侦察。

~~~quiz
title: Retrieve the internal application's Flag
kind: flag
prompt: |
  提交从内部应用数据中取得的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
hint: |
  从 Webhook 的 Test 功能入手，区分 monitoredUrl 的服务器出站请求与 webhookUrl 的回调；观察重定向后的最终目标是否仍受到最初的 URL 校验。
~~~
