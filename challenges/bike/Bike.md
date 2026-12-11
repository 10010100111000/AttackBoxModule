---
category: Web Security
tags:
  - SSTI
summary: 从目标主机的网络服务开始调查，找出 Bike 网站背后的安全问题。
level: easy
lab: bike
---

Bike 网站仍处于建设阶段。目标主机对外提供了多个网络服务。请从初始状态开始完成侦察，识别可访问的应用，分析其请求处理方式，并取得服务端保存的 Flag。

~~~quiz
title: 开放 TCP 端口数量
kind: question
prompt: |
  完成完整 TCP 端口扫描后，目标主机共有多少个开放的 TCP 端口？
answer: "2"
hint: |
  确认扫描覆盖完整 TCP 端口范围，而不只是常见端口。
match: trim
~~~

~~~quiz
title: SSH 服务端口
kind: question
prompt: |
  扫描结果中，SSH 服务监听在哪个 TCP 端口？
answer: "22"
hint: |
  将扫描结果中的服务名称与对应的 TCP 端口对应起来。
match: trim
~~~

~~~quiz
title: 获取服务端 Flag
kind: flag
prompt: |
  提交从目标服务中取得的完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
