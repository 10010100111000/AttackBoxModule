---
summary: 从网站检测功能入手，依次调查本地文件读取、远程执行、SSH 用户权限和 root 权限。
level: medium
lab: down
---

# Down

## 场景

一家网络监控服务提供网站可用性和网络诊断功能。你只有目标主机地址，需要分析其真实服务行为、主机信息和账户权限。

## 任务

同一台靶机包含四个可单独提交的 Flag。它们对应不同的学习目标，但不采用人为解锁；按自身发现顺序完成即可。

~~~quiz
title: 文件读取 (File Read Flag)
kind: flag
prompt: |
  分析公开的 URL 检测功能，读取目标本地文件并提交对应 Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: 思考服务端执行的 URL 获取工具如何解释多个地址参数。
~~~

~~~quiz
title: Web Shell (Web Execution Flag)
kind: flag
prompt: |
  进一步调查诊断功能，在 www-data 执行身份下获取 Web 执行阶段 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: 源码中的网络诊断功能对输入参数做了哪些转换？
~~~

~~~quiz
title: SSH 用户 (User Flag)
kind: flag
prompt: |
  调查主机上的本地账户与凭据，完成普通用户 SSH 登录并提交 User Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: 不要将系统上的每个配置或凭据文件都当作明文。
~~~

~~~quiz
title: Root 提权 (Root Flag)
kind: flag
prompt: |
  继续审计已获得用户的系统授权，取得 root 权限并提交 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 登录后检查当前用户被允许执行的管理命令。
~~~
