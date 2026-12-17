---
category: Linux Privilege Escalation
tags:
  - SSRF
  - Argument Injection
  - Password Cracking
  - SSH
  - Sudo
summary: 一套网络监控服务对外提供站点检测与网络诊断功能。请评估其业务入口和主机安全边界。
level: easy
lab: down
---

# Down

## 场景

一家网络监控服务为客户提供站点状态检查和网络诊断。请从目标主机开始调查其对外业务，并评估相关主机的安全边界。

## 任务

完成对目标服务和主机的安全评估，最终取得目标系统的最高权限。

~~~quiz
title: 文件读取标记
kind: flag
prompt: |
  利用站点检测功能读取目标本地资源，并提交取得的完整 Flag。
answer: "TTP{ucbewcjjwwqxedu3}"
match: trim
hint: |
  留意链接检测功能如何处理输入，以及返回内容是否包含正常页面之外的信息。
~~~

~~~quiz
title: Web 执行标记
kind: flag
prompt: |
  进一步调查网络诊断功能，取得 Web 服务账户的执行权限并提交对应的完整 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: |
  检查可读取的应用代码，留意页面未直接展示的功能及其参数处理方式。
~~~

~~~quiz
title: 普通用户标记
kind: flag
prompt: |
  通过 SSH 登录目标普通用户账户，并提交该账户个人目录中的完整 Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: |
  检查主机上的隐藏用户数据目录，判断其中的凭据文件是否经过加密以及如何恢复。
~~~

~~~quiz
title: root 权限标记
kind: flag
prompt: |
  取得目标系统 root 权限，并提交对应的完整 Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: |
  登录后确认当前账户的授权范围，以及可执行管理命令的实际权限。
~~~
