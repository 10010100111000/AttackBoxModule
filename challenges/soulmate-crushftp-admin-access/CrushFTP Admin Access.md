---
category: Web Security
tags:
  - Authentication Bypass
summary: "文件门户用于团队协作，其管理功能是否仅对授权人员开放？"
level: medium
lab: soulmate
---
Soulmate 除了社区主站，还提供独立的文件协作门户。请从文件门户的公开入口开始，检查管理功能的认证与授权边界，验证是否能够访问文件服务管理区。

本题只提交文件服务管理区的 Flag。无需先完成其他 Soulmate Challenge。

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 默认虚拟主机直接提供社区主站，无需预先配置 hosts。文件门户使用独立虚拟主机，请从初始入口和可访问服务中自行发现其主机名；确认后再按需将发现的名称映射到同一靶机 IP。不要预先假定或添加未发现的子域名。

~~~quiz
title: 获取文件服务管理区的 Flag
kind: flag
prompt: |
  提交文件服务管理区对应的完整 Flag。
answer: "TTP{hxafczydee5rsvgd}"
match: trim
hint: 比较普通访问与管理功能的授权条件。
~~~
