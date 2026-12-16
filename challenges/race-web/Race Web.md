---
category: Web Security
tags:
  - Info Disclosure
  - SSTI
summary: 一个内容管理站点同时提供公开页面和内部业务功能。请检查不同功能之间的信息与访问边界。
level: hard
lab: race
---

# Race Web

## 场景

一个内容管理站点向访客开放公开页面，同时为内部人员提供内容维护与系统管理功能。站点团队希望确认这些功能是否正确隔离，以及公开信息是否会影响内部业务安全。

## 任务

从公开 HTTP 入口开始，检查可正常访问的业务功能与应用边界，完成 Web 阶段的安全评估并提交对应 Flag。本题在 Web 执行阶段结束，不要求 SSH 登录或 Linux Root 提权。

**访问入口：** `http://<靶机IP>:80/`（HTTP/80，站点应用位于 `/racers/`）。不需要额外的 hosts 映射。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  提交 Race Web 阶段取得的完整 Flag。
answer: "TTP{c7phakkr35x7pi3i}"
match: trim
hint: |
  检查 phpSysInfo 展示的进程信息，留意备份脚本的命令行参数；再检查 Grav 管理后台的页面编辑功能，确认用户内容在保存和渲染时如何经过 Twig 处理。
~~~
