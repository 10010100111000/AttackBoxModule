---
category: Web Security
tags:
  - XSS
  - Path Traversal
summary: "一篇发给朋友的 Markdown 文档，也可以交给 Alert 团队审阅。"
level: medium
lab: alert
---

# 文档审阅

在 Alert，写好一篇 Markdown 文档后，你可以生成分享链接，也可以通过联系表单请站点团队审阅。

访问入口为 `http://<靶机IP>:8080/`。

~~~quiz
title: "文档分享链接"
kind: question
prompt: |
  生成 Markdown 分享链接时，应用使用哪个 HTTP 查询参数标识已上传的文档？
answer: "link_share"
match: trim
hint: |
  比较上传后的预览页面与可复制的分享地址，关注 URL 中用于定位文档的参数。
~~~

~~~quiz
title: "消息读取状态"
kind: question
prompt: |
  从攻击沙箱直接请求消息读取页面时，服务器返回的 HTTP 状态码是多少？
answer: "403"
match: trim
hint: |
  先不经过站点审阅流程，直接访问消息读取页面并记录响应状态。
~~~

~~~quiz
title: 最终提交 · 文档审阅记录
kind: flag
prompt: |
  提交文档审阅记录中的完整 Flag。
answer: "TTP{dz24le62mjkjr7jc}"
match: trim
hint: 关注上传内容如何被渲染、分享链接由谁打开，以及服务器本地资源与普通访客可访问资源之间的区别。
~~~
