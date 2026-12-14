---
category: Web Security
tags:
  - File Upload
summary: "文件服务与社区应用部署在同一主机，文件管理权限能否影响社区业务？"
level: medium
lab: soulmate
---

Soulmate 为用户提供社区交友服务，主机还运行着独立的文件协作组件。请从靶机初始状态开始，自行侦察公开服务，识别社区站点与文件管理业务。沿着文件服务的真实认证与管理流程取得文件管理权限，再检查文件上传和存储路径是否会影响同一主机上的社区应用服务。题面不预先提供隐藏文件门户主机名、域名、端口清单、管理会话或已有文件管理权限。

**访问入口：** http://<靶机IP>:80/。如果页面或 HTTP 响应揭示其他主机名，再自行配置本地解析。

~~~quiz
title: 获取社区应用服务的 Flag
kind: flag
prompt: |
  提交社区应用服务阶段对应的完整 Flag。
answer: "TTP{yrx2zzy32um3ibat}"
match: trim
hint: 比较业务中的文件管理范围与其他服务使用的资源。
~~~
