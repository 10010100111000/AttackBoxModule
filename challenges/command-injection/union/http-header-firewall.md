---
summary: 一个已认证的防火墙管理页面会根据请求来源调整主机访问策略。检查代理头信息是否被当作可信网络元数据。
level: hard
lab: union
---

# 场景

你已经完成 UHC 资格验证，可以访问防火墙管理页面。该页面会根据请求来源更新主机的网络访问策略。

请检查页面如何识别客户端地址，以及服务端如何执行网络管理操作。

# 任务

评估防火墙管理功能的输入处理与权限边界，取得容器内 root 权限并提交 Root Flag。

~~~quiz
title: Firewall Header
kind: flag
prompt: |
  审计已认证的防火墙管理功能，利用其输入处理与系统权限边界问题取得 UID 0，并读取 /root/root.txt。
answer: "TTP{replace-during-ci-release}"
match: trim
hint: 不要只检查页面表单。关注请求头、服务端命令调用方式，以及 Web 运行账户实际拥有的系统权限。
~~~
