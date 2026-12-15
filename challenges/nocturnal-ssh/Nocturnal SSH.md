---
category: Linux Basics
tags:
  - SQLite
  - MD5
  - Credential Recovery
  - SSH
summary: 应用服务账户与主机登录账户使用不同的身份体系。检查应用数据中是否保存了可用于系统登录的凭据。
level: easy
lab: nocturnal
---

Nocturnal 的 Web 应用与 Linux 主机使用不同的账户。请从公开站点开始，独立完成文档越权访问和备份功能调查，再检查应用配置及数据库中的账户资料，验证普通系统用户的访问边界。

**访问入口：** http://靶机IP:80/

本题不依赖其他 Challenge 的会话或已取得的权限；请从全新靶机重新完成所需的 Web 前置路径，最终通过 SSH 验证普通系统用户身份。

```quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  恢复应用数据库中普通系统用户的登录凭据，通过 SSH 登录并提交该用户的完整 Flag。
answer: "TTP{azxwrmwta65iiez3}"
match: trim
hint: |
  从应用服务账户可读取的配置文件和 SQLite 数据库入手。区分数据库中的密码摘要与明文密码，再验证恢复出的凭据是否能用于 SSH 登录。
```
