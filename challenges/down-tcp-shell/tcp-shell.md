---
category: Web Security
tags:
  - Command Injection
summary: 核对网络诊断工具能否执行超出连通性检查范围的操作。
level: medium
lab: down
---

# TCP Diagnostics

## 场景

网络监控平台还提供 TCP 端口检测功能。请检查输入验证与底层工具执行之间是否存在差异。

## 任务

取得 Web 服务账户的执行权限，提交 Web Execution Flag。

~~~quiz
title: 网络诊断服务的运行账户
kind: flag
prompt: |
  请提交运行诊断功能的 Web 服务账户持有的完整 Web Execution Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: 留意输入值验证前后是否保持相同的形式。
~~~
