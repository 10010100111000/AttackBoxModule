---
summary: 结合数据库文件操作与应用文件包含行为，完成商城 Web 服务端执行链。
level: hard
lab: zipping
---

# 场景

前两个阶段已经揭示了商城的文件处理方式与数据库查询行为。继续调查商品详情页如何加载页面内容，以及数据库账户具备哪些额外权限。

# 任务

结合应用现有功能，完成从数据库文件操作到 Web 服务端代码执行的利用链，并取得最终标记 Flag 03。目标仅为普通 Web 服务权限，不涉及 Linux Root 提权。

```quiz
title: File to Execution
kind: flag
prompt: |
  在已有信息基础上，完成服务端文件写入与应用文件加载链，取得最终执行阶段的标记并提交。
answer: "TTP{m7q2v5k3n6p4x2az}"
match: trim
hint: 关注数据库账户的文件权限，以及商城如何解析并包含页面文件。
```
