---
category: Linux Fundamentals
tags:
  - Credential Reuse
  - SSH
summary: "服务身份资料的暴露是否会影响普通系统账户的访问边界？"
level: easy
lab: soulmate
---

Soulmate 为用户提供社区交友服务，主机还运行着独立的文件协作组件。请从靶机初始状态开始，自行侦察公开服务并识别社区应用入口，沿着正常业务与服务身份资料调查账户凭据，确认相关信息是否影响普通 Linux 用户的访问安全。题面不预先提供域名、端口清单、SSH 服务信息、账户凭据或已有服务立足点。

**访问入口：** http://<靶机IP>:80/。如果业务响应或页面链接揭示其他主机名，再自行配置本地解析。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{bajia2thwfgp473x}"
match: trim
hint: 比较业务身份与主机账户的访问条件。
~~~
