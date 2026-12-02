---
category: Web Security
tags:
  - Browser Security
summary: 层层安全策略守护着浏览器，但审阅流程中是否还藏着无人察觉的秘密？
level: advanced
lab: cursed-stale-policy
---

CSP Analyser 是一套为开发人员提供策略检查与内容审阅的在线平台。访客可以测试浏览器安全策略，提交内容供审阅，并查看处理结果。

**访问方式：** 启动靶机后，在浏览器中访问 `http://<靶机IP>:8000/`。从网站公开提供的功能开始调查。

~~~quiz
title: 获取审阅后台的 Flag
kind: flag
prompt: |
  管理员会在后台审阅访客提交的内容。请从 CSP Analyser 的公开功能入手，获取审阅后台中的 Flag。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
