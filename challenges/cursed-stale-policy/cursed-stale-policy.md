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

访问入口为 `http://<靶机IP>:8000/`。

~~~quiz
title: 识别脚本策略指令
kind: question
prompt: |
  CSP 中用于控制脚本执行来源的指令是什么？
answer: "script-src"
hint: |
  检查 Content-Security-Policy 中与脚本相关的 Directive。
match: trim
~~~

~~~quiz
title: 识别脚本授权机制
kind: question
prompt: |
  CSP 中用于授权特定内联脚本的随机值叫什么？
answer: "nonce"
hint: |
  关注策略如何授权特定内联脚本，而不是允许所有内联脚本。
match: trim
~~~

~~~quiz
title: 分析跨响应策略
kind: question
prompt: |
  同一个 CSP nonce 被多个 HTTP 响应重复使用，形成了什么安全问题？
answer: "Nonce Reuse"
hint: |
  从随机授权值应具备的生命周期和唯一性要求入手。
match: trim
~~~

~~~quiz
title: 最终提交 · 审阅后台
kind: flag
prompt: |
  提交审阅后台中的完整 Flag。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
