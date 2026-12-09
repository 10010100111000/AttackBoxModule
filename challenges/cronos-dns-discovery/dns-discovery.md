---
summary: 利用真实 DNS 配置错误进行区域信息枚举，发现隐藏业务资产。
level: easy
lab: cronos
---

# DNS Discovery

## 场景

你只有一台目标机器的 IP 和开放的网络服务。某些 DNS 信息可能暴露了不应公开的主机与业务记录。

## 任务

通过目标的真实 DNS 服务取得 DNS Discovery Flag。发现的域名如果不能自动解析，应配置临时 DNS 或 hosts 文件映射到目标 IP。

~~~quiz
title: DNS Discovery Flag
kind: flag
prompt: |
  调查 DNS 服务并提交其意外公开的 DNS Discovery Flag。
answer: "TTP{cctbjjzdoohnkagq}"
match: trim
hint: 首先识别目标的 DNS 区域名称，再研究区域数据暴露方式。
~~~
