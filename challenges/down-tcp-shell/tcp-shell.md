---
category: Web Security
tags:
  - SSRF
  - Argument Injection
summary: 网络监控平台提供 TCP 连通性检查，运营团队希望确认这项功能是否始终按预期工作。
level: easy
lab: down
---

# TCP 诊断

## 场景

**访问入口：** `http://<靶机IP>:80/`

网络监控平台还提供 TCP 连通性检查。请从公开站点开始，评估该功能对用户输入的处理方式及其执行边界。

## 任务

取得 Web 服务账户的执行权限，并提交对应的 Web 执行标记。

~~~quiz
title: 文件读取标记
kind: flag
prompt: |
  调查站点检测功能，读取目标本地资源并提交取得的完整 Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: |
  留意链接检测功能如何处理输入，以及返回内容是否包含正常页面之外的信息。
~~~

~~~quiz
title: Web 执行标记
kind: flag
prompt: |
  利用 TCP 诊断功能取得 Web 服务账户的执行权限，并提交对应的完整 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: |
  比较输入字段经过前端验证与服务器端处理后的实际差异。
~~~
