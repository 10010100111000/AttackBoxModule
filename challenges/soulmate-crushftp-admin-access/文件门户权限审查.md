---
category: Web Security
tags:
  - Authentication Bypass
summary: 文件门户的管理功能需要一次权限审查。请确认普通账户能否取得受保护的管理区访问能力。
level: medium
lab: soulmate
---

# 文件门户权限审查

Soulmate 为团队提供文件协作服务。请从文件门户开始，检查管理功能的认证与授权边界，确认能否取得管理区访问能力。

**访问入口：** `http://ftp.soulmate.ttp/`。请将 `ftp.soulmate.ttp` 映射到靶机 IP。

~~~quiz
title: 文件门户管理区标记
kind: flag
prompt: |
  取得文件门户管理区访问能力后，提交其中保存的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: |
  观察普通文件访问与管理操作的认证差异，比较服务器对会话和身份信息的验证方式。
~~~
