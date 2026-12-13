---
category: Web Security
tags:
  - SSRF
  - Path Traversal
summary: "设备记录是运维人员日常排查问题的依据。"
level: hard
lab: caption
---

# 设备资料

Caption Networks 为客户维护防火墙和路由器。工程师通过工作台查看设备记录，跟进客户提交的问题。

请在 `hosts` 中将 `caption.ttp` 指向靶机 IP，然后打开 `http://caption.ttp/`。

~~~quiz
title: 运维账户
kind: flag
prompt: |
  提交 Caption Networks 运维账户持有的完整 Flag。
answer: "TTP{h5n2w7c4p6x3m7kd}"
match: trim
~~~
