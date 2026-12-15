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

**访问入口：** http://previous.test/

将 `previous.test` 解析到靶机 IP。本题不依赖其他 Challenge 的完成记录或已有会话；只提交 Web Flag，不要求读取其他文件或进行 SSH 提权。

~~~quiz
title: 获取文档门户的 Flag
kind: flag
prompt: |
  绕过文档门户的访问限制，提交页面显示的完整 Web Flag。
answer: "TTP{gm2sdquxjthdr77i}"
match: trim
hint: |
  先对比匿名访问和正常登录后的 Docs 响应。检查 Next.js Middleware 使用的子请求标识和当前 Next.js 版本，判断授权逻辑是否可能被请求头影响。
~~~
