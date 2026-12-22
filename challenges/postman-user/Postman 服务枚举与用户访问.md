---
category: Linux Fundamentals
tags:
  - Redis
  - SSH
  - Password Cracking
  - Credential Reuse
summary: "一台尚未完工的个人网站运行在一台旧主机上。检查它暴露的服务，找到进入系统的途径，并取得普通用户的记录。"
level: easy
lab: postman
---

这台主机的个人网站还没有搭完，其他服务是否也留下了疏漏？检查暴露的服务，找到能够进入系统的办法，再取得普通用户的 `user.txt`。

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
title: 遗留备份私钥路径
kind: question
prompt: |
  进入低权限环境后，系统中有一份当前用户可读取的加密 SSH 私钥备份，它的完整路径是什么？
answer: "/opt/id_rsa.bak"
match: trim
hint: |
  留意低权限账户能够读取的配置和备份文件，尤其是系统中不常见的位置。
~~~

~~~quiz
title: 普通用户主机记录
kind: flag
prompt: |
  提交普通主机用户家目录下 `user.txt` 中的完整 Flag。
answer: "TTP{postman_user_c7d2a9f4}"
match: trim
hint: |
  如果远程登录行为与预期不一致，进一步比较 SSH 服务的访问规则与本地账户切换权限。
~~~
