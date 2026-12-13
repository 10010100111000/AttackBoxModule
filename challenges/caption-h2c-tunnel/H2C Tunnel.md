---
category: Web Security
tags:
  - HTTP Request Smuggling
  - SSRF
summary: "工程师在内部工作台核对客户的连接记录。"
level: hard
lab: caption
---

# 内部工作台

Caption Networks 为客户维护防火墙和路由器。工程师通过工作台查看设备记录，跟进客户提交的问题。

访问入口为 `http://caption.ttp/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 内部连接日志
kind: flag
prompt: |
  提交内部连接审计日志中的完整 Flag。
answer: "TTP{r7p3d6k2x5m7c4va}"
match: trim
~~~
