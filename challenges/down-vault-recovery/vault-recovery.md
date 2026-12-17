---
category: Linux Privilege Escalation
tags:
  - SSRF
  - Argument Injection
  - Password Cracking
  - SSH
  - Sudo
summary: 网络监控主机的账户权限需要重新审计，请确认当前访问边界是否符合预期。
level: easy
lab: down
---

# 权限审计

## 场景

网络监控服务所在主机需要进行一次完整安全评估。请调查其业务入口、账户凭据与系统授权配置，确认是否存在越过既定权限边界的途径。

## 任务

完成必要的安全评估，取得 root 权限并提交对应的权限标记。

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
  调查网络诊断功能，取得 Web 服务账户的执行权限并提交对应的完整 Flag。
answer: "TTP{fcrpzxqpqgvqpu33}"
match: trim
hint: |
  检查可读取的应用代码，留意页面未直接展示的功能及其参数处理方式。
~~~

~~~quiz
title: 普通用户标记
kind: flag
prompt: |
  恢复普通 Linux 用户的登录凭据，通过 SSH 登录并提交该账户个人目录中的完整 Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: |
  检查普通用户主目录中的隐藏数据目录，识别凭据文件的格式与加密方式。
~~~

~~~quiz
title: root 权限标记
kind: flag
prompt: |
  通过目标系统真实的授权配置取得 root 权限，并提交对应的完整 Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: |
  登录后确认当前账户的授权范围，以及可执行管理命令的实际权限。
~~~
