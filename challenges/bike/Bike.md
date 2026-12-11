---
category: Web Security
tags:
  - SSTI
summary: 从主机服务与网站行为入手，分析 Bike 网站的安全问题。
level: easy
lab: bike
---

Bike 网站仍处于建设阶段。目标主机对外提供了多个网络服务。请从初始状态开始了解目标的服务情况，识别网站应用，分析其行为并完成挑战。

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
title: 模板与数据
kind: question
prompt: |
  正常进行服务端模板渲染时，用户提交的内容应当作为模板源码还是作为数据处理？
answer: 数据
match: trim
~~~

~~~quiz
title: Bike 服务端 Flag
kind: flag
prompt: |
  提交从目标服务中取得的完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
~~~
