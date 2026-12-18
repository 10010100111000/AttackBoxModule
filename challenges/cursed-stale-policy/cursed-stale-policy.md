---
category: Web Security
tags:
  - CSP
summary: 一套面向开发团队的安全策略分析服务，其浏览器内容审阅流程需要接受外部安全评估。
level: easy
lab: cursed-stale-policy
---

CSP Analyser 是一套面向开发团队的网站安全策略分析服务。访客可以浏览策略说明、提交测试内容，并查看平台返回的分析结果。

你受邀以普通访客身份对该服务进行一次安全评估。请从网站公开页面和正常功能入手，检查内容安全策略对脚本执行的限制，并调查管理员审阅流程中可能存在的安全问题。

**访问入口：** `http://<靶机IP>:8000/`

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
title: 获取审阅后台的 Flag
kind: flag
prompt: |
  利用 CSP Analyser 的公开功能，获取管理员审阅流程中的完整 Flag。
answer: "TTP{kayfdix6nweaay5l}"
hint: |
  对比不同页面和审阅流程中的策略行为，确认脚本授权值在整个流程中的有效范围。
match: trim
~~~
