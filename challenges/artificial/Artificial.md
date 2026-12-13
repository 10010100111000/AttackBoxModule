---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Service Pivot
  - Command Injection
summary: "模型测试结束后，谁来维护工作区里留下的数据？"
level: easy
lab: artificial
---

# 平台运维

Artificial 让开发者在浏览器里测试模型。登录工作区后，开发者可以上传模型、运行测试并查看结果。

访问入口为 `http://artificial.trytopwn.test/`。请在本机 `hosts` 文件中将该域名映射到靶机 IP。

```quiz
title: 模型服务
kind: flag
prompt: |
  提交模型服务对应的完整 Flag。
answer: "TTP{6wpa7ep77c3236an}"
match: trim
hint: 先熟悉模型上传、推理和账户管理的正常流程，留意用户提交内容在服务端如何被处理。
```

```quiz
title: 应用数据库
kind: flag
prompt: |
  提交应用数据库中的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: 从正常业务中观察应用保存的账户和模型资料，留意不同数据之间的关联。
```

```quiz
title: 普通用户
kind: flag
prompt: |
  提交普通用户持有的完整 Flag。
answer: "TTP{u3uetsczviatmbas}"
match: trim
hint: 从已取得的应用访问继续向主机侧调查，留意服务进程与本地账户之间的联系。
```

```quiz
title: 备份服务
kind: flag
prompt: |
  提交备份服务对应的完整 Flag。
answer: "TTP{lamlmne6tfxromsz}"
match: trim
hint: 普通用户立足后，检查主机上的维护工具及其所依赖的身份配置。
```

```quiz
title: 快照配置
kind: flag
prompt: |
  提交快照配置中的完整 Flag。
answer: "TTP{xiu4uog7m2tgwsp4}"
match: trim
hint: 留意维护服务提供的常规计划、历史记录和恢复功能，以及不同身份可访问的内容。
```

```quiz
title: 最终提交 · 系统管理员
kind: flag
prompt: |
  提交系统管理员持有的完整 Flag。
answer: "TTP{q2r5q7okmbukhbgi}"
match: trim
hint: 继续审计维护任务的执行权限与输入边界，判断普通用户是否能影响高权限操作。
```
