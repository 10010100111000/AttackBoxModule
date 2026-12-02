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
title: 获取审阅系统中的 Flag
kind: flag
prompt: |
  CSP Analyser 允许访客检查安全策略、提交测试内容，并查看自动审阅的记录。审阅员拥有访客无法直接查看的信息。请从这些公开功能开始调查，取得审阅员持有的 Flag。
answer: "TTP{kayfdix6nweaay5l}"
match: trim
~~~
