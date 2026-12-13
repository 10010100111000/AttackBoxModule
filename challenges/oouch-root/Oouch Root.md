---
category: Linux Privilege Escalation
tags:
  - OAuth
  - CSRF
  - SSH
  - uWSGI
  - D-Bus
  - Command Injection
summary: Oouch 的应用组件以不同系统身份运行，并通过本机服务协作。检查应用与特权服务之间的权限边界，取得目标环境的最高权限。
level: hard
lab: oouch
---

Oouch Community Services 将成员门户、身份授权和主机管理组件部署在同一目标环境中。不同组件以受限的系统账户运行，并通过本机服务完成必要的管理操作。

请从公开服务开始，取得普通用户访问权限，再检查应用服务与主机管理组件之间的信任边界，最终取得目标容器内的 Root 权限。提交管理员资料区域、普通用户和 Root 三个阶段的 Flag。

**访问入口：** FTP（21/tcp）、Consumer（5000/tcp）、Authorization（8000/tcp）和 SSH（22/tcp）。

请在攻击机的 hosts 文件中将靶机 IP 分别映射到以下两个主机名：

```text
<TARGET_IP> consumer.oouch.test auth.oouch.test
```

~~~quiz
title: 管理员 Documents 中的安全审查资料
kind: flag
prompt: |
  取得管理员 Documents 的访问权限后，请提交页面中显示的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
~~~

~~~quiz
title: qtc 的 SSH 用户文件
kind: flag
prompt: |
  请提交通过 Authorization 资源接口取得 SSH 访问权限后，qtc 个人目录中 user.txt 的完整内容。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
~~~

~~~quiz
title: Oouch 目标容器的 Root 文件
kind: flag
prompt: |
  请提交在目标容器内取得最高权限后，从 /root/root.txt 读取的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
~~~
