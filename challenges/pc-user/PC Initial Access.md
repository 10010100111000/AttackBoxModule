---
category: Linux Fundamentals
tags:
  - SQLi
  - SSH
  - Credential Reuse
summary: "一台个人云应用主机对外开放了非默认服务端口。识别接口暴露的能力并取得普通用户访问权限，获取该用户的记录。"
level: easy
lab: pc
---

这台个人云主机除了常见的远程访问服务外，还对外运行着一套内部应用接口。从基础环境检查出发识别目标协议与接口行为，找出获取系统账户凭据的方式，并读取普通用户家目录下的 `user.txt`。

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
title: 认证令牌的传输位置
kind: question
prompt: |
  调用登录接口后，服务端返回的认证令牌位于响应的哪一部分？（使用规范英文术语）
answer: "trailing metadata"
match: trim
hint: |
  启用客户端详细输出模式，留意响应正文之外的头部与尾部元数据。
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
