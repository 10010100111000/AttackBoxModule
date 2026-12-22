---
category: Web Security
tags:
  - NoSQLi
  - Authentication Bypass
summary: Shoppy 的公开页面仍停留在 Beta 预告阶段，内部管理后台则保留着员工检索与数据导出功能。检查后台认证和用户查询流程，找出其中的安全问题。
level: easy
lab: shoppy
---

Shoppy 的 Beta 页面仍在等待正式上线，管理团队已经开始使用内部后台查看产品目录和员工账户。上线前的安全检查需要确认后台登录和员工检索功能是否会暴露不应公开的数据。

请从公开站点开始检查，评估管理入口的认证逻辑与员工检索功能，并取得导出记录中的内部验证标记。

~~~quiz
title: 管理员登录页面
kind: question
prompt: |
  管理后台使用哪个路径进行身份认证？请提交以斜杠开头的路径。
answer: "/login"
match: trim
hint: |
  公开首页没有登录入口。检查常见管理路径及其响应。
~~~

~~~quiz
title: 员工账户导出记录
kind: flag
prompt: |
  提交从员工账户导出记录中取得的完整 Flag。
answer: "TTP{shoppy_web_4f8a2c91}"
match: trim
hint: |
  对比普通用户检索与异常查询返回的数据范围，并检查生成的导出文件。
~~~
