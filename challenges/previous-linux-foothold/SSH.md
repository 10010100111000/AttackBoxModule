---
category: Linux Fundamentals
tags:
  - Credential Recovery
  - SSH
summary: PreviousJS 的开发者账户同时维护应用主机。检查公开应用暴露的信息是否也能用于主机身份验证。
level: medium
lab: previous
---

# Developer Account

PreviousJS 服务由 Linux 主机上的开发者账户维护。请从公开网站开始，独立调查文档门户和示例下载功能，确认应用配置是否暴露了可用于主机登录的凭据。

**访问入口：** http://previous.test/

将 `previous.test` 解析到靶机 IP。目标提供 HTTP/80 和 SSH/22。本题不依赖 Docs Access 或 Download Challenge 的完成记录；需要从公开入口重新完成必要的前置调查，再通过 SSH 登录 Jeremy，只提交 User Flag。

~~~quiz
title: 获取 Linux 普通用户的 Flag
kind: flag
prompt: |
  恢复有效主机凭据，通过 SSH 登录 Jeremy 并提交 User Flag。
answer: "TTP{ybwoppvfwgcv5ey3}"
match: trim
hint: |
  下载接口可以读取应用目录之外的文件。除了独立 Flag 文件，还要检查编译后的 NextAuth handler；关注 Credentials provider 的账户验证和密码回退逻辑，并验证发现的凭据能否用于 SSH。
~~~
