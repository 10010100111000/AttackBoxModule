---
category: Web Security
tags:
  - SSTI
summary: 分析 Bike 网站的邮箱表单及其服务端处理方式，检查用户输入与页面模板之间的安全边界。
level: easy
lab: bike
---

Bike 网站仍处于建设阶段，首页提供一个邮箱填写表单。

请评估邮箱表单的输入处理，确认提交内容是否会影响服务端页面生成，并取得运行 Web 应用的系统 Root 权限。

**访问入口：** `http://<靶机IP>:80/`

~~~quiz
title: 获取 Web 服务进程的 Root 权限
kind: flag
prompt: |
  通过对邮箱表单的安全测试，取得目标主机上运行 Web 应用的 Root 权限，并提交完整 Flag。
answer: "TTP{bywwm5ytdnyo7ztr}"
match: trim
hint: |
  比较提交前后的页面响应，关注用户输入是否参与服务端模板的生成过程。
~~~
