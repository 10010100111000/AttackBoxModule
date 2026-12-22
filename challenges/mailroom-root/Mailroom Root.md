---
category: Linux Privilege Escalation
tags:
  - Credential Reuse
summary: "Mailroom 主机保存着运维人员的个人数据与日常维护任务，需要验证普通账户与高权限账户之间的隔离情况。"
level: hard
lab: mailroom
---

Mailroom 主机需要进行一次独立的权限边界评估。请从公开网站开始，检查应用服务、本地账户及日常维护进程，确认普通账户能否访问受保护的系统资源。

入口：`http://mailroom.ttp/`。请先将该主机名解析到当前靶机地址。

~~~quiz
title: 员工认证处理文件
kind: question
prompt: |
  在 Mailroom 的员工应用源码中，负责登录和二次验证令牌处理的 PHP 文件名是什么？
answer: "auth.php"
match: ignore-case
~~~

~~~quiz
title: 客户咨询审核记录
kind: flag
prompt: |
  提交从 Mailroom 客户咨询审核流程中取得的完整 Flag。
answer: "TTP{mailroom_web_review_7c2e9a41}"
match: trim
hint: |
  留意员工审核页面读取客户咨询时，应用服务账户能够访问的业务数据。
~~~

~~~quiz
title: Matthew 的主机记录
kind: flag
prompt: |
  提交 Matthew 主目录中 user.txt 保存的完整 Flag。
answer: "TTP{mailroom_user_matthew_8f3a1c2d}"
match: trim
hint: |
  从员工服务取得主机访问权限后，检查本地账户之间是否复用了凭据。
~~~

~~~quiz
title: KeePass 命令行客户端
kind: question
prompt: |
  Matthew 会话中用于访问 KeePass 数据库的命令行程序名称是什么？
answer: "kpcli"
match: ignore-case
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 主目录中 root.txt 保存的完整 Flag。
answer: "TTP{mailroom_root_tristan_4e9b7a10}"
match: trim
hint: |
  留意 Matthew 会话中周期性出现的进程，以及它与个人密码库之间的交互。
~~~
