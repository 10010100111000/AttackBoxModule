---
category: Linux Privilege Escalation
tags:
  - SQLi
  - SSH
  - Eval Injection
  - Credential Reuse
summary: "一台个人云主机同时运行着对外应用接口与仅限本机的后台组件。从基础枚举获取初始立足点，并排查本地服务以取得最高权限。"
level: easy
lab: pc
---

这台主机的对外应用与内部后台各自独立运行。从基础服务枚举开始取得普通用户访问权限，随后排查本机进程与回环监听端口，找出提升至系统最高权限的途径，并读取 `root.txt`。

~~~quiz
title: 对外应用接口的业务服务名
kind: question
prompt: |
  目标主机非默认端口上的服务反射接口暴露了哪个业务服务名称？
answer: "SimpleApp"
match: trim
hint: |
  使用支持明文 HTTP/2 反射查询的 RPC 客户端列出该端口提供的服务。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通用户家目录下 `user.txt` 中的完整 Flag。
answer: "TTP{pc_user_4e8c1a7f}"
match: trim
hint: |
  携带登录获取的令牌访问信息查询接口，观察输入参数对后端查询结果的影响。
~~~

~~~quiz
title: 本地后台服务的监听端口
kind: question
prompt: |
  进入普通用户环境后，仅在本地回环地址监听的主 Web 后台服务使用哪个 TCP 端口？
answer: "8000"
match: trim
hint: |
  结合监听套接字与进程列表，核对本机高权限运行中的 Web 服务端口。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 权限目录下 `root.txt` 中的完整 Flag。
answer: "TTP{pc_root_b3d9f26e}"
match: trim
hint: |
  结合本机监听地址、进程所属用户与服务版本信息，判断它与普通用户会话之间的权限边界。
~~~
