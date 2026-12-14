---
category: Web Security
tags:
  - Web Cache Poisoning
  - XSS
summary: "Caption Networks 的防火墙清单一直由主管定期复核。一次看似普通的维护请求，可能让不同访问者看到完全不同的内容。"
level: hard
lab: caption
---

# Firewall Review

Caption Networks 为分布在不同地区的客户维护防火墙和路由设备。运营团队会定期检查设备清单，并将审计结果保存在主管可访问的业务记录中。

请从公开的客户门户开始，完成一次独立的安全审查，并提交主管审计记录中的证明。

**访问入口：**
- Caption Portal：`http://<靶机IP>:80/`。如收到重定向，请根据 `Location` 响应头识别并解析目标主机名。
- GitBucket：`http://<靶机IP>:8080/`

~~~quiz
title: 获取网络主管审计记录中的 Flag
kind: flag
prompt: |
  提交 Caption Networks 网络主管审计记录中保存的完整 Flag。
answer: "TTP{m4k7q2v6c3x5b7nd}"
match: trim
~~~
