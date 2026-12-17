---
category: Web Security
tags:
  - SQLi
  - Password Cracking
  - File Upload
summary: 管理后台提供账户资料设置功能。检查个人资料更新流程与服务器文件处理之间的安全边界。
level: medium
lab: usage
---

Daily Blogs 为站点管理人员提供独立的账户管理界面。管理员可以维护自己的账户资料。

**访问入口：** `http://<TARGET_IP>:80/`。公开 Web 服务开放在 TCP 80。将目标 IP 添加到本机 hosts 文件：

```text
<TARGET_IP> usage.trytopwn.test
```

管理后台使用独立虚拟主机；请从公开站点开始，通过正常的资产枚举发现其入口，不要预先添加未发现的主机名。

**任务**

检查管理后台的账户资料功能，评估文件处理行为，并提交 Web 应用运行账户持有的完整 User Flag。

```quiz
title: Database Flag
kind: flag
prompt: |
  提交通过账户恢复功能取得的完整数据库 Flag。
hint: |
  对比已注册邮箱与不存在邮箱的正常恢复响应，观察输入条件是否会影响响应内容或时间。
answer: "TTP{e5m776ewghhlzoen}"
match: trim
```

```quiz
title: User Flag
kind: flag
prompt: |
  提交 Web 应用运行账户持有的完整 Flag。
hint: |
  账户恢复功能的响应可能泄露数据库查询结果。先确认管理后台的认证方式，再检查账户资料更新时对上传文件的类型、内容和保存路径如何处理。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```
