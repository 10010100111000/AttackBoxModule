---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Service Pivot
  - Command Injection
summary: 模型托管平台与备份服务共用一台主机。请评估不同账户能够接触的资料。
level: easy
lab: artificial
---

Artificial 为研究人员托管模型，运维团队负责保管平台数据和备份。两组人员使用同一台服务器，但工作职责各不相同。

请分别核对模型服务、应用记录、系统账户和备份资料的访问权限，按下方六个目标提交 Flag。

```quiz
title: 模型托管平台的会话密钥
kind: flag
prompt: |
  请提交模型托管服务会话密钥中的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: 先熟悉模型上传、推理和账户管理的正常流程，留意用户提交内容在服务端如何被处理。
```

```quiz
title: 模型平台的应用记录
kind: flag
prompt: |
  请提交 Artificial 应用数据库记录中的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: 从正常业务中观察应用保存的账户和模型资料，留意不同数据之间的关联。
```

```quiz
title: 模型服务器的个人账户
kind: flag
prompt: |
  请提交模型服务器上普通系统用户持有的完整 Flag。
answer: "TTP{u3uetsczviatmbas}"
match: trim
hint: 从已取得的应用访问继续向主机侧调查，留意服务进程与本地账户之间的联系。
```

```quiz
title: 备份服务的身份认证
kind: flag
prompt: |
  请提交备份服务认证密钥中的完整 Flag。
answer: "TTP{lamlmne6tfxromsz}"
match: trim
hint: 普通用户立足后，检查主机上的维护工具及其所依赖的身份配置。
```

```quiz
title: 备份快照的配置记录
kind: flag
prompt: |
  请提交快照配置中保存的完整 Flag。此项与备份服务的认证密钥分开判定。
answer: "TTP{xiu4uog7m2tgwsp4}"
match: trim
hint: 留意维护服务提供的常规计划、历史记录和恢复功能，以及不同身份可访问的内容。
```

```quiz
title: 模型服务器的系统管理员
kind: flag
prompt: |
  请提交 Artificial 主机管理员持有的完整 Root Flag。
answer: "TTP{q2r5q7okmbukhbgi}"
match: trim
hint: 继续审计维护任务的执行权限与输入边界，判断普通用户是否能影响高权限操作。
```
