---
category: Linux Fundamentals
tags:
  - SSH
summary: Down 的服务资料与普通账户的登录信息是否妥善隔离？
level: medium
lab: down
---

Down 的运维人员需要远程维护监测服务。请评估主机账户资料的保护情况，提交普通用户的 User Flag。

~~~quiz
title: SSH User Flag
kind: flag
prompt: |
  取得普通 Linux 用户的 SSH 登录权限，从该账户目录中提交 User Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: 调查目标上真实密码管理工具使用的数据文件格式。
~~~
