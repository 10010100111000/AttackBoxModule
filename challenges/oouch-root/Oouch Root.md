---
category: Linux Privilege Escalation
tags:
  - OAuth
  - CSRF
  - SSH
  - uWSGI
  - D-Bus
  - Command Injection
summary: Oouch 的成员门户、身份服务和主机管理组件使用不同系统身份运行，并通过本机接口协作。检查应用与特权服务之间的权限边界，取得目标环境的 Root 权限。
level: hard
lab: oouch
---

Oouch 的成员门户、身份服务和主机管理组件运行在同一目标环境中。各服务使用不同的系统身份，并通过本机接口进行通信。

请从公开服务开始，逐步取得用户访问权限，调查应用与主机管理服务之间的权限边界，最终取得目标容器的 Root 权限，并提交三个阶段的 Flag。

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
