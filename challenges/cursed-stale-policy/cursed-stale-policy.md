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
  在 CSP Analyser 的指令说明中，哪条通用指令规定 JavaScript 的有效来源？请填写不带元素或属性限定后缀的指令名。
answer: "script-src"
hint: |
  先区分适用于多种资源的默认指令和只针对脚本的指令。
match: ignore-case
~~~

~~~quiz
title: 脚本标签的授权属性
kind: question
prompt: |
  首页加载 JavaScript 模块的脚本标签上，哪个 HTML 属性保存了 CSP 授权值？只填属性名。
answer: "nonce"
hint: |
  请区分模块文件的地址、脚本类型和用于授权的属性。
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
