---
category: Web Security
tags:
  - Business Logic
  - Command Injection
summary: 两百万用户纪念活动重新开放注册。邀请码、账户设置与连接配置都交给了同一套 API。
level: easy
lab: twomillion
---

TwoMillion 的周年活动正在进行，平台邀请访客通过邀请码完成注册。登录后，用户可以访问旧版控制面板和连接配置页面。最近一次后台更新似乎没有经过完整验证，管理员接口与连接配置流程之间也存在值得调查的权限边界。

将 \`2million.trytopwn.test\` 解析到靶机地址后，从公开入口开始检查应用的正常业务和 API 行为，沿着账户权限与 VPN 配置生成流程推进，最终取得 Web 服务上下文中的检查点。

~~~quiz
title: Web Flag
kind: flag
prompt: |
  取得 Web 服务执行上下文后，提交应用配置中保存的 Web Flag。
answer: "TTP{m2w3b7q5n4c6v2kp}"
match: trim
hint: |
  先检查邀请码与账户设置 API，再跟踪 VPN 配置生成接口如何处理用户提供的用户名。
~~~
