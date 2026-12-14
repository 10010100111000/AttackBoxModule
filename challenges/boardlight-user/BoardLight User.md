---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: 网站服务与主机账户之间的配置边界，可能暴露了可复用的身份凭据。
level: easy
lab: boardlight
---

# BoardLight User

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开网站入口开始，调查并发现 CRM 虚拟主机，完成必要的 Web 服务访问后，检查应用配置与主机账户之间的关系，取得普通 Linux 用户 `larissa` 的 SSH 访问并提交 User Flag。

**访问入口：** `http://<靶机IP>:80/`。后续发现的 CRM 虚拟主机需要自行映射到同一靶机 IP。

~~~quiz
title: 取得普通 Linux 用户的 Flag
kind: flag
prompt: |
  通过应用配置与主机账户之间的关系取得 SSH 普通用户权限，提交 larissa 主目录中的完整 User Flag。
answer: "TTP{nlth7teztkal4ney}"
match: trim
hint: 留意 Web 服务实际使用的配置文件，以及其中保存的账户信息。
~~~
