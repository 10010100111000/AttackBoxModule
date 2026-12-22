---
category: Linux Fundamentals
tags:
  - SSH
  - Password Cracking
  - Credential Reuse
summary: 评估平台关联服务中的账户与配置，取得普通 Linux 用户的 SSH 访问权限。
level: medium
lab: heal
---

Heal 的简历平台与反馈调查服务共同处理账户资料和服务配置。维护团队希望确认这些服务之间的身份与凭据边界是否可靠。

从 `http://heal.ttp` 开始完成必要的 Web 侧检查，继续评估关联服务的账户资料与配置，最终取得普通 Linux 账户的 SSH 访问权限。

~~~quiz
title: LimeSurvey 扩展执行结果
kind: flag
prompt: |
  提交通过 LimeSurvey 扩展执行阶段取得的完整 Flag。
match: trim
answer: "TTP{m7q2v5k3n6x4p2ra}"
~~~

~~~quiz
title: 普通用户的个人目录
kind: flag
prompt: |
  提交通过 SSH 访问目标普通账户后，从其个人目录中取得的完整 Flag。
hint: 导出的应用数据包含账户验证记录；确认哈希类型并进行离线审计。随后检查调查服务的数据库连接配置，留意凭据是否被其他服务复用。
answer: "TTP{c4n7p2w5r6x3m7qa}"
match: trim
~~~
