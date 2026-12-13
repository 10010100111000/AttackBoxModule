---
category: Web Security
tags:
  - SSRF
  - Command Injection
summary: "两套系统对接时，值班人员需要核实回调有没有送到。"
level: easy
lab: sau
---

# 回调记录

运维人员用这项服务接收其他系统发来的 HTTP 回调。每个收集地址都有自己的记录，方便值班人员核对请求。

访问入口为 `http://<靶机IP>:55555/`。

~~~quiz
title: 监控服务运行账户
kind: flag
prompt: |
  提交监控服务运行账户持有的完整 Flag。
answer: "TTP{o3st4smc3ylmg5la}"
match: trim
~~~
