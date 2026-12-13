---
category: Linux Privilege Escalation
tags:
  - SSH
  - uWSGI
  - D-Bus
  - Command Injection
summary: Oouch 的 Web 应用依赖本地服务执行部分系统操作。检查这些服务之间的权限边界，确认低权限进程是否能够影响特权操作。
level: hard
lab: oouch
---

# Oouch Root

Oouch 的成员门户需要调用本地服务处理部分请求。取得系统用户访问权限后，继续检查应用进程的运行环境及其可访问的本地接口。

调查进程间通信和特权服务的实现，寻找从普通用户权限进一步控制目标系统的途径，并取得 Root Flag。

~~~quiz
title: 获取管理员资料区的 Flag
kind: flag
prompt: |
  提交管理员资料区中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: 获取 SSH 用户目录中的 Flag
kind: flag
prompt: |
  提交 qtc 用户目录中的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: 确认内部 SSH 服务端口
kind: question
prompt: |
  qtc 连接本地 qtc-app 账户时，内部 SSH 服务监听的回环端口是多少？
answer: "2222"
match: trim
hint: |
  检查本机监听套接字，区分公开 SSH 服务与仅绑定回环地址的服务。
~~~

~~~quiz
title: 定位 uWSGI Unix Socket
kind: question
prompt: |
  Flask 应用的 uWSGI Worker 使用哪个 Unix Socket 接收本地请求？提交完整路径。
answer: "/tmp/uwsgi.socket"
match: trim
hint: |
  检查 uWSGI 配置和本地 Unix Socket 文件。
~~~

~~~quiz
title: 识别 D-Bus 服务名称
kind: question
prompt: |
  Oouch 特权 D-Bus 服务注册的 well-known bus name 是什么？
answer: "htb.oouch.Block"
match: trim
hint: |
  枚举 D-Bus 服务名称。注意区分 bus name、object path 和 interface。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标系统 Root 权限后，提交 /root/root.txt 中的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
