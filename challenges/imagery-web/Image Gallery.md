---
category: Web Security
tags:
  - XSS
  - Path Traversal
  - Command Injection
summary: 调查图片图库的报告审核、管理日志与图片处理流程，取得本机普通用户权限。
level: medium
lab: imagery
---

# Image Gallery

这是一款供用户上传、整理和分享图片的图库服务。用户可以建立账户、管理自己的图片，并向维护团队提交问题报告。管理员会定期审核这些报告。

**连接方式：** 将靶机 IP 与主机名 `imagery.lab` 写入本地 hosts 文件，然后访问 `http://imagery.lab:8000`。后续 SSH 连接也使用相同主机名。

**目标：** 从公开网站开始，像普通用户一样探索业务功能，调查应用中的信任边界，最终取得本机普通用户的 User Flag。网站包含正常的注册、登录、图片上传、图库管理和图片转换功能，不要假设每个功能都只是漏洞入口。

~~~quiz
title: User Flag
kind: flag
prompt: |
  完成从 Web 应用到本机普通用户的攻击路径，提交完整的 User Flag。
answer: "TTP{f46lfaxuu6ixli6d}"
match: trim
~~~
