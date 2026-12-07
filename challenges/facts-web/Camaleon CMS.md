---
category: Web Security
tags:
  - Mass Assignment
  - Privilege Escalation
  - S3
  - MinIO
summary: 利用 Camaleon CMS 的密码更新参数处理缺陷提升账户角色，并从站点文件系统设置中发现对象存储凭据。
level: easy
lab: facts
---

Facts 是一个基于 Ruby on Rails 和 Camaleon CMS 的知识网站。普通用户可以注册、登录并维护自己的账户资料，后台还提供站点与文件存储设置。

请从公开网站开始，检查账户资料更新流程，理解用户角色如何被服务端修改，并继续检查后台配置与对象存储之间的关系。

访问入口：http://靶机IP/

~~~quiz
title: Camaleon CMS Administrator
kind: flag
prompt: |
  完成 Facts Web 应用的安全评估，取得后续系统访问所需的用户阶段 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~
