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

Oouch 的社区门户通过本地服务处理部分用户请求，并依赖特权组件执行系统操作。应用进程与这些组件之间的通信应当受到严格限制。

从公开服务开始调查目标环境，检查本地进程通信、服务权限及参数处理方式。尝试突破应用与系统服务之间的权限边界，最终取得 Root 权限并读取 Root Flag。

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
