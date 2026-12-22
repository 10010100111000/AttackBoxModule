---
category: Linux Fundamentals
level: easy
lab: footprinting
summary: 检查一项公开的 RADIUS 认证服务，使用 RADIUS 客户端提交认证请求并分析 Access-Accept 响应属性。
tags:
  - RADIUS
  - AAA
  - Credential Auditing
---
# 网络接入认证服务

Northstar 的旧网络接入控制器仍使用 RADIUS 验证远程用户。该服务的客户端共享密钥和账户认证策略一直没有完成复核。

请识别 RADIUS 服务，检查认证请求所需的共享密钥与账户凭据，并使用 RADIUS 客户端发送认证请求。分析服务器返回的响应码和属性，确认响应中是否包含额外的运维信息。

~~~quiz
title: RADIUS 响应标记
kind: flag
prompt: 提交你从 RADIUS Access-Accept 响应属性中取得的完整标记值。
answer: "TTP{footprinting_radius_6b20d4}"
hint: RADIUS 使用 UDP；注意区分共享密钥与用户口令，并检查 Access-Accept 响应携带的 Reply-Message 属性。
match: trim
~~~
