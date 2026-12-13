---
category: Linux Privilege Escalation
tags:
  - LFI
  - SSH
  - Sudo
summary: 网站可用性检测服务需要处理用户提交的地址。它能接触哪些主机资源？
level: medium
lab: down
---

# Down

## 场景

一家网络监控服务提供网站可用性和网络诊断功能。你只有目标主机地址，需要分析其真实服务行为、主机信息和账户权限。

## 任务

同一台靶机包含四个可单独提交的 Flag。它们对应不同的学习目标，但不采用人为解锁；按自身发现顺序完成即可。

~~~quiz
title: 网址检测服务读取的文件
kind: flag
prompt: |
  请提交网址检测服务返回的目标文件中的完整 File Read Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: 留意链接预览功能如何处理不同的正常业务输入。
~~~

~~~quiz
title: 网络诊断服务的运行账户
kind: flag
prompt: |
  请提交运行诊断功能的 Web 服务账户持有的完整 Web Execution Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: 比较页面上提供的不同功能及其实际处理结果。
~~~

~~~quiz
title: 监测服务器的普通用户
kind: flag
prompt: |
  请提交 Down 主机上普通用户个人目录中的完整 User Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: 不要将系统上的每个配置或凭据文件都当作明文。
~~~

~~~quiz
title: 监测服务器的系统管理员
kind: flag
prompt: |
  请提交 Down 主机系统管理员持有的完整 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 登录后检查当前用户被允许执行的管理命令。
~~~
