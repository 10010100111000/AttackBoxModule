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

Oouch 将成员门户、身份授权服务与本地系统管理组件部署在同一主机。调查应用进程与特权服务之间的身份边界，确认低权限账户能否影响系统管理操作，最终取得目标容器的 root 权限。

~~~quiz
title: 获取管理员资料 Web Flag
kind: flag
prompt: |
  提交通过账户关联流程访问受保护管理员资料后取得的完整 Web Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  关注受保护资料的访问身份，以及成员账户与外部身份关联后发生的权限变化。
~~~

~~~quiz
title: 获取普通系统用户 Flag
kind: flag
prompt: |
  提交通过授权服务取得主机访问权限后，在普通系统用户目录中读取的完整 Flag。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
hint: |
  检查授权服务向已授权客户端开放的用户资源，确认返回内容是否包含超出普通账户资料范围的身份材料。
~~~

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
  取得普通系统账户后，继续检查本地进程间通信接口及特权服务对请求内容的处理方式，尤其关注低权限进程向高权限服务传递数据时的输入验证。
~~~
