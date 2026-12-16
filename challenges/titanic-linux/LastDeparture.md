---
category: Linux Privilege Escalation
tags:
  - Password Cracking
  - Credential Reuse
  - SSH
  - Cron
  - ImageMagick
  - CVE-2024-41817
  - Shared Library Hijacking
summary: 开发环境中的周期性图像处理任务涉及开发账户与系统权限边界。
level: easy
lab: titanic
---

Titanic Ocean Lines 的开发环境包含预订服务、工程工作空间和一项定期执行的维护任务。请从公开预订服务开始，逐步检查应用数据、开发账户、可写工作区与系统维护流程之间的信任边界，独立完成整条主机权限审查。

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

~~~quiz
title: 获取目标系统 Root Flag
kind: flag
prompt: |
  提交系统最高权限阶段的完整 Root Flag。
hint: |
  登录开发账户后，检查周期性任务调用的脚本、当前工作目录和目录写权限；同时确认实际使用的是哪一种 ImageMagick 构建，而不只是查看版本号。
answer: "TTP{z5b3n7w2c4f6h2k5}"
match: trim
~~~
