---
summary: 利用真实 DNS 配置错误进行区域信息枚举，发现隐藏业务资产。
level: easy
lab: cronos
---

# DNS Discovery

## 场景

请从全新靶机实例开始。你只有目标 IP 和开放的网络服务；某些 DNS 信息可能暴露不应公开的主机与业务记录。

## 任务

**初始入口：** 目标 IP 的 TCP/UDP 53（DNS）和 TCP/80（HTTP）。先调查目标的真实 DNS 服务，再取得 DNS Discovery Flag。发现的域名如果不能自动解析，应配置临时 DNS 或 hosts 文件映射到目标 IP。

~~~quiz
title: DNS Discovery Flag
kind: flag
prompt: |
  调查 DNS 服务并提交其意外公开的 DNS Discovery Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 先确认权威 DNS 服务器和区域名称，再验证是否能读取完整区域记录。
~~~
