---
category: Web Security
tags:
  - CSP
summary: "开发者想知道浏览器会如何处理页面里的内容。"
level: hard
lab: cursed-stale-policy
---

# 策略测试

开发者用 CSP Analyser 检查网页的内容安全策略。网站提供策略说明和测试区，方便开发者对照查看效果。

网站使用 HTTP，端口为 `8000`。

~~~quiz
title: 脚本来源策略
kind: question
prompt: |
  测试页的 CSP 中，哪条指令规定了允许加载脚本的来源？只填指令名。
answer: "script-src"
hint: |
  先区分适用于多种资源的默认指令和只针对脚本的指令。
match: ignore-case
~~~

~~~quiz
title: 内联脚本的授权
kind: question
prompt: |
  测试页通过一个随机值授权内联脚本。脚本标签上保存这个值的 HTML 属性叫什么？
answer: "nonce"
hint: |
  请填写属性名，不要复制每次响应中的随机值。
match: ignore-case
~~~

~~~quiz
title: 最终提交 · 审阅后台
kind: flag
prompt: |
  提交审阅后台中的完整 Flag。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
