---
category: Linux Fundamentals
tags:
  - Path Traversal
  - Gitea
  - SQLite
  - Password Cracking
  - Credential Reuse
  - SSH
summary: 开发团队的账户与主机访问依赖共享的业务数据和凭据。
level: easy
lab: titanic
---

Titanic Ocean Lines 的预订服务与工程团队的工作空间共享着部分运营资料。请从公开业务开始，检查应用数据与开发账户之间的信任边界，并完成开发账户阶段的验证。

**访问入口：** `http://<靶机 IP>:80/`

~~~quiz
title: 获取预订运营档案的 Flag
kind: flag
prompt: |
  提交预订运营档案阶段的完整 Flag。
  hint: |
    预订页面并不是目标 HTTP 服务唯一的站点。检查同一目标是否还有面向开发团队的虚拟主机；公开部署资料会记录归档文件的位置。随后回到预订下载接口，确认它如何处理客户端提供的票据标识。
answer: "TTP{a7m4q2x5k6n3p7v2}"
match: trim
~~~

~~~quiz
title: 获取私有运维仓库的 Flag
kind: flag
prompt: |
  提交受保护工程资料阶段的完整 Flag。
hint: |
  公开的工程配置可能揭示独立服务的地址与数据存储位置。区分公开仓库和需要登录的仓库，确认身份验证后能否读取内部运维记录。
answer: "TTP{c3r6t2w7h4j5m2p6}"
match: trim
~~~

~~~quiz
title: 获取 Developer 账户的 Flag
kind: flag
prompt: |
  提交开发账户阶段的完整 User Flag。
hint: |
  Gitea 的用户记录保存在 SQLite 数据库中。留意密码派生算法、迭代次数、盐的编码方式与派生密钥长度，再验证恢复的凭据能否用于主机登录。
answer: "TTP{m6q2r7v4k3p5t2a6}"
match: trim
~~~
