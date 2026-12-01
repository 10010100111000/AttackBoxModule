---
category: Linux Privilege Escalation
tags:
  - Credential Access
  - Sudo
summary: 从 Environment 的 Web 入口开始，逐步取得服务端立足点、恢复 hish 的 SSH 凭据，并利用 sudo 环境变量配置完成 Root 提权。
level: medium
lab: environment
---

# 场景

一个环境保护倡议组织开放了公开网站和会员管理入口。你需要从 Web 入口开始，逐步深入目标 Linux 主机，最终取得 Root 权限。

目标主机使用训练域名 `environment.test`。请先将目标 IP 映射到该域名：

```text
<TARGET_IP> environment.test
```

# 任务

请按顺序完成三个阶段。后续阶段建立在前一阶段的访问能力之上。

```quiz
title: Web Foothold
kind: flag
prompt: |
  从公开网站开始枚举，分析 Laravel 登录逻辑并利用真实文件上传组件取得 www-data 执行能力，读取 Web Flag。
answer: "TTP{r7m2k9q4v6x3p5az}"
match: trim
hint: 注意 Laravel 环境检测行为，以及会员资料页使用的文件上传组件。
```

```quiz
title: SSH User
kind: flag
prompt: |
  从 www-data 立足点继续枚举 hish 的 GPG 密钥材料，解密 keyvault.gpg，恢复 SSH 凭据并以 hish 登录，读取 User Flag。
answer: "TTP{m5q2x7v9k4p6r3az}"
match: trim
hint: GPG 需要可写的 GNUPGHOME。复制密钥目录到临时位置后再操作。
```

```quiz
title: Root
kind: flag
prompt: |
  以 hish 身份检查 sudo 权限，分析 systeminfo 脚本及其保留的环境变量，完成本地权限提升并读取 Root Flag。
answer: "TTP{p4x7m2q9v5k3r6az}"
match: trim
hint: 关注 sudoers 中保留的 BASH_ENV，以及 systeminfo 的实际解释器。
```
