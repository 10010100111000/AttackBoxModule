---
category: Linux Privilege Escalation
tags:
  - Command Injection
summary: 独立评估 Oouch 目标主机的安全性，确认是否能够取得系统最高权限。
level: hard
lab: oouch
---

# Oouch Root

Oouch 社区平台希望确认，其主机在遭受外部攻击时是否会进一步失守。请独立调查目标主机，尝试取得系统最高权限。

~~~quiz
title: 确认内部 SSH 服务端口
kind: question
prompt: |
  qtc 连接本地 qtc-app 账户时，内部 SSH 服务监听的回环端口是多少？
answer: "2222"
match: trim
~~~

~~~quiz
title: 定位 uWSGI Unix Socket
kind: question
prompt: |
  Flask 应用的 uWSGI Worker 使用哪个 Unix Socket 接收本地请求？提交完整路径。
answer: "/tmp/uwsgi.socket"
match: trim
~~~

~~~quiz
title: 识别 D-Bus 服务名称
kind: question
prompt: |
  Oouch 特权 D-Bus 服务注册的 well-known bus name 是什么？
answer: "htb.oouch.Block"
match: trim
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标系统 Root 权限后，提交 /root/root.txt 中的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
