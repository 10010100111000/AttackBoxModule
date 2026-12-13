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

网站使用 HTTP，端口为 `8080`。

~~~quiz
title: 分享链接中的文档标识
kind: question
prompt: |
  分享链接中，哪个查询参数用来指定文档？只填参数名。
answer: "link_share"
match: trim
hint: |
  同一份文档有预览地址和分享地址。请以分享地址为准。
~~~

~~~quiz
title: 消息页面的响应
kind: question
prompt: |
  普通访客直接打开消息页面时，服务器返回哪个三位数状态码？
answer: "403"
match: trim
hint: |
  区分浏览器显示的错误文字和服务器实际返回的状态码。
~~~

~~~quiz
title: 最终提交 · 文档审阅
kind: flag
prompt: |
  提交文档审阅方保存的完整 Flag。
answer: "TTP{dz24le62mjkjr7jc}"
match: trim
hint: |
  上传者看到的是文档预览，审阅者看到的是收到的分享内容。请区分这两个视角。
~~~
