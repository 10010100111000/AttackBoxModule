---
category: Linux Privilege Escalation
tags:
  - Redis
  - SSH
  - Command Injection
  - Password Cracking
  - Credential Reuse
summary: "这台主机的服务配置和账户权限并不完全符合预期。梳理它们之间的关系，最终取得系统最高权限。"
level: easy
lab: postman
---

这台机器运行着几个日常运维服务，部分配置可能并不符合预期。从基础枚举开始，沿着能够验证的线索找到普通用户立足点，再继续检查权限边界，取得 `root.txt`。

~~~quiz
title: Redis 当前的数据工作目录
kind: question
prompt: |
  目标主机未授权 Redis 服务当前配置的数据工作目录（`dir`）完整路径是什么？
answer: "/var/lib/redis"
match: trim
hint: |
  检查该服务对外提供的配置查询能力，确认它当前使用的数据目录。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中的完整 Flag。
answer: "TTP{postman_user_c7d2a9f4}"
match: trim
hint: |
  取得初始账户后，检查其可读取的文件，以及凭据是否会在其他认证场景中复用。
~~~

~~~quiz
title: 远程管理服务版本
kind: question
prompt: |
  目标远程管理服务当前运行的 Webmin 版本号是什么？
answer: "1.910"
match: trim
hint: |
  检查远程管理服务的 HTTPS 响应头或登录页面所提供的版本信息。
~~~

~~~quiz
title: Root 权限记录
kind: flag
prompt: |
  提交 Root 权限目录下 `root.txt` 中的完整 Flag。
answer: "TTP{postman_root_9b1e6c38}"
match: trim
hint: |
  结合账户实际可访问的管理功能，核对服务版本与相关安全公告。
~~~
