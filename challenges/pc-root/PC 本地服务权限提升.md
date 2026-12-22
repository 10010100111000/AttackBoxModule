---
category: Linux Privilege Escalation
tags:
  - SQLi
  - SSH
  - Eval Injection
  - Credential Reuse
summary: "一台运行着非传统 RPC 服务和本地后台组件的个人云主机存在多阶段边界。从外部枚举进入系统，并排查本地服务以取得最高权限。"
level: easy
lab: pc
---

这台个人云主机除了对外暴露的应用接口外，内部还运行着供日常使用的后台服务。从基础服务枚举开始获取普通用户立足点，随后检查本机进程与仅限本地监听的端口，利用发现的缺陷取得 `root.txt`。

~~~quiz
title: 应用接口暴露的服务名称
kind: question
prompt: |
  目标主机非默认端口上的 gRPC 服务反射接口暴露了哪个业务服务名称？
answer: "SimpleApp"
match: trim
hint: |
  使用支持明文 HTTP/2 反射查询的 gRPC 客户端列出该端口上的服务。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通用户家目录下 `user.txt` 中的完整 Flag。
answer: "TTP{pc_user_4e8c1a7f}"
match: trim
hint: |
  携带登录获取的令牌访问信息查询接口，排查参数是否能直接影响后台 SQLite 查询。
~~~

~~~quiz
title: 本地下载管理服务的监听端口
kind: question
prompt: |
  进入普通用户环境后，仅在本地回环地址监听的 pyLoad Web 服务使用哪个 TCP 端口？
answer: "8000"
match: trim
hint: |
  使用 `ss` 或 `netstat` 查看主机上的监听端口，并结合进程列表核对服务归属。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 权限目录下 `root.txt` 中的完整 Flag。
answer: "TTP{pc_root_b3d9f26e}"
match: trim
hint: |
  通过 SSH 端口转发或本地访问该下载管理服务，核对当前版本对应的公开代码注入缺陷。
~~~
