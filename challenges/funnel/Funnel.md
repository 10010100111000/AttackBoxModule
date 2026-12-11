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
title: 识别服务欢迎信息
kind: question
prompt: |
  文件传输服务建立控制连接后返回的欢迎文本是什么？不包含三位 FTP 状态码。
answer: "Funnel FTP Server"
match: trim
hint: |
  观察服务建立连接时返回的第一条响应，而不是目录内容。
~~~

~~~quiz
title: 识别数据库服务
kind: question
prompt: |
  内部关系型数据库服务使用什么数据库管理系统？提交标准英文名称。
answer: "PostgreSQL"
match: ignore-case
hint: |
  将内部服务的监听端口与公开的网络服务登记信息进行核对。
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
title: 理解 SSH 转发模式
kind: question
prompt: |
  在 SSH 客户端一侧建立本地监听端点的转发模式叫什么？提交标准英文术语。
answer: "Local Port Forwarding"
match: ignore-case
hint: |
  区分 SSH 转发模式中监听端点位于客户端还是服务端。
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
