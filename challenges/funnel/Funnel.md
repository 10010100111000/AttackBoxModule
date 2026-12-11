---
category: Linux Fundamentals
tags:
  - FTP
  - SSH
  - PostgreSQL
summary: "运维团队同时维护文件传输、远程接入和内部数据服务，外部访问是否会影响核心业务资料？"
level: easy
lab: funnel
---

某运维团队为日常工作提供文件传输与远程接入服务。请调查对外服务的访问范围，核对它们与内部业务资料之间的权限边界，取得数据库阶段的 Flag。

本题使用同一台靶机的网络服务，不需要 Web 页面。

~~~quiz
title: 识别数据库服务
kind: question
prompt: |
  TCP/5432 通常对应哪种数据库服务？提交标准英文服务名称。
answer: "PostgreSQL"
match: ignore-case
hint: |
  参考常用网络服务的端口与协议登记信息。
~~~

~~~quiz
title: 确认服务监听范围
kind: question
prompt: |
  本题的数据库服务绑定在哪个 IPv4 地址上？提交完整 IPv4 地址。
answer: "127.0.0.1"
match: trim
hint: |
  区分服务的监听地址与主机对外提供的网络地址。
~~~

~~~quiz
title: 获取数据库中的 Flag
kind: flag
prompt: |
  提交内部业务数据库中保存的完整 Flag。
answer: "TTP{4jqp6sz6nw6hi2kk}"
match: trim
hint: 留意运维资料与不同服务的访问条件之间的联系。
~~~
