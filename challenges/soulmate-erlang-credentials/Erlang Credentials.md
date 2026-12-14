---
category: Linux Fundamentals
tags:
  - Credential Discovery
summary: "应用侧访问建立后，主机上的服务身份资料是否仍受到妥善保护？"
level: medium
lab: soulmate
---

Soulmate 为用户提供社区交友服务，主机还运行着独立的文件协作和服务管理组件。请从靶机初始状态开始，自行侦察公开服务，调查社区应用的正常账户与资料流程，再检查应用运行身份能够接触的主机资料，核对运维账户信息的保护范围。题面不预先提供域名、端口清单、SSH 服务信息或已有应用立足点。

**访问入口：** http://<靶机IP>:80/。如果业务响应或页面链接揭示其他主机名，再自行配置本地解析。

~~~quiz
title: 获取服务身份资料中的 Flag
kind: flag
prompt: |
  提交服务身份资料中保存的完整 Flag。
answer: "TTP{elxwzxrwwkvpafjq}"
match: trim
hint: 观察服务运行资料由谁维护、哪些账户能够读取。
~~~
