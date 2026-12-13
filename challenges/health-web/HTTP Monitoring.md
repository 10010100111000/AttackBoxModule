---
category: Web Security
tags:
  - SSRF
  - SQLi
summary: "一次网址检查结束后，团队如何收到结果？"
level: medium
lab: health
---

# 检查通知

运维人员用 Health Monitoring Tool 检查网站是否正常。配置好 Webhook 后，每次检查的结果就会发到指定的通知地址。

网站使用 HTTP，端口为 `80`。

~~~quiz
title: 内部应用的账户资料
kind: flag
prompt: |
  提交内部应用的用户资料中保存的完整 Flag。
answer: "TTP{j6jijotrg24frqx2}"
match: trim
~~~
