---
category: Web Security
tags:
  - CSP
summary: 一套面向开发团队的安全策略分析服务，其浏览器内容审阅流程需要接受外部安全评估。
level: hard
lab: cursed-stale-policy
---

CSP Analyser 是一套面向开发团队的网站安全策略分析服务。访客可以浏览策略说明、提交测试内容，并查看平台返回的分析结果。

你受邀以普通访客身份对该服务进行一次安全评估。请从网站公开页面和正常功能入手，检查服务的安全策略是否能够有效限制脚本执行，并尝试取得审阅流程中的 Flag。

**访问入口：** `http://<靶机IP>:8000/`

~~~quiz
title: 识别 CSP 响应头
kind: question
prompt: |
  浏览器接收 CSP 策略的 HTTP 响应头名称是什么？
answer: "Content-Security-Policy"
hint: |
  检查首页返回的 HTTP 响应头。
match: trim
~~~

~~~quiz
title: 识别脚本策略指令
kind: question
prompt: |
  CSP 中控制 JavaScript 执行来源的指令是什么？
answer: "script-src"
hint: |
  检查 Content-Security-Policy 中的脚本策略。
match: trim
~~~

~~~quiz
title: 发现 Nonce 重用
kind: question
prompt: |
  首页与 Guidelines 页面的 script-src 指令中，哪种授权值被重复使用？
answer: "nonce"
hint: |
  比较两个页面 script-src 中的授权值。
match: trim
~~~

~~~quiz
title: 获取审阅后台的 Flag
kind: flag
prompt: |
  利用 CSP Analyser 的公开功能，获取管理员审阅流程中的完整 Flag。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
