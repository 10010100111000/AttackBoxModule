---
summary: "一套旧版监控系统仍在运行。主机信息、内部管理控制台与本地维护程序之间，存在一条跨越网络服务和本机权限边界的信任链。"
level: medium
lab: pandora
category: Linux Privilege Escalation
tags:
  - SQLi
  - Command Injection
  - SNMP
  - SSH
  - SUID
  - PATH Hijacking
---

一套旧版监控系统仍在运行。它的主机信息、内部管理入口和本地维护程序之间，存在一条被忽略的信任链。

将 `panda.ttp` 映射到目标 IP，从全新目标开始完成侦察，进入内部监控控制台，取得 Web 阶段的记录；随后利用监控平台的事件处理功能取得 Matt 的执行身份，再建立稳定的 SSH 会话，调查本地维护程序的执行边界，最终取得 Root。

**初始入口：** `http://<TARGET_IP>:80/`。将公开站点主机名映射到目标地址：

~~~text
<TARGET_IP> panda.ttp
~~~

~~~quiz
title: 取得监控平台维护记录中的 Flag
kind: flag
prompt: |
  在 Pandora FMS 的事件管理页面中找到维护验证记录，提交其中完整的 Web Flag。
answer: "TTP{pandora_console_event_6d3a91b8e4c2750f}"
match: trim
hint: |
  管理控制台中的事件记录属于正常业务数据；留意维护相关的历史事件。
~~~

~~~quiz
title: 取得 Matt 用户的 Flag
kind: flag
prompt: |
  取得 Matt 的 SSH 身份后，提交其用户目录中保存的完整 Flag。
answer: "TTP{pandora_matt_742_3f9d0a6c7b2e1d85}"
match: trim
hint: |
  Web 执行上下文与正常 SSH 登录会话的权限边界并不相同。
~~~

~~~quiz
title: 取得 Root Flag
kind: flag
prompt: |
  突破本机维护程序的权限边界，提交 Root 用户目录中保存的完整 Flag。
answer: "TTP{pandora_root_742_8a6c1d3e9f2b7054}"
match: trim
hint: |
  检查特权程序如何定位并启动外部归档工具。
~~~
