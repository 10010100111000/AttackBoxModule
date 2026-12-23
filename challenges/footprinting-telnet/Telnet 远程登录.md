---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 使用 Telnet 客户端连接遗留远程终端并读取维护记录。
tags:
  - Telnet
  - Remote Access
---
# 远程终端连接

Northstar 的旧维护主机仍开放 Telnet 远程终端，服务监听 TCP 23。使用维护账户 `pi`（密码：`1234567`）连接主机，进入终端后读取 `telnet-note.txt`，提交其中的 Flag。

~~~quiz
title: Telnet 维护标记
kind: flag
prompt: 提交你通过 Telnet 远程终端读取的完整标记值。
answer: "TTP{footprinting_telnet_4f82b9}"
hint: 使用 Telnet 客户端连接 TCP 23 端口，登录后执行文件读取命令。
match: trim
~~~
