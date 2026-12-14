---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Sudo
summary: 对 Environment 的安全评估从公开业务开始，并逐步检查应用与主机之间的权限边界。
level: medium
lab: environment
---

# 场景

一个环境保护倡议组织运营着公开网站和会员服务。网站及其相关主机服务需要接受一次完整的安全评估。请从公开入口开始，检查应用、普通账户与系统管理权限之间的边界。

**访问入口：** `http://<靶机IP>:80/`。Nginx 使用默认 HTTP 虚拟主机，初始访问不需要 hosts 映射。

本挑战包含三个递进阶段，均在同一台靶机上完成。

```quiz
title: Web Foothold
kind: flag
prompt: |
  提交公开应用阶段对应的完整 Flag。
answer: "TTP{r7m2k7q4v6x3p5az}"
match: trim
hint: 比较登录请求中影响应用环境的参数及其返回页面；进入管理界面后，再检查上传文件的实际内容、MIME 与文件名扩展名是否一致。
```

```quiz
title: SSH User
kind: flag
prompt: |
  提交目标主机普通用户阶段对应的完整 Flag。
answer: "TTP{m5q2x7v7k4p6r3az}"
match: trim
hint: 检查 Web foothold 可读取的应用主目录、密钥环和加密备份；确认它们是否能恢复本地用户的凭据。
```

```quiz
title: Root
kind: flag
prompt: |
  提交目标主机系统管理员阶段对应的完整 Flag。
answer: "TTP{p4x7m2q7v5k3r6az}"
match: trim
hint: 检查 hish 的 sudo 授权和环境变量保留规则；关注 sudo 执行 Bash 脚本时会加载哪些环境配置。
```
