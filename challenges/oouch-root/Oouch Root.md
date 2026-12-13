---
category: Linux Privilege Escalation
tags:
  - SSH
  - uWSGI
  - D-Bus
  - Command Injection
summary: Oouch 的 Web 应用依赖本地服务处理部分请求。检查应用进程与特权服务之间的权限边界，判断低权限访问是否可能影响系统级操作。
level: hard
lab: oouch
---

# Oouch Root

Oouch 的社区门户依赖本地后台组件处理部分请求。应用服务与系统管理功能之间应当具有明确的权限边界，避免低权限服务影响系统级操作。

从公开入口开始评估目标环境，检查应用进程、本地服务及其权限边界，寻找取得系统最高权限的途径，并读取 Root Flag。

**入口：** `http://consumer.oouch.trytopwn.test:5000/`

将靶机 IP 添加到攻击机的 hosts 文件，使两个应用域名都解析到目标：

```text
<TARGET_IP> consumer.oouch.trytopwn.test
<TARGET_IP> authorization.oouch.trytopwn.test
```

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
