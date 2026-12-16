---
category: Linux Fundamentals
tags:
  - XXE
  - Credential Reuse
  - SSH
summary: 漏洞报告门户会解析外部提交的 XML。检查读取到的应用配置是否也影响主机账户的访问边界。
level: easy
lab: bountyhunter
---

Bounty Hunters 邀请研究人员试用新的漏洞报告门户。请从全新靶机实例开始，独立检查报告处理流程，并完成主机普通账户的访问验证。

本题只考察普通用户阶段。请从公开入口重新完成必要的 Web 调查、配置读取和凭据验证，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限；取得 development 用户访问后提交 User Flag，不要求完成 Root 阶段。

**访问入口：** `http://<靶机IP>:80/`。

~~~quiz
title: 获取 development 用户的 User Flag
kind: flag
prompt: |
  取得 development 用户的主机访问权限后，提交其主目录中保存的完整 User Flag。
answer: "TTP{bountyhunter_user_default}"
match: trim
hint: |
  观察报告表单如何提交编码后的 XML，以及后台如何解析报告内容。确认外部实体是否会被解析后，再检查应用配置中的凭据是否被 development 的 SSH 账户复用。
~~~
