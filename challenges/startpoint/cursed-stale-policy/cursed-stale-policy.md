---
category: Web Security
tags:
  - XSS
  - CSP
summary: 浏览器的守门人写满了规则，却没人知道自动审阅者最终看见了什么。
level: advanced
lab: cursed-stale-policy
---

CSP Analyser 是一座面向开发人员的在线安全分析台。访客可以检查浏览器策略、提交待审阅的内容，并查看分析和审阅记录。站点还会让自动化浏览器替用户完成部分检查。

**访问方式：** 启动靶机后，在浏览器打开 `http://<靶机IP>:8000/`。使用该站点提供的正常功能完成调查；不需要 SSH 或 Linux Root 权限。

~~~quiz
title: 获取自动审阅管理员浏览器中的 Flag
kind: flag
prompt: |
  目标 Flag 由自动化审阅管理员的浏览器会话持有。请从公开的 CSP Analyser 网站开始调查，取得该浏览器会话中的 Flag 并提交其完整内容。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
