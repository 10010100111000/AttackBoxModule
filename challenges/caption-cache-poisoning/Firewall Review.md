---
category: Web Security
tags:
  - Web Cache Poisoning
  - XSS
summary: "一张客户工单交到了网络主管手中。"
level: hard
lab: caption
---

# 网络服务工单

Caption Networks 为客户维护防火墙和路由器。工程师通过工作台查看设备记录，跟进客户提交的问题。

请在 `hosts` 中将 `caption.ttp` 指向靶机 IP，然后打开 `http://caption.ttp/`。

~~~quiz
title: 主管审阅记录
kind: flag
prompt: |
  提交网络主管审阅记录中的完整 Flag。
answer: "TTP{m4k7q2v6c3x5b7nd}"
match: trim
~~~
