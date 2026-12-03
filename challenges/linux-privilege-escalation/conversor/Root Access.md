---
summary: 已经通过 Web 文件写入与凭据恢复取得 labuser 访问权限。继续审计该账户被授予的系统维护程序。
level: easy
lab: conversor
---

# Conversor Root

你已经通过 SSH 登录为普通用户 `labuser`。主机允许该账户执行一项免密系统维护程序。

检查实际安装的程序版本、sudo 授权范围，以及它在检查运行中解释器进程时所信任的环境。

## 任务

利用真实的本地权限边界问题取得 root 权限，并提交 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得 Conversor 主机的 root 权限，读取并提交 Root Flag。
answer: "TTP{46896c3fa0e8f3bb}"
match: trim
hint: 检查 sudo 允许执行的 needrestart 版本，以及它如何检查运行中的 Python 进程。
~~~
