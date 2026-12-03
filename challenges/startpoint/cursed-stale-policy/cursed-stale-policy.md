---
category: Web Security
tags:
  - CSP
  - XSS
  - WebSocket
  - Browser Automation
  - Cookie Security
  - Info Disclosure
summary: 层层安全策略守护着浏览器，但审阅流程中是否还藏着无人察觉的秘密？
level: advanced
lab: cursed-stale-policy
---


CSP Analyser 是一套面向开发团队的浏览器安全策略分析平台。用户可以检查策略配置、提交测试内容，并通过页面上的分析结果与审阅记录了解处理情况。看似完善的安全检查流程，也需要经得起外部访客的检验。

平台即将进行一次安全评估。你以普通访客的身份参与测试，只能使用网站公开提供的功能，无法直接登录管理员后台。请先熟悉这套服务，调查公开界面与后台审阅之间是否存在安全边界问题。

**考察方向：** 浏览器安全策略、网页内容安全与自动化审阅机制。

**访问入口：** `http://<靶机IP>:8000/`

本题仅涉及 Web 应用，不需要 SSH 登录或 Linux 提权。

~~~quiz
title: 获取审阅后台的 Flag
kind: flag
prompt: |
  管理员会在后台审阅访客提交的内容。请从 CSP Analyser 的公开功能入手，获取审阅后台中的 Flag。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
