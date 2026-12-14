---
summary: 调查真实 PSWM 密码库并通过 SSH 取得普通 Linux 用户权限。
level: medium
lab: down
---

# Credential Recovery

## 场景

**访问入口：** `http://<靶机IP>:80/`。

请从全新靶机实例开始，不依赖其他 Challenge 的 Flag、会话或已取得的主机权限。从公开 HTTP URL 检测功能开始，独立完成本地文件读取与必要的 Web 访问，调查目标主机的密码存储方式并恢复 SSH 用户凭据。

## 任务

**访问入口：** `http://<靶机IP>:80/`。从公开 URL 检测页面开始；FTP/SSH 是后续发现的网络服务。

恢复本地用户的登录凭据，利用 SSH 登录并提交普通用户阶段的 User Flag。

~~~quiz
title: SSH User Flag
kind: flag
prompt: |
  取得普通 Linux 用户的 SSH 登录权限，从该账户目录中提交 User Flag。
answer: "TTP{6fkqvye4g46znicf}"
match: trim
hint: 调查目标上真实密码管理工具使用的数据文件格式。
~~~
