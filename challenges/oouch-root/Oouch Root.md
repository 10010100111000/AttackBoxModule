---
category: Linux Privilege Escalation
tags:
  - OAuth
  - CSRF
  - SSH
  - uWSGI
  - D-Bus
  - Command Injection
summary: Oouch 将成员门户、身份服务与主机管理组件部署在同一环境中。应用账户之间的隔离并不意味着它们与本机特权服务之间没有信任关系。
level: hard
lab: oouch
---

Oouch Community Services 由 Consumer 和 Authorization 两个 Web 应用组成，后台还通过本机服务执行主机管理操作。请从靶机初始状态开始，完成从公开业务、身份授权到主机权限边界的完整安全评估。

依次取得管理员 Documents 中的安全审查 Flag、qtc 的 SSH 用户 Flag，最后通过应用进程与特权服务之间的调用链取得目标容器内的最高权限，并提交 Root Flag。

先将靶机 IP 分别映射到 `consumer.oouch.test` 和 `auth.oouch.test`。

Consumer： `http://consumer.oouch.test:5000/`
Authorization： `http://auth.oouch.test:8000/`

~~~quiz
title: 管理员 Documents 中的安全审查资料
kind: flag
prompt: |
  请提交管理员 Documents 页面中 security_review.txt 保存的完整 Flag。
answer: "TTP{2b5d7f901a3c6e8f}"
match: trim
hint: |
  从 Consumer 的外部账户关联流程开始，检查管理员专用资料区。
~~~

~~~quiz
title: qtc 的 SSH 用户文件
kind: flag
prompt: |
  请提交通过 Authorization 资源接口取得 SSH 访问权限后，qtc 个人目录中 user.txt 的完整内容。
answer: "TTP{4d6f8a0c2e5b7d91}"
match: trim
hint: |
  继续检查 Authorization 的授权确认流程，以及授权令牌可以读取的主机连接资料。
~~~

~~~quiz
title: Oouch 目标容器的 Root 文件
kind: flag
prompt: |
  请提交在目标容器内取得最高权限后，从 /root/root.txt 读取的完整 Flag。
answer: "TTP{6f8a0c2e4b7d9f13}"
match: trim
hint: |
  取得 qtc 的 SSH 会话后，继续检查第二个本地账户、应用通信接口，以及该接口调用的特权服务。
~~~
