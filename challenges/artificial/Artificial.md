---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Service Pivot
  - Command Injection
summary: "模型可以反复运行。工作区里的模型和账户资料又是怎样保存的？"
level: easy
lab: artificial
---

# 平台运维

在 Artificial，开发者可以上传训练好的模型，在网页上运行预测。登录后，每个人的面板里只列出自己上传的模型。

```quiz
title: 模型平台的会话配置
kind: flag
prompt: |
  提交模型平台登录会话配置中的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: 先熟悉模型上传、推理和账户管理的正常流程，留意用户提交内容在服务端如何被处理。
```

```quiz
title: 模型审核账户
kind: flag
prompt: |
  请核对应用数据库中的模型审核账户记录，提交其中的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: 从正常业务中观察应用保存的账户和模型资料，留意不同数据之间的关联。
```

```quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{u3uetsczviatmbas}"
match: trim
hint: 从已取得的应用访问继续向主机侧调查，留意服务进程与本地账户之间的联系。
```

```quiz
title: 备份服务的认证配置
kind: flag
prompt: |
  提交备份服务认证配置中的完整 Flag。
answer: "TTP{lamlmne6tfxromsz}"
match: trim
hint: 普通用户立足后，检查主机上的维护工具及其所依赖的身份配置。
```

```quiz
title: 快照中的配置副本
kind: flag
prompt: |
  提交备份快照中那份配置副本里的完整 Flag。
answer: "TTP{xiu4uog7m2tgwsp4}"
match: trim
hint: 留意维护服务提供的常规计划、历史记录和恢复功能，以及不同身份可访问的内容。
```

```quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{q2r5q7okmbukhbgi}"
match: trim
hint: 继续审计维护任务的执行权限与输入边界，判断普通用户是否能影响高权限操作。
```
