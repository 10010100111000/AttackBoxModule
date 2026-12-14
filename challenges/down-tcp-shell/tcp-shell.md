---
summary: 调查 TCP 诊断功能中的参数处理问题，取得 Web 服务账户执行权限。
level: medium
lab: down
---

# TCP Diagnostics

## 场景

**访问入口：** `http://<靶机IP>:80/`。

网络监控平台还提供 TCP 端口检测功能。请检查输入验证与底层工具执行之间是否存在差异。

## 任务

**访问入口：** `http://<靶机IP>:80/`。从公开 TCP 诊断页面开始。

取得 Web 服务账户的执行权限，提交 Web Execution Flag。

~~~quiz
title: Web Execution Flag
kind: flag
prompt: |
  利用 TCP 诊断工具的参数处理问题，取得应用服务账户执行阶段 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: 留意输入值验证前后是否保持相同的形式。
~~~
