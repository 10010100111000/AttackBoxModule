---
category: Linux Privilege Escalation
tags:
  - Command Injection
summary: "谁在维护 Caption 的日志处理服务？"
level: hard
lab: caption
---

# 日志服务

Caption Networks 为客户维护防火墙和路由器。工程师通过工作台查看设备记录，跟进客户提交的问题。

访问入口为 `http://caption.ttp/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 系统管理员
kind: flag
prompt: |
  提交 Caption Networks 系统管理员保管的完整 Flag。
answer: "TTP{q3v6b2m7r5x7c4nd}"
match: trim
~~~
