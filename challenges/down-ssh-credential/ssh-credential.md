---
category: Linux Fundamentals
tags:
  - SSRF
  - Argument Injection
  - Password Cracking
  - SSH
summary: 网络监控主机保存着一份历史凭据数据，恢复它可能帮助确认普通用户的访问权限。
level: easy
lab: down
---

# 凭据恢复

## 场景

网络监控服务运行在 Linux 主机上。请调查主机账户及其凭据存储方式，确认普通用户的远程访问边界。

## 任务

恢复普通用户的登录凭据，通过 SSH 登录并提交该用户的访问标记。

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
