---
category: Linux Privilege Escalation
tags:
  - SSH
  - Port Forwarding
  - Laravel
  - Deserialization
summary: 已取得 Strapi 服务账户。检查本机服务与管理接口，继续评估主机权限边界。
level: easy
lab: horizontall
---

# Local Laravel Service

你已经取得 Horizontall 上的 Strapi 服务账户。请继续检查主机运行的服务，特别留意没有直接暴露在网络接口上的本地服务。

**前置条件：** 完成 Horizontall API and User，取得应用服务账户的 User Flag。

你可以为当前 Strapi 账户配置自己的 SSH 公钥。使用 SSH 建立本地服务转发通道，分析调试页面暴露的信息，完成 Root 阶段。

提交 User 与 Root 两个阶段的 Flag。两个阶段共用同一台靶机，不需要启动另一套环境。

~~~quiz
title: 取得应用服务账户的 Flag
kind: flag
prompt: |
  提交上一阶段取得的完整 User Flag。
answer: "TTP{replace-with-generated-release-flag}"
match: trim
~~~

~~~quiz
title: 取得系统管理员的 Flag
kind: flag
prompt: |
  利用仅监听本机的 Laravel 服务取得 Root 权限，并提交 Root Flag。
answer: "TTP{replace-with-generated-release-flag}"
match: trim
~~~
