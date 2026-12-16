---
summary: 从公开报告转换服务开始，完成普通账户访问后审计系统维护程序的权限边界。
level: easy
category: Linux Privilege Escalation
tags:
  - Cron
  - needrestart
  - CVE-2024-48990
lab: conversor
---

# Conversor Root

请从公开网站开始，完成应用服务与普通系统账户的访问路径，再检查该账户获得的系统维护权限。确认维护程序的实际版本及其处理运行中进程时的信任边界。

**访问入口：** `http://<靶机 IP>:80/`。Apache 只有一个 HTTP 虚拟主机，直接通过目标 IP 访问即可，无需配置 hosts 或额外域名；后续 SSH 服务位于 TCP 22。

## 任务

利用真实的本地权限边界问题取得 root 权限，并提交 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  取得 Conversor 主机的 root 权限，读取并提交 Root Flag。
answer: "TTP{46896c3fa0e8f3bb}"
match: trim
hint: 检查 sudo 授权的维护工具版本，以及它扫描运行中解释器进程时如何处理进程环境。
~~~
