---
category: Web Security
tags:
  - Path Traversal
summary: Yummy 的顾客可以下载预订日历。检查下载流程是否限制了服务器端的文件访问范围。
level: medium
lab: yummy
---

Yummy 是一家提供在线餐厅预订服务的网站。注册并登录后，顾客可以创建预订并下载日历提醒。

请从正常的预订和日历下载流程开始，检查服务器是否将下载功能限制在本次生成的日历文件范围内。完成文件访问边界测试，并提交通过该功能读取到的 Flag。

**访问入口：** http://yummy.trytopwn.test/

请将靶机 IP 映射到 `yummy.trytopwn.test`。

~~~quiz
title: 日历导出文件 Flag
kind: flag
prompt: |
  利用日历提醒下载功能检查服务器端文件访问边界，读取受保护文件并提交其中的完整 Flag。
answer: "TTP{0f74e091d09bb951}"
match: trim
hint: |
  关注下载日历提醒时的两次 HTTP 请求，比较生成文件与实际下载文件时服务器处理的路径。
~~~
