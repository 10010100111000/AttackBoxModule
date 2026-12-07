---
category: Linux Privilege Escalation
tags:
  - MinIO
  - SSH
  - Sudo
  - Ruby
summary: 从 MinIO 中恢复加密 SSH 身份材料，取得 trivia 账户，再检查 Facter 的自定义事实加载权限。
level: easy
lab: facts
---

Facts 的 Rails 应用与对象存储服务位于同一台 Linux 主机。请从 Web 阶段取得的存储凭据继续枚举对象存储，恢复有效的 SSH 身份材料，并通过 OpenSSH 建立本机用户立足点。

本挑战包含两个递进阶段：取得 trivia 用户权限后，再检查 sudo 授权的系统工具及其自定义扩展机制，完成 Root 权限提升。

访问入口：http://靶机IP/

~~~quiz
title: trivia User Access
kind: flag
prompt: |
  恢复有效 SSH 身份并登录 trivia，提交 User 阶段 Flag。
answer: "TTP{m7rrvtli7lemsgj2}"
match: trim
~~~

~~~quiz
title: Facter Root
kind: flag
prompt: |
  从 trivia 用户立足点出发，完成 Facter 权限边界评估并取得 Root 阶段 Flag。
answer: "TTP{aveh3v5kt4iqqatx}"
match: trim
~~~
