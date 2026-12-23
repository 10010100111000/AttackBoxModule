---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 审计 RADIUS 客户端共享密钥与用户凭据，验证 Access-Accept/Reject 并解析认证响应属性。
tags:
  - RADIUS
  - AAA
  - Credential Auditing
  - UDP
---
# 网络接入认证服务

Northstar 的旧网络接入控制器仍使用 RADIUS 验证远程用户。演练资料给出的测试 NAS 共享密钥为 `testing123`；它用于 RADIUS 客户端与服务器之间的报文认证及 PAP 密码字段处理，并不是 `guest` 用户的登录口令。

请识别 UDP 1812 认证服务，使用给定的客户端共享密钥独立审计 `guest` 用户的常见口令候选。分别验证正确凭据、错误口令和不存在的账户，并检查 Access-Accept 返回的 Reply-Message 与其他策略属性。不要把 NAS shared secret 和用户密码混为一谈。

~~~quiz
title: RADIUS 认证端口
kind: question
prompt: RADIUS Authentication 默认使用的 UDP 端口号是什么？
answer: "1812"
hint: 区分 Authentication 与 Accounting；本练习只开放认证服务。
match: trim
~~~

~~~quiz
title: NAS 客户端共享密钥
kind: question
prompt: 演练资料提供的 RADIUS NAS 客户端共享密钥是什么？
answer: "testing123"
hint: 这是客户端与 RADIUS 服务端之间使用的 shared secret，不是 guest 的用户密码。
match: trim
~~~

~~~quiz
title: guest 用户口令
kind: question
prompt: 使用给定的 NAS shared secret 对 guest 账户进行有限口令审计后，恢复出的用户密码是什么？
answer: "password"
hint: 用 radclient 发送 User-Name 与 User-Password 属性；不要把 shared secret 填入 User-Password。
match: trim
~~~

~~~quiz
title: 错误用户口令响应
kind: question
prompt: 使用正确的客户端共享密钥，但提交错误的 guest 用户口令时，服务器返回哪种 RADIUS 响应？
answer: "Access-Reject"
hint: 客户端已被正确识别，但用户认证失败。
match: trim
~~~

~~~quiz
title: 成功认证响应
kind: question
prompt: guest 使用正确凭据通过认证时，服务器返回哪种 RADIUS 响应？
answer: "Access-Accept"
hint: 检查 radclient 输出中的响应类型。
match: trim
~~~

~~~quiz
title: 用户访问策略属性
kind: question
prompt: Access-Accept 响应中的 Filter-Id 属性值是什么？
answer: "northstar-limited"
hint: 检查响应属性，不要只读取 Reply-Message。
match: trim
~~~

~~~quiz
title: 会话超时属性
kind: question
prompt: Access-Accept 响应中的 Session-Timeout 值是多少秒？
answer: "900"
hint: Session-Timeout 是服务端返回的会话策略属性。
match: trim
~~~

~~~quiz
title: RADIUS 响应标记
kind: flag
prompt: 提交你从 RADIUS Access-Accept 的 Reply-Message 属性中取得的完整标记值。
answer: "TTP{footprinting_radius_6b20d4}"
hint: 使用正确的 NAS shared secret 与 guest 用户凭据发送认证请求，再检查 Access-Accept 属性。
match: trim
~~~
