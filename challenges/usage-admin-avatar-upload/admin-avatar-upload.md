---
category: Web Security
tags:
  - File Upload
summary: 管理后台提供账户资料设置功能。检查个人资料更新流程与服务器文件处理之间的安全边界。
level: medium
lab: usage
---

Daily Blogs 为站点管理人员提供独立的账户管理界面。管理员可以维护自己的账户资料。

**访问入口：** `http://<靶机IP>:80/`。如果服务返回重定向，请检查 `Location` 响应头并根据实际发现的主机名配置本地解析。不要预先添加尚未发现的子域名；管理界面的实际入口需要通过对目标站点的正常枚举确定。

请从靶机初始状态开始，完成公开站点与账户恢复业务调查，发现管理后台的实际入口并取得必要的管理员访问权限，再检查账户资料功能的文件处理行为。本题不预先提供管理后台会话、域名或隐藏虚拟主机。

```quiz
title: Admin Avatar Upload
kind: flag
prompt: |
  提交 Web 应用运行账户持有的完整 Flag。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```
