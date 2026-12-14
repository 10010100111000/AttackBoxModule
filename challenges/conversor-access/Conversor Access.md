---
category: Linux Fundamentals
tags:
  - SQLite
  - SSH
summary: "报告服务和主机账户分属不同职责，请确认应用侧访问是否影响普通用户的安全。"
level: medium
lab: conversor
---

# Conversor Access

Conversor 提供 XML/XSLT 文件转换服务，应用还包含账户注册、登录和报告管理功能。请从分配的靶机初始状态开始，自行侦察对外服务并识别公开的文件转换应用，沿着正常账户与报告处理流程调查本地数据和凭据，取得普通 Linux 用户的访问权限。题面不预先提供域名、端口清单、SSH 服务信息或已有应用执行权限。

~~~quiz
title: 获取主机普通用户的 Flag
kind: flag
prompt: |
  提交主机普通用户阶段对应的完整 Flag。
answer: "TTP{92280af41d90110f}"
match: trim
hint: 区分应用账户资料与主机账户的访问条件。
~~~
