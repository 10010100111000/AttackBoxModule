---
category: Web Security
tags:
  - Path Traversal
  - JWT
  - SQLi
summary: Yummy 的顾客可以管理预订并下载日历提醒。检查文件下载、会话认证和员工预订管理功能的安全边界。
level: hard
lab: yummy
---

Yummy 是一家提供在线餐厅预订服务的网站。顾客可以注册账户、预约座位并下载日历提醒，员工则通过后台管理预订记录。

请从正常的预订和日历下载流程开始，检查网站文件访问与员工预订管理功能中的安全问题，并提交取得的 Flag。

**访问方式：** 使用平台分配的靶机 IP 访问 HTTP 服务（TCP/80），无需配置额外域名。

~~~quiz
title: 读取 web.txt
kind: flag
prompt: |
  利用日历提醒下载功能读取应用中的 web.txt 文件，并提交文件中保存的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  先完成注册、登录和预订，再观察日历提醒下载流程中的重定向请求。
~~~

~~~quiz
title: Web 阶段 Flag
kind: flag
prompt: |
  提交通过日历提醒下载流程取得的完整 Web Flag。
hint: 观察预订提醒请求与文件下载请求之间的关系，检查重定向后的文件路径如何被应用处理。
answer: "TTP{0f74e091d09bb951}"
match: trim
~~~

~~~quiz
title: 获取数据库 Flag
kind: flag
prompt: |
  以管理员身份进入员工预订管理页面，利用其中的 SQL 注入漏洞从数据库中获取完整 Flag 并提交。
answer: "TTP{b6e1d7c9a4f20385}"
match: trim
hint: |
  检查登录会话的认证方式，再观察员工预订管理页面如何处理排序请求。
~~~
