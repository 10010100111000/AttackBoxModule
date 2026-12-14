---
category: Web Security
tags:
  - HTTP Request Smuggling
  - SSRF
summary: "网络运维团队将内部日志归档放在边缘代理之后。常规入口会拒绝访问，但这不代表后端服务也执行了相同的限制。"
level: hard
lab: caption
---

# H2C Tunnel

Caption Networks 的网络主管需要定期查看 SSH 网关和边缘设备的运行日志。日志归档只应通过受保护的运维界面访问，普通客户门户不会直接提供这些文件。

请检查门户与后端服务之间的访问边界，取得内部连接审计记录中的证明。

**访问入口：**
- Caption Portal：`http://<靶机IP>:80/`。如收到重定向，请根据 `Location` 响应头识别并解析目标主机名。
- GitBucket：`http://<靶机IP>:8080/`

~~~quiz
title: 获取内部连接审计日志中的 Flag
kind: flag
prompt: |
  提交 Caption Networks 内部连接审计日志中保存的完整 Flag。
answer: "TTP{r7p3d6k2x5m7c4va}"
match: trim
~~~
