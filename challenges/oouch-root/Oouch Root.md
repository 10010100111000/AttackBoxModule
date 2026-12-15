---
category: Linux Privilege Escalation
tags:
  - SSH
  - uWSGI
  - D-Bus
  - Command Injection
summary: Oouch 的应用进程通过本地 IPC 调用特权服务。检查 Unix 身份、Socket 权限与 D-Bus 服务之间的信任边界。
level: hard
lab: oouch
---

# Oouch Root

Oouch 将 Web 应用、SSH 服务和系统管理组件部署在同一目标环境中。请从公开服务开始，独立调查主机上的账户、应用进程和本地 IPC 权限，判断低权限用户能否影响特权服务的执行行为。

**Web 入口：** http://<靶机IP>:5000/

从全新靶机的公开 Web 入口开始，重新完成身份关联、OAuth 授权和 SSH 凭据获取；随后通过靶机 IP 的 TCP/22 登录 qtc，再调查本地权限边界。内部 SSH 与 uWSGI Socket 均需在取得普通用户访问后自行发现。本题不依赖其他 Challenge 的完成记录或预先取得的会话，最终只提交目标容器内的 Root Flag，不涉及 Worker 宿主机提权。

~~~quiz
title: 确认内部 SSH 服务端口
kind: question
prompt: |
  qtc 连接本地 qtc-app 账户时，内部 SSH 服务监听的回环端口是多少？
answer: "2222"
match: trim
hint: |
  取得普通 SSH 登录后，检查本机监听地址。区分绑定到所有接口的 SSH 服务与仅绑定在 127.0.0.1 的内部服务。
~~~

~~~quiz
title: 定位 uWSGI Unix Socket
kind: question
prompt: |
  Flask 应用的 uWSGI Worker 使用哪个 Unix Socket 接收本地请求？提交完整路径。
answer: "/tmp/uwsgi.socket"
match: trim
hint: |
  枚举本机 Unix Socket，观察 Nginx/uWSGI 之间使用的套接字路径；再检查该 Socket 的属主、属组和权限，确认当前 qtc-app 是否也能向它发送请求。
~~~

~~~quiz
title: 识别 D-Bus 服务名称
kind: question
prompt: |
  Oouch 特权 D-Bus 服务注册的 well-known bus name 是什么？
answer: "htb.oouch.Block"
match: trim
hint: |
  枚举系统总线当前注册的服务，或检查可读取的 D-Bus 服务定义。区分 well-known bus name、object path 和 interface；三者不是同一个字段。
~~~

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  取得目标容器内 root 权限后，提交 /root/root.txt 中的完整 Root Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
hint: |
  沿着 qtc → qtc-app → uWSGI → www-data → D-Bus 的身份边界检查。重点关注特权服务如何处理来自应用请求的字符串，以及它最终调用外部命令的方式。
~~~
