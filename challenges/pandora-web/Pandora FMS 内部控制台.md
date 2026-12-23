---
summary: "旧版监控平台的管理控制台并未直接暴露在公网。调查其业务入口与主机服务，确认管理会话和事件记录之间的信任边界。"
level: medium
lab: pandora
category: Web Security
tags:
  - SQLi
  - File Upload
---

这台主机运行着一套旧版基础设施监控平台。公开站点只是外围入口，真正的运维控制台位于主机内部。

将 `panda.ttp` 映射到目标 IP，从公开业务与主机服务开始调查，进入 Pandora FMS 管理控制台并取得管理会话。完成后，在正常的事件管理流程中找到维护记录。

**初始入口：** `http://<TARGET_IP>:80/`。将公开站点主机名映射到目标地址：

~~~text
<TARGET_IP> panda.ttp
~~~

~~~quiz
title: 取得监控平台维护记录中的 Flag
kind: flag
prompt: |
  在 Pandora FMS 的正常事件管理页面中找到维护验证记录，提交其中完整的 Flag。
answer: "TTP{pandora_console_event_6d3a91b8e4c2750f}"
match: trim
hint: |
  先取得管理控制台的有效会话，再从事件列表和事件详情中检查维护记录。
~~~
