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
hint: |
  这里要求的是会话配置对应的 Flag，不要提交浏览器中的会话值。
```

```quiz
title: 模型审核账户
kind: flag
prompt: |
  请核对应用数据库中的模型审核账户记录，提交其中的完整 Flag。
answer: "TTP{e7mkutjzyfgj5ugv}"
match: trim
hint: |
  模型的提交者和负责审核模型的账户承担不同职责。
```

```quiz
title: 主机普通用户
kind: flag
prompt: |
  提交主机上普通用户账户的完整 Flag。
answer: "TTP{u3uetsczviatmbas}"
match: trim
hint: |
  应用中的审核账户与主机上的个人账户是两个不同的身份。
```

```quiz
title: 备份服务的认证配置
kind: flag
prompt: |
  提交备份服务认证配置中的完整 Flag。
answer: "TTP{lamlmne6tfxromsz}"
match: trim
hint: |
  提交目标是配置中的 Flag，不是服务的登录凭据。
```

```quiz
title: 快照中的配置副本
kind: flag
prompt: |
  提交备份快照中配置文件副本所含的完整 Flag。
answer: "TTP{xiu4uog7m2tgwsp4}"
match: trim
hint: |
  快照保存的是某个时间点的副本，当前配置可能已经变化。
```

```quiz
title: 最终提交 · Linux root 账户
kind: flag
prompt: |
  提交 Linux 主机上 `root` 账户的完整 Flag。
answer: "TTP{q2r5q7okmbukhbgi}"
match: trim
```
