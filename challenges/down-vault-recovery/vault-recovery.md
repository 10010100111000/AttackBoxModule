---
summary: 从普通用户权限出发，审计 sudo 授权并获取独立 Root Flag。
level: medium
lab: down
---

# Privilege Audit

## 场景

**访问入口：** `http://<靶机IP>:80/`。

请从全新靶机实例开始，不依赖其他 Challenge 的会话、Flag 或已取得的主机权限。从公开 HTTP URL 检测功能开始，完成文件读取、Web 执行和 PSWM 凭据恢复，再通过 SSH 登录普通用户并检查该账户的系统管理权限。

## 任务

**访问入口：** `http://<靶机IP>:80/`。从公开 URL 检测页面开始；FTP/SSH 是后续发现的网络服务。

以当前普通用户身份调查本地 sudo 规则，取得 root 权限并提交 Root Flag。

~~~quiz
title: Root Flag
kind: flag
prompt: |
  通过目标上的真实 sudo 授权获得 root 权限，提交 Root Flag。
answer: "TTP{kf6rorl2vavezogv}"
match: trim
hint: 先用当前账户检查 sudo 权限及其认证要求。
~~~
