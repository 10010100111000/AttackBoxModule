---
category: Linux Privilege Escalation
tags:
  - Insecure Deserialization
summary: 从公开 Web 入口开始，评估内部服务与本地权限边界，取得系统级访问证明。
level: easy
lab: horizontall
---

# Follow-up Assessment

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已建立的主机权限。先从公开 Web 入口调查站点与 API 服务，取得必要的主机访问能力，再检查内部服务与本地权限边界，完成系统级评估。

**访问入口：** `http://<靶机IP>:80/`。从页面 JavaScript 资源发现 API 主机名后，将该主机名映射到同一靶机 IP，再访问 Strapi 管理接口；内部 Laravel 服务则通过取得的 SSH 主机访问能力检查。

~~~quiz
title: 确认内部 Web 应用的监听端口
kind: question
prompt: |
  提交通过现有服务访问内部 Web 应用时对应的 TCP 端口号。
answer: "8000"
match: trim
~~~

完成评估后提交系统级 Flag。

~~~quiz
title: 获取 Horizontall 系统级访问的 Flag
kind: flag
prompt: |
  提交本阶段取得的完整系统级 Flag。
answer: "TTP{ybgllcito7riarc5}"
match: trim
~~~
