---
category: Web Security
tags:
  - Next.js
  - Authentication Bypass
summary: 开发者文档只对已登录成员开放。检查访问控制是否真正由服务端可靠执行。
level: medium
lab: previous
---

# Docs Access

PreviousJS 将开发者文档放在登录保护之后。公开首页可以正常访问，但指南和示例仅供项目成员查看。请从公开站点开始，检查文档门户的访问控制，并提交文档页面展示的 Web Flag。

**访问入口：** http://<靶机 IP>:80/

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面显示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  对比匿名访问和正常登录后的 Docs 响应。检查 Next.js Middleware 使用的子请求标识，以及当前 Next.js 版本是否存在相关的授权绕过问题。
~~~
