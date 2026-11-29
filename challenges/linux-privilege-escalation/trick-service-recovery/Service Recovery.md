---
summary: 审计 michael 用户的组权限、Fail2ban 动作目录和 sudo 规则，利用真实服务配置缺陷取得 Root Flag。
level: hard
lab: trick
---

# 场景

你已经通过 SSH 取得 michael 用户权限。目标系统还运行着 Fail2ban 服务，接下来需要审计本地服务配置、文件权限和管理命令。

# 任务

枚举当前用户的组成员关系、Fail2ban 配置目录及 sudo 授权。分析动作文件与父目录的权限差异，利用真实 Fail2ban 服务的动作执行机制，以 root 身份完成最后一步并读取 Root Flag。

本题是独立的 Linux 提权练习。即使暂时没有掌握提权方法，也可以先完成同一靶机的 Payroll Records、File Disclosure 和 Marketing Access。

```quiz
title: Service Recovery
kind: flag
prompt: 利用 Fail2ban 动作配置与服务管理权限完成提权，提交 Root Flag。
answer: "TTP{pending_root_flag}"
match: trim
hint: 检查动作文件所在目录的写权限、服务重启权限，以及动作最终由哪个身份执行。
```
