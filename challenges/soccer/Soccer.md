---
category: Web Security
tags:
  - SQLi
  - File Upload
summary: 一家城市足球俱乐部正在开放新赛季的球迷服务。票务系统中的记录是否都值得信任？
level: medium
lab: soccer
---

City League 正在为新赛季开放球迷服务。访客可以浏览赛事信息、注册支持者账户并使用票务验证服务。

请从俱乐部公开网站开始，检查正常业务流程及其背后的服务交互，完成一次 Web 安全评估，并取得票务系统目标账户中保存的完整 Flag。

**访问入口：** `http://<靶机 IP>:8080/`（HTTP，直接访问 IP，无需 hosts 映射）。

本挑战只要求完成 Web 层目标，不需要 SSH 或 Linux Root 权限。

~~~quiz
title: 获取票务账户的 Flag
kind: flag
prompt: |
  提交票务系统目标账户中保存的完整 Flag。
hint: |
  先检查网站提供的文件管理与上传功能，确认上传后的文件由哪种服务处理。进入支持者账户后，再比较正常票务查询与异常输入的响应，留意查询请求是否通过独立的实时连接发送。
answer: "TTP{n6x3k5v2p7q4wzya}"
match: trim
~~~
