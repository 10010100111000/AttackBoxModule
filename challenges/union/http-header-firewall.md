---
category: Linux Privilege Escalation
tags:
  - Command Injection
  - Sudo
  - Credential Reuse
  - SSH
  - SQLi
summary: "赛事平台在资格确认后提供网络管理功能，请检查这些业务职责之间的权限边界。"
level: hard
lab: union
---

赛事平台完成资格确认后，会由 Web 服务处理网络访问授权。近期，运维人员发现这项业务操作与主机权限之间的边界需要重新核对。

~~~quiz
title: UHC Qualifier Flag
kind: flag
prompt: |
  提交资格验证流程中取得的完整 UHC Token。
answer: "UHC{a22c70eda421a5a85a717e713de61e91}"
match: trim
hint: |
  从目标主机公开的资格查询服务开始，了解业务认证与 SSH 访问之间的关系。
~~~

~~~quiz
title: User Flag
kind: flag
prompt: |
  提交主机普通用户主目录中的完整 User Flag。
answer: "TTP{llta4fodpet5jrox}"
match: trim
hint: |
  检查应用配置中的凭据是否被主机账户复用，并验证其实际登录身份。
~~~

~~~quiz
title: 获取 root 用户的 Flag
kind: flag
prompt: |
  取得 root 权限后，提交 root 用户持有的完整 Flag。
answer: "TTP{xjnnz7atrypene5w}"
match: trim
hint: 比较网络管理功能收到的业务信息与实际执行结果。注意该页面的认证状态、HTTP 请求头处理方式，以及 Web 服务账户获得的 sudo 授权。
~~~
