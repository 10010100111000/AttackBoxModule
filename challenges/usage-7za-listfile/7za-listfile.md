---
category: Linux Privilege Escalation
tags:
  - SQLi
  - Password Cracking
  - File Upload
  - Credential Reuse
  - SSH
  - Sudo
summary: 主机的日常维护任务需要处理备份文件。检查维护账户能够触发的操作，以及这些操作与系统管理权限之间的边界。
level: medium
lab: usage
---

目标主机的日常维护流程会定期处理备份文件。检查维护账户的凭据、主机权限配置与归档任务之间的信任边界，确认归档工具是否会以超出预期的权限处理用户可影响的数据。

**任务**

取得维护账户访问后，审查系统授权与归档工具的参数处理，最终取得 root 权限。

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
  提交 Web 应用运行账户持有的完整 User Flag。
hint: |
  检查上传文件的实际执行身份，以及该账户能够读取的 SSH 身份材料和维护配置。
answer: "TTP{ylvdllgpxmtr72a5}"
match: trim
```

```quiz
title: Root Flag
kind: flag
prompt: |
  提交系统 Root Flag。
hint: |
  取得主机账户访问后，检查其组成员关系、sudo 允许执行的完整命令和参数。尤其留意归档工具如何处理以特殊前缀开头的输入，以及通配符展开后的文件名。
answer: "TTP{xwzjtwluo47hecaf}"
match: trim
```
