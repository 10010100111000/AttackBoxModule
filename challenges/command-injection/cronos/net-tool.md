---
summary: 评估实际网络诊断程序如何处理请求参数并验证 Web 服务账户的权限。
level: medium
lab: cronos
---

# Net Tool

## 场景

管理员使用一个网络诊断页面测试远端主机的可达性。请观察输入参数如何进入真实操作系统命令。

## 任务

验证网络诊断程序的参数处理边界，取得运行 Web 服务的用户可读的 User Flag。

~~~quiz
title: Web Execution User Flag
kind: flag
prompt: |
  以 Web 服务账户身份访问目标中的 User Flag。
answer: "TTP{qadsvj5r3akpj4yq}"
match: trim
hint: 检查诊断工具向服务器发送的实际 HTTP 请求。
~~~
