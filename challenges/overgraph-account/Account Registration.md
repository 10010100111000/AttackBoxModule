---
category: Web Security
tags:
  - NoSQLi
summary: 新员工需要完成账户注册，并访问只对本人开放的入职消息。
level: hard
lab: overgraph
---

# 账户注册

OverGraph 为员工提供统一的图数据管理门户。请从公开公司网站开始，检查账户注册流程，并访问新账户收到的私有业务消息。

**初始访问入口：** `http://graph.trytopwn.test/`。请先将该域名映射到靶机 IP。管理门户使用独立的虚拟主机；从公开站点发现它后，还需要继续识别门户实际调用的 API 主机，才能在浏览器中完成注册流程。

~~~quiz
title: 新员工私有入职消息
kind: flag
prompt: |
  完成新员工账户注册，并从该账户的私有 Inbox 中提交完整 Flag。
answer: "TTP{a7m2k5q3p6x4v2zc}"
match: trim
hint: |
  从公开站点进入管理门户，留意页面跳转和前端请求使用的主机名。完成必要的虚拟主机发现后，再申请邮箱验证码；先观察普通错误验证码的响应，再检查验证接口对 JSON 中 code 字段数据类型的处理。
~~~
