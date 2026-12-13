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

请从正常的预订和日历下载流程开始，完成文件读取与管理员预订管理功能的安全测试。本题只设置两个考核目标：通过日历导出功能读取应用目录中的 `web.txt`，以及以管理员身份访问预订管理页面后利用 SQL 注入取得 MySQL Flag。

**访问入口：** http://yummy.trytopwn.test/

请将靶机 IP 映射到 `yummy.trytopwn.test`。本题通过 HTTP 请求和本地分析工具完成，不要求 SSH 登录或取得交互式 Linux Shell。

~~~quiz
title: 读取 web.txt
kind: flag
prompt: |
  利用日历提醒下载功能中的文件路径处理问题，读取应用目录中的 web.txt 文件，并提交文件中保存的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  先建立正常预订并请求日历提醒，观察服务器重定向后的文件下载请求。
~~~

~~~quiz
title: 获取 MySQL Flag
kind: flag
prompt: |
  以管理员身份访问预订管理页面，利用其中的 SQL 注入获取 MySQL Flag，并提交完整 Flag。
answer: "TTP{a5eeba8d3ca26057}"
match: trim
hint: |
  分析登录令牌与管理员身份验证，再检查预订管理页面排序参数的 SQL 处理方式，以及数据库服务端的文件写入能力。
~~~
