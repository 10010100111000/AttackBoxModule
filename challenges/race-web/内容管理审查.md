---
category: Web Security
tags:
  - SSTI
summary: 站点的内容审核机制需要一次安全复核。请关注用户可编辑内容在服务端的处理边界。
level: hard
lab: race
---

# 内容管理审查

一个内容管理站点向访客开放公开页面，同时为内部人员提供内容维护功能。请检查页面内容处理与访问控制边界，完成本题的 Web 安全目标。

**访问入口：** http://<靶机IP>:80/

~~~quiz
title: 页面执行标记
kind: flag
prompt: |
  利用公开页面内容处理功能取得服务端执行能力，并提交对应的完整 Flag。
answer: "TTP{c7phakkr35x7pi3i}"
match: trim
hint: |
  从站点公开的系统状态信息和内容管理功能入手，检查用户可编辑的页面内容在服务器端如何处理。
~~~
