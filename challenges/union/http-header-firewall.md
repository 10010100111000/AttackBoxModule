---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Sudo
  - Firewall
summary: "赛事平台在资格确认后提供网络管理功能，请检查这些业务职责之间的权限边界。"
level: hard
lab: union
---

本题从靶机初始状态开始。请从公开资格查询功能入手，独立取得 UHC Token 并开放当前客户端的 SSH 访问；再检查应用配置、主机账户和已认证的网络管理页面，确认 HTTP 请求头如何影响实际执行的系统命令，以及该功能所处的权限边界。

**访问入口：** `http://<靶机 IP>:80/`。无需先完成其他 Union Challenge，也无需继承前序题目的会话或靶机状态。

~~~quiz
title: 获取 Root Flag
kind: flag
prompt: |
  提交目标系统 Root 权限阶段对应的完整 Flag。
answer: "TTP{xjnnz7atrypene5w}"
match: trim
hint: 比较网络管理功能收到的业务信息与实际执行结果。注意该页面的认证状态、HTTP 请求头处理方式，以及 Web 服务账户获得的 sudo 授权。
~~~
