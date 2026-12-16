---
category: Linux Fundamentals
tags:
  - Credential Discovery
summary: "应用侧访问建立后，主机上的服务身份资料是否仍受到妥善保护？"
level: medium
lab: soulmate
---
Soulmate 的社区应用由独立服务身份运行，主机上还部署了 Erlang SSH 服务。请从公开文件门户开始，检查文件服务与社区应用的访问边界，再审查 Erlang 服务运行资料的可见范围，确认其中是否包含主机账户认证信息。

本题只提交服务身份资料中的 Flag。无需先完成其他 Soulmate Challenge。

**初始访问入口：** `http://<靶机 IP>:80/`。Nginx 默认虚拟主机直接提供社区主站，无需预先配置 hosts。文件门户使用独立虚拟主机，请从初始入口和可访问服务中自行发现其主机名；确认后再按需将发现的名称映射到同一靶机 IP。不要预先假定或添加未发现的子域名。

~~~quiz
title: 获取服务身份资料中的 Flag
kind: flag
prompt: |
  提交服务身份资料中保存的完整 Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 观察服务运行资料由谁维护、哪些账户能够读取。
~~~
