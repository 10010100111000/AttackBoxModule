---
category: Linux Fundamentals
tags:
  - SQLi
  - SSH
  - Credential Reuse
summary: "一台个人云应用主机除了远程登录外还暴露了一个非传统 API 端口。枚举接口并找出其中泄露凭据的方法，取得普通用户的记录。"
level: easy
lab: pc
---

这台个人云主机对外开放了少数网络端口，其中一个非默认端口承载了内部应用接口。从基础枚举开始识别该协议及可用接口，找出获取系统账户凭据的路径，登录主机并取得普通用户的 `user.txt`。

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
title: 接口认证令牌的传输位置
kind: question
prompt: |
  调用登录接口后，服务端返回的认证令牌（`token`）位于 gRPC 响应的哪一部分？（使用规范英文术语）
answer: "trailing metadata"
match: trim
hint: |
  开启 gRPC 客户端的详细输出模式，留意响应正文之外的头部与尾部元数据。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通用户家目录下 `user.txt` 中的完整 Flag。
answer: "TTP{pc_user_4e8c1a7f}"
match: trim
hint: |
  携带登录获取的令牌访问信息查询接口，留意整数参数在后台查询中的处理方式。
~~~
