---
category: Web Security
tags:
  - Web Cache Poisoning
  - XSS
summary: "一张客户工单交到了网络主管手中。"
level: hard
lab: caption
---

# 工单审阅

Caption Networks 为客户维护防火墙和路由器。工程师通过工作台查看设备记录，跟进客户提交的问题。

访问入口为 `http://caption.ttp/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

~~~quiz
title: 网络主管的审计记录
kind: flag
prompt: |
  提交网络主管的审计记录中的完整 Flag。
answer: "TTP{m4k7q2v6c3x5b7nd}"
match: trim
~~~
