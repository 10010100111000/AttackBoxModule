---
category: Web Security
tags:
  - XSS
  - Path Traversal
summary: 访客可以上传并分享 Markdown 文档，站点团队也会代为审阅。检查这项分享服务是否妥善保护了访客与站点之间的访问边界。
level: medium
lab: alert
---

一家在线文档服务为访客提供 Markdown 预览和分享功能。遇到需要协助查看的内容时，访客可以将分享链接提交给站点团队，由团队成员打开链接进行审阅。

你受邀检查这项服务的安全性。请从访客能够使用的功能开始，调查文档分享与团队审阅流程，确认访客提交的内容是否会影响站点内部资源的安全，并完成本题目标。

**访问入口：** `http://<靶机IP>:8080/`

~~~quiz
title: Share Link
kind: question
prompt: |
  生成 Markdown 分享链接时，应用使用哪个 HTTP 查询参数标识已上传的文档？
answer: "link_share"
match: trim
hint: |
  比较上传后的预览页面与可复制的分享地址，关注 URL 中用于定位文档的参数。
~~~

~~~quiz
title: Local Reader Boundary
kind: question
prompt: |
  从外部直接请求消息读取页面时，服务器返回的 HTTP 状态码是多少？
answer: "403"
match: trim
hint: |
  不经过站点团队的审阅流程，直接访问消息读取页面并记录响应状态。
~~~

~~~quiz
title: Blind Review
kind: flag
prompt: |
  利用文档分享与站点团队审阅流程，取得受保护的 Web Flag 并提交完整值。
answer: "TTP{dz24le62mjkjr7jc}"
match: trim
hint: |
  关注访客提交的文档如何被渲染、分享链接由谁打开，以及站点团队的浏览器能够访问哪些本地资源。
~~~
